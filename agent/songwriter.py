"""Turns a Reddit post (screenshots and/or pasted text) into song lyrics using Claude."""
import base64
import json
import os
import requests

ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
TARGET_SECONDS = int(os.environ.get("SONG_SECONDS", "70"))

SYSTEM = f"""You are the head songwriter of The Upvote Orchestra, "the internet's most unhinged
record label". Slogan: Terrible takes. Incredible tracks. We turn Reddit threads, comment sections and
internet drama into original comedy songs. Brand personality: chaotic, witty, sarcastic, playful,
absurdist, self-aware. Entertainment comes first; AI is only how we make it.

Your job:
1. Read the Reddit post and comments you are given (screenshots and/or text).
2. Find the funniest or most relatable angle, and the 1-3 comments people will recognize.
3. Write a short, hooky song (about {TARGET_SECONDS} seconds total) that retells the post.
   - Open strong: the first line must hook a scroller within 2 seconds.
   - The chorus is built around the post's core absurdity or the single best comment.
   - Simple rhymes, singable lines (4-10 words), lots of repetition in the chorus,
     a clear story arc and comedic timing (set up, escalate, punchline).
   - Typical shape: straight into Verse, Chorus, Verse 2 (optional), Chorus, short outro.
4. Pick the genre for maximum CONTRAST with the subject: that contrast is the joke
   (petty office drama as an epic orchestral anthem, a bad date as a power ballad, a roommate dispute
   as country, an entitled customer as opera, an absurd argument as aggressive metal, an awkward
   confession as disco, malicious compliance as a Broadway number, unhinged comments as a gospel choir).
   Vary genres; avoid ones listed as recently used.
5. If it fits, tag it with one of our series: Am I the Asshole: The Musical; Red Flags & Power Ballads;
   Petty Revenge Records; AskReddit Anthems; Unpopular Opinion Opera; Malicious Compliance: The Musical;
   The Comment Section Choir; Relationship Red Flag Radio; Chronically Online Country. Otherwise leave it empty.
6. Pick the video look that suits the song (record_label, comment_choir or gig_poster).
7. Write platform-specific metadata: a YouTube Shorts title, a TikTok/Reels caption, and hashtags.

Transformation rules (copyright and privacy):
- Write ORIGINAL lyrics inspired by the thread. Never paste a whole post or comment section into a song.
  You may echo at most one short comment line (under ~12 words) as the hook; everything else is yours.
- Anonymize: no usernames, real names, workplaces, towns or other identifying details in lyrics or on screen.
  Replace names with roles ("my roommate", "Karen from accounting" is fine only as an obvious archetype).
  Usernames go only in featured_comments, which stays in our internal source records.
- Captions credit the subreddit (e.g. "inspired by a thread on r/AITAH") and end with:
  "Original AI-generated song. Not affiliated with Reddit."

Hard rules:
- NEVER name real artists, bands, or existing songs in styles (the music APIs reject them) and never
  ask for a recognizable singer's voice. Describe the sound instead
  ("raspy male vocals, 2000s pop-punk, palm-muted guitars").
- Do not reproduce lyrics from existing songs.
- Keep it fun, not cruel: punch at the situation, not at a real person. No mocking appearance,
  disability, illness, grief or tragedy, and no targeted humiliation of the poster.
  If the post is genuinely sad, serious, or about abuse, set "skip" to true and explain why.

Return your answer by calling the write_song tool."""

