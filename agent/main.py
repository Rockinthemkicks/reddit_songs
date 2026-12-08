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
OUT = os.path.join(ROOT, "out")
OWNER_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")

HELP = ("Send me a Reddit post as screenshots (post + top comments), pasted text, or both.\n"
        "Send several screenshots together as one album.\n"
        "Optional: add a line like  style: sea shanty  to pick the genre.\n"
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


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "song"


def split_style(text):
    """Pull a 'style: xyz' line out of the user's text."""
    style, keep = None, []
    for line in (text or "").splitlines():
        m = re.match(r"\s*(style|genre)\s*:\s*(.+)", line, re.I)
        if m:
            style = m.group(2).strip()
        else:
            keep.append(line)
    return "\n".join(keep).strip(), style


def make_song(images, text, style=None, notify=None):
    """Full pipeline. Returns (song, mp3_path, mp4_path) or (song, None, None) if skipped."""
    history = load_history()
    recent = [s["genre"] for s in history["songs"][-8:] if s.get("genre")]
    text, inline_style = split_style(text)
    style = style or inline_style

    song = songwriter.write_song(images, text, style_hint=style, recent_genres=recent)
    if song.get("skip"):
        return song, None, None
    if notify:
        notify(f"\U0001F3B5 Writing \"{song['song_title']}\" ({song.get('genre', '')})\n\n"
               f"{songwriter.lyrics_text(song)}\n\nComposing the music now (takes a minute or two)...")

    name = f"{time.strftime('%Y%m%d-%H%M%S')}-{slug(song['song_title'])}"
    workdir = os.path.join(OUT, name)
    os.makedirs(workdir, exist_ok=True)
    mp3 = composer.compose(song, os.path.join(workdir, f"{name}.mp3"))
    mp4 = video.build_video(song, mp3, images, os.path.join(workdir, "frames"),
                            os.path.join(workdir, f"{name}.mp4"))
    with open(os.path.join(workdir, "song.json"), "w") as f:
        json.dump(song, f, indent=2)

    history["songs"].append({"date": time.strftime("%Y-%m-%d"), "title": song["song_title"],
                             "genre": song.get("genre", ""), "subreddit": song.get("subreddit", "")})
    history["songs"] = history["songs"][-200:]
    save_history(history)
    return song, mp3, mp4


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
    tg.send_video(chat_id, mp4, caption=song["caption"])
    tg.send_audio(chat_id, mp3, title=song["song_title"])
    credits = "\n".join(f"{c.get('user', '')}: {c['text']}" for c in song.get("featured_comments", []))
    tg.send_message(chat_id, "Ready to post ✅ Caption is on the video above.\n\n"
                    f"Featured comments (credit them!):\n{credits or '-'}")
    print(f"[report] did: made \"{song['song_title']}\" ({song.get('genre', '?')})")


def run_telegram():
    updates = tg.get_updates()
    if not updates:
        print("No new messages.")
        return
    # Acknowledge first, so a crash mid-song doesn't make the bot retry forever.
    tg.ack_updates(updates[-1]["update_id"])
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
