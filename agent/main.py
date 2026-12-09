"""Reddit Songs agent.

Telegram mode (default, used by GitHub Actions):
    python -m agent.main
  Reads new messages sent to your bot (screenshots and/or pasted text of a Reddit post),
  writes a song, composes it, renders a vertical video, and sends everything back.

Local mode (for testing on your computer):
    python -m agent.main --local shot1.png shot2.png --text "pasted text" --style "sea shanty"
"""
import argparse
import json
import os
import re
import shutil
import time

from . import composer, songwriter, telegram_api as tg, video

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "data", "history.json")
POSTS = os.path.join(ROOT, "data", "posts.json")   # songs waiting for "Post everywhere" (and what happened)
SOURCES = os.path.join(ROOT, "data", "sources.jsonl")  # internal source records (who/where each song came from)
OUT = os.path.join(ROOT, "out")
OWNER_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")

HELP = ("Send me a Reddit post as screenshots (post + top comments), pasted text, or both.\n"
        "Send several screenshots together as one album.\n"
        "Optional: add a line like  style: sea shanty  to pick the genre,\n"
        "and  music: lyria  to use Google Lyria instead of ElevenLabs for that song.\n"
        "Reddit links alone won't work - Reddit blocks bots from reading them, so include screenshots or text.\n"
        "Teach me: send  feedback: <what worked or didn't>  and the songwriter will use it.")


def load_history():
    try:
        with open(HISTORY) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"songs": []}


def save_history(h):
    os.makedirs(os.path.dirname(HISTORY), exist_ok=True)
    with open(HISTORY, "w") as f:
        json.dump(h, f, indent=2)


def load_posts():
    try:
        with open(POSTS) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_posts(posts):
    os.makedirs(os.path.dirname(POSTS), exist_ok=True)
    items = sorted(posts.items(), key=lambda kv: kv[1].get("created", ""))[-100:]
    with open(POSTS, "w") as f:
        json.dump(dict(items), f, indent=2, ensure_ascii=False)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "song"


def split_options(text):
    """Pull 'style: xyz' and 'music: lyria' lines out of the user's text."""
    style, music, keep = None, None, []
    for line in (text or "").splitlines():
        m = re.match(r"\s*(style|genre|music)\s*:\s*(.+)", line, re.I)
        if m and m.group(1).lower() == "music":
            music = m.group(2).strip().lower()
        elif m:
            style = m.group(2).strip()
        else:
            keep.append(line)
    return "\n".join(keep).strip(), style, music


def split_style(text):
    body, style, _ = split_options(text)
    return body, style


def make_song(images, text, style=None, notify=None):
    """Full pipeline. Returns (song, mp3_path, mp4_path) or (song, None, None) if skipped."""
    history = load_history()
    recent = [s["genre"] for s in history["songs"][-8:] if s.get("genre")]
    text, inline_style, music = split_options(text)
    style = style or inline_style
    provider = music if music in composer.PROVIDERS else composer.PROVIDER

    song, rv = songwriter.write_checked_song(images, text, style_hint=style, recent_genres=recent)
    if song.get("skip"):
        return song, None, None
    if rv and rv["verdict"] != "pass":
        # Still weak after one rewrite: don't spend music credits on it.
        song["skip"], song["skip_reason"] = True, ("the lyrics didn't pass the editor's check after a rewrite "
                                                  f"(scores {rv['scores']}). Try another thread or add a style: line.")
        return song, None, None
    cost = composer.estimated_cost(song, provider)
    if notify:
        scores = " · ".join(f"{k} {v}" for k, v in (rv or {}).get("scores", {}).items())
        notify(f"\U0001F3B5 Writing \"{song['song_title']}\" ({song.get('genre', '')}, {song['visual_template']} look)\n"
               f"{song.get('series') or ''}\n\n{songwriter.lyrics_text(song)}\n\n"
               f"Editor scores: {scores}\nComposing with {provider} (about ${cost:.2f}), takes a minute or two...")

    name = f"{time.strftime('%Y%m%d-%H%M%S')}-{slug(song['song_title'])}"
    workdir = os.path.join(OUT, name)
    os.makedirs(workdir, exist_ok=True)
    mp3 = composer.compose(song, os.path.join(workdir, f"{name}.mp3"), provider)
    mp4 = video.build_video(song, mp3, images, os.path.join(workdir, "frames"),
                            os.path.join(workdir, f"{name}.mp4"))
    with open(os.path.join(workdir, "song.json"), "w") as f:
        json.dump(song, f, indent=2)

    history["songs"].append({"date": time.strftime("%Y-%m-%d"), "title": song["song_title"],
                             "genre": song.get("genre", ""), "subreddit": song.get("subreddit", ""),
                             "series": song.get("series", ""), "look": song.get("visual_template", ""),
                             "provider": provider, "est_cost_usd": cost})
    history["songs"] = history["songs"][-200:]
    save_history(history)
    record_source(song, name)
    print(f"[report] finding: {provider} music about ${cost:.2f} for {composer.song_seconds(song)} s")
    return song, mp3, mp4


