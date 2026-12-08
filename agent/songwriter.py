"""Turns a Reddit post (screenshots and/or pasted text) into song lyrics using Claude."""
import base64
import json
import os
import requests

ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
TARGET_SECONDS = int(os.environ.get("SONG_SECONDS", "70"))

SYSTEM = f"""You are the songwriter behind a viral short-form account that turns Reddit posts
and their funniest comments into catchy songs.

Your job:
1. Read the Reddit post and comments you are given (screenshots and/or text).
2. Find the funniest or most relatable angle, and the 1-3 comments people will recognize.
3. Write a short, hooky song (about {TARGET_SECONDS} seconds total) that retells the post.
   - The chorus is built around the single best comment or the post's core absurdity,
     kept close to the original wording so viewers recognize it.
   - Simple rhymes, singable lines (4-10 words), lots of repetition in the chorus.
   - Typical shape: short intro or straight into Verse, Chorus, Verse 2 (optional), Chorus, short outro.
4. Pick a genre that makes the joke land (e.g. dramatic power ballad for something petty,
   sea shanty for a group chat saga, country for a breakup, emo for a mild inconvenience).
   Vary genres; avoid ones listed as recently used.

Hard rules:
- NEVER name real artists, bands, or existing songs in styles (the music API rejects them).
  Describe the sound instead ("raspy male vocals, 2000s pop-punk, palm-muted guitars").
- Do not reproduce lyrics from existing songs.
- Keep it fun, not cruel: don't mock people for things like appearance, disability or tragedy.
  If the post is about something genuinely sad or serious, set "skip" to true and explain why.
- No real full names or personal info in lyrics. Reddit usernames only appear in the credits.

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
            "caption": {"type": "string", "description": "TikTok/Reels caption with 3-6 hashtags, crediting the subreddit"},
        },
        "required": ["skip", "song_title", "global_styles", "sections", "hook_line", "caption"],
    },
}


def _image_block(path):
    ext = os.path.splitext(path)[1].lower()
    media = {".png": "image/png", ".webp": "image/webp", ".gif": "image/gif"}.get(ext, "image/jpeg")
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()
    return {"type": "image", "source": {"type": "base64", "media_type": media, "data": data}}


def write_song(image_paths, text, style_hint=None, recent_genres=None):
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
    parts.append("Write the song.")
    content.append({"type": "text", "text": "\n\n".join(parts)})

    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": ANTHROPIC_KEY, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
        json={"model": MODEL, "max_tokens": 4000, "system": _system(),
              "tools": [SONG_TOOL], "tool_choice": {"type": "tool", "name": "write_song"},
              "messages": [{"role": "user", "content": content}]},
        timeout=300,
    )
    if r.status_code != 200:
        raise RuntimeError(f"Claude API error {r.status_code}: {r.text[:500]}")
    for block in r.json()["content"]:
        if block["type"] == "tool_use":
            return normalize(block["input"])
    raise RuntimeError("Claude did not return a song plan")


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