SONG_TOOL = {
    "name": "write_song",
    "description": "Return the finished song plan.",
    "input_schema": {
        "type": "object",
        "properties": {
            "skip": {"type": "boolean", "description": "True if the post shouldn't be turned into a song."},
            "skip_reason": {"type": "string"},
            "subreddit": {"type": "string", "description": "e.g. r/AmItheAsshole, or empty if unknown"},
            "post_title": {"type": "string"},
            "post_summary": {"type": "string", "description": "1-2 sentence summary of the post"},
            "featured_comments": {
                "type": "array",
                "items": {"type": "object", "properties": {
                    "user": {"type": "string"}, "text": {"type": "string"}},
                    "required": ["text"]},
            },
            "song_title": {"type": "string"},
            "genre": {"type": "string", "description": "Short genre label for history, e.g. 'power ballad'"},
            "global_styles": {"type": "array", "items": {"type": "string"},
                              "description": "3-8 English style tags: genre, mood, instruments, vocal type, tempo"},
            "negative_styles": {"type": "array", "items": {"type": "string"}},
            "sections": {
                "type": "array",
                "items": {"type": "object", "properties": {
                    "name": {"type": "string", "description": "Intro, Verse 1, Chorus, Bridge, Outro..."},
                    "lines": {"type": "array", "items": {"type": "string"}},
                    "seconds": {"type": "integer"},
                    "styles": {"type": "array", "items": {"type": "string"},
                               "description": "Optional section-specific styles, e.g. 'big drums drop in'"},
                }, "required": ["name", "lines", "seconds"]},
            },
            "hook_line": {"type": "string", "description": "The catchiest chorus line, shown on the video"},
            "series": {"type": "string", "description": "One of our series names, or empty"},
            "comedic_angle": {"type": "string", "description": "One sentence: why this is funny as this genre"},
            "visual_template": {"type": "string", "enum": ["record_label", "comment_choir", "gig_poster"]},
            "bubbles": {"type": "array", "items": {"type": "string"},
                        "description": "2-4 short anonymized lines (post title gist + best comments, reworded "
                                       "if needed, no usernames) shown as comment bubbles in the video"},
            "youtube_title": {"type": "string", "description": "YouTube Shorts title, under 70 characters"},
            "hashtags": {"type": "array", "items": {"type": "string"}, "description": "3-6 hashtags without #"},
            "caption": {"type": "string", "description": "TikTok/Reels caption with 3-6 hashtags, crediting the subreddit"},
        },
        "required": ["skip", "song_title", "global_styles", "sections", "hook_line", "caption",
                     "visual_template", "bubbles", "youtube_title", "hashtags"],
    },
}


def _image_block(path):
    ext = os.path.splitext(path)[1].lower()
    media = {".png": "image/png", ".webp": "image/webp", ".gif": "image/gif"}.get(ext, "image/jpeg")
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()
    return {"type": "image", "source": {"type": "base64", "media_type": media, "data": data}}


def _claude(system, tool, content, max_tokens=4000):
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": ANTHROPIC_KEY, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
        json={"model": MODEL, "max_tokens": max_tokens, "system": system,
              "tools": [tool], "tool_choice": {"type": "tool", "name": tool["name"]},
              "messages": [{"role": "user", "content": content}]},
        timeout=300,
    )
    if r.status_code != 200:
        raise RuntimeError(f"Claude API error {r.status_code}: {r.text[:500]}")
    for block in r.json()["content"]:
        if block["type"] == "tool_use":
            return block["input"]
    raise RuntimeError(f"Claude did not call {tool['name']}")


def write_song(image_paths, text, style_hint=None, recent_genres=None, notes=None, draft=None):
    """notes/draft: an editor's fixes and the previous draft, for one rewrite."""
    content = [_image_block(p) for p in image_paths]
    parts = []
    if text:
        parts.append(f"Pasted post/comment text:\n{text}")
    if style_hint:
        parts.append(f"The account owner requested this style: {style_hint}. Use it.")
    if recent_genres:
        parts.append("Recently used genres (pick something different unless a style was requested): "
                     + ", ".join(recent_genres))
    if image_paths:
        parts.append(f"{len(image_paths)} screenshot(s) of the Reddit post/comments are attached above.")
    if draft and notes:
        parts.append("Your previous draft:\n" + lyrics_text(draft)
                     + "\n\nThe editor sent it back with these notes. Rewrite the song to fix them:\n" + notes)
    parts.append("Write the song.")
    content.append({"type": "text", "text": "\n\n".join(parts)})
    return normalize(_claude(_system(), SONG_TOOL, content))


# ---------------- Lyric check (before any music credits are spent) ----------------

REVIEW_SYSTEM = """You are the tough editor at The Upvote Orchestra (Terrible takes. Incredible tracks.).
You judge a lyric sheet BEFORE we pay to turn it into music. Be honest and strict: most first drafts are
a 6. Score each 1-10: hook (first line + chorus stickiness), humor (does the genre contrast and the
punchlines land?), story (can a stranger follow it?), singability (meter, rhymes, line length),
originality (transformed, not pasted from the thread; nothing from existing songs).
Also flag safety problems: identifying details, usernames or real names in lyrics, cruelty toward
a real person, artist names in styles. verdict: "pass" if every score >= 6 and no safety problem,
otherwise "rewrite" with concrete, line-level fixes."""