def record_source(song, name):
    """Internal record of where a song came from. Stays in the repo; never shown in videos."""
    os.makedirs(os.path.dirname(SOURCES), exist_ok=True)
    with open(SOURCES, "a") as f:
        f.write(json.dumps({"date": time.strftime("%Y-%m-%d %H:%M"), "song": name, "title": song["song_title"],
                            "subreddit": song.get("subreddit", ""), "post_title": song.get("post_title", ""),
                            "featured_comments": song.get("featured_comments", [])}, ensure_ascii=False) + "\n")


# ---------------- Telegram mode ----------------

def group_requests(updates):
    """Each request = one message, or one album (media_group_id) of screenshots."""
    groups, order = {}, []
    for u in updates:
        m = u.get("message")
        if not m:
            continue
        key = m.get("media_group_id") or f"msg{m['message_id']}"
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(m)
    return [groups[k] for k in order]


def handle_request(messages, tmpdir):
    chat_id = messages[0]["chat"]["id"]
    reply_to = messages[0]["message_id"]
    if OWNER_CHAT and str(chat_id) != str(OWNER_CHAT):
        return  # ignore strangers

    texts, images = [], []
    for i, m in enumerate(messages):
        t = m.get("text") or m.get("caption") or ""
        if t:
            texts.append(t)
        if m.get("photo"):
            fid = m["photo"][-1]["file_id"]  # largest size
            images.append(tg.download_file(fid, os.path.join(tmpdir, f"{reply_to}_{i}.jpg")))
        elif m.get("document", {}).get("mime_type", "").startswith("image/"):
            ext = os.path.splitext(m["document"].get("file_name", "x.png"))[1] or ".png"
            images.append(tg.download_file(m["document"]["file_id"],
                                           os.path.join(tmpdir, f"{reply_to}_{i}{ext}")))
    text = "\n".join(texts).strip()

    if text.lower() in ("/start", "/help", "help"):
        tg.send_message(chat_id, HELP)
        return
    fb = re.match(r"^(?:/learn|feedback:)\s*(.+)", text, re.I | re.S)
    if fb and not images:  # "feedback: the country ones do best" becomes a lesson for the songwriter
        print(f"[learn] Owner feedback: {fb.group(1).strip()[:400]}")
        tg.send_message(chat_id, "Noted 📝 The songwriter will use that from now on.", reply_to)
        return
    body, _ = split_style(text)
    only_link = bool(re.fullmatch(r"https?://\S+", body)) and not images
    if not images and (not body or only_link):
        tg.send_message(chat_id, HELP, reply_to=reply_to)
        return

    song, mp3, mp4 = make_song(images, text, notify=lambda msg: tg.send_message(chat_id, msg, reply_to))
    if song.get("skip"):
        tg.send_message(chat_id, f"Skipped this one: {song.get('skip_reason', 'not a good fit')}", reply_to)
        print(f"[report] did: turned down a post: {song.get('skip_reason', 'not a good fit')}")
        return
    sent = tg.send_video(chat_id, mp4, caption=song["caption"])
    tg.send_audio(chat_id, mp3, title=song["song_title"])
    credits = "\n".join(f"{c.get('user', '')}: {c['text']}" for c in song.get("featured_comments", []))
    tags = " ".join("#" + h for h in song.get("hashtags", []))
    tg.send_message(chat_id, "Ready to review ✅ Caption is on the video above.\n\n"
                    f"YouTube title: {song.get('youtube_title', '')}\nHashtags: {tags or '-'}\n\n"
                    f"Source comments (kept in our private records, not shown in the video):\n{credits or '-'}")
    print(f"[report] did: made \"{song['song_title']}\" ({song.get('genre', '?')})")
    file_id = ((sent or {}).get("video") or {}).get("file_id")
    if file_id:  # owner decides: post everywhere, or skip
        pid = f"{int(time.time())}"
        posts = load_posts()
        posts[pid] = {"created": time.strftime("%Y-%m-%d %H:%M"), "status": "pending", "file_id": file_id,
                      "title": song["song_title"], "caption": song["caption"], "genre": song.get("genre", ""),
                      "youtube_title": song.get("youtube_title", song["song_title"]),
                      "hashtags": song.get("hashtags", [])}
        save_posts(posts)
        tg.send_buttons(chat_id, f"Post \"{song['song_title']}\" to YouTube Shorts, Instagram, Facebook and TikTok?",
                        [[("✅ Post everywhere", f"post:{pid}"), ("❌ Skip", f"skip:{pid}")]])


def handle_button(cb):
    """A tap on ✅ Post everywhere / ❌ Skip under a finished song."""
    msg = cb.get("message") or {}
    chat_id = (msg.get("chat") or {}).get("id")
    if OWNER_CHAT and str(chat_id) != str(OWNER_CHAT):
        return
    action, _, pid = (cb.get("data") or "").partition(":")
    posts = load_posts()
    p = posts.get(pid)
    if not p or p["status"] != "pending":
        tg.answer_callback(cb["id"], "Already handled")
        return
    tg.clear_buttons(chat_id, msg.get("message_id"))
    if action == "skip":
        p["status"] = "skipped"
        save_posts(posts)
        tg.answer_callback(cb["id"], "Skipped")
        print(f"[report] did: owner skipped posting \"{p['title']}\" ({p.get('genre', '?')})")
        return
    tg.answer_callback(cb["id"], "Posting…")
    from social import publish
    os.makedirs(OUT, exist_ok=True)
    try:
        video_path = tg.download_file(p["file_id"], os.path.join(OUT, f"post_{pid}.mp4"))
    except Exception as e:
        tg.send_message(chat_id, f"⚠️ Couldn't fetch the video from Telegram ({e}). Nothing was posted.")
        print(f"[report] blocked: couldn't fetch \"{p['title']}\" to post: {str(e)[:150]}")
        return
    from pathlib import Path
    results = publish.publish_all(Path(video_path), {"youtube_title": p.get("youtube_title", p["title"]),
                                                     "caption": p["caption"], "hashtags": p.get("hashtags", [])},
                                   publish.load_config())
    p["status"], p["results"] = "posted", results
    save_posts(posts)
    lines = [f"{'✅' if r['ok'] else '❌'} {name}: {r.get('result') or r.get('error')}" for name, r in results.items()]
    tg.send_message(chat_id, f"Posted \"{p['title']}\"\n" + ("\n".join(lines) or "No platforms are turned on."))
    ok = [n for n, r in results.items() if r["ok"]]
    print(f"[report] did: posted \"{p['title']}\" to {', '.join(ok) or 'nothing'}")
    for n, r in results.items():
        if not r["ok"]:
            print(f"[report] blocked: {n}: {r['error'][:150]}")


def run_telegram():
    updates = tg.get_updates()
    if not updates:
        print("No new messages.")
        return
    # Acknowledge first, so a crash mid-song doesn't make the bot retry forever.
    tg.ack_updates(updates[-1]["update_id"])
    for u in updates:
        if u.get("callback_query"):
            try:
                handle_button(u["callback_query"])
            except Exception as e:
                print(f"[report] blocked: posting failed: {str(e)[:200]}")
    tmpdir = os.path.join(OUT, "incoming")
    os.makedirs(tmpdir, exist_ok=True)
    for msgs in group_requests(updates):
        try:
            handle_request(msgs, tmpdir)
        except Exception as e:  # report errors back to the chat
            print("Error:", e)
            print(f"[report] blocked: a song request failed: {str(e)[:200]}")
            try:
                tg.send_message(msgs[0]["chat"]["id"], f"⚠️ Something went wrong: {e}",
                                msgs[0]["message_id"])
            except Exception:
                pass
    shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--local", nargs="*", help="screenshot paths (local test mode)")
    p.add_argument("--text", default="", help="pasted post/comment text")
    p.add_argument("--style", default=None, help="genre override")
    a = p.parse_args()
    if a.local is not None:
        song, mp3, mp4 = make_song(a.local, a.text, a.style, notify=print)
        print(json.dumps(song, indent=2) if mp3 is None else f"\nDone:\n  {mp3}\n  {mp4}\n\n{song['caption']}")
    else:
        run_telegram()


if __name__ == "__main__":
    main()