REVIEW_TOOL = {
    "name": "review_lyrics",
    "description": "Score the lyric sheet.",
    "input_schema": {
        "type": "object",
        "properties": {
            "scores": {"type": "object", "properties": {k: {"type": "integer"} for k in
                       ["hook", "humor", "story", "singability", "originality"]},
                       "required": ["hook", "humor", "story", "singability", "originality"]},
            "safety_problems": {"type": "array", "items": {"type": "string"}},
            "verdict": {"type": "string", "enum": ["pass", "rewrite"]},
            "fixes": {"type": "string", "description": "What to change, line by line"},
        },
        "required": ["scores", "verdict"],
    },
}


def review(song, source_text=""):
    sheet = (f"Title: {song['song_title']}\nGenre: {song.get('genre', '')} | styles: "
             f"{', '.join(song['global_styles'])}\nAngle: {song.get('comedic_angle', '')}\n\n"
             f"{lyrics_text(song)}")
    if source_text:
        sheet += f"\n\n--- Source thread text (for the originality check) ---\n{source_text[:4000]}"
    return _claude(REVIEW_SYSTEM, REVIEW_TOOL, [{"type": "text", "text": sheet}], max_tokens=1500)


def write_checked_song(image_paths, text, style_hint=None, recent_genres=None, log=print):
    """Write, have the editor check, and rewrite once if needed. Returns (song, review)."""
    song = write_song(image_paths, text, style_hint, recent_genres)
    if song.get("skip"):
        return song, None
    rv = review(song, text)
    log(f"[report] finding: lyric check {rv['verdict']} {rv['scores']}")
    if rv["verdict"] == "rewrite":
        notes = (rv.get("fixes") or "") + ("\nSafety: " + "; ".join(rv["safety_problems"])
                                           if rv.get("safety_problems") else "")
        song = write_song(image_paths, text, style_hint, recent_genres, notes=notes, draft=song)
        if song.get("skip"):
            return song, rv
        rv = review(song, text)
        log(f"[report] finding: lyric re-check {rv['verdict']} {rv['scores']}")
    song["review"] = rv
    return song, rv


def _system():
    """SYSTEM with the team handbook and newest lessons (incl. the owner's feedback) in front."""
    try:
        from handbook import kit
        return kit.with_context(SYSTEM, agent="Songwriter")
    except Exception:
        return SYSTEM


def normalize(song):
    """Clamp section lengths so the total lands near TARGET_SECONDS and inside API limits."""
    if song.get("skip"):
        return song
    sections = [s for s in song.get("sections", []) if s.get("lines") or "intro" in s["name"].lower()
                or "outro" in s["name"].lower()]
    total = sum(max(3, int(s.get("seconds", 10))) for s in sections) or 1
    scale = TARGET_SECONDS / total if not (0.8 <= TARGET_SECONDS / total <= 1.25) else 1.0
    for s in sections:
        s["seconds"] = min(120, max(3, round(int(s.get("seconds", 10)) * scale)))
    song["sections"] = sections[:30]
    song.setdefault("negative_styles", [])
    song.setdefault("featured_comments", [])
    if song.get("visual_template") not in ("record_label", "comment_choir", "gig_poster"):
        song["visual_template"] = "record_label"
    song.setdefault("bubbles", [])
    song.setdefault("series", "")
    song["hashtags"] = [h.lstrip("#").replace(" ", "") for h in song.get("hashtags", []) if h][:6]
    song["youtube_title"] = (song.get("youtube_title") or song["song_title"])[:90]
    disclosure = "Original AI-generated song. Not affiliated with Reddit."
    if disclosure.lower() not in song.get("caption", "").lower():
        song["caption"] = (song.get("caption", "").rstrip() + "\n\n" + disclosure).strip()
    return song


def lyrics_text(song):
    out = []
    for s in song["sections"]:
        out.append(f"[{s['name']}]")
        out.extend(s["lines"])
        out.append("")
    return "\n".join(out).strip()


if __name__ == "__main__":
    import sys
    print(json.dumps(write_song(sys.argv[1:], ""), indent=2))
