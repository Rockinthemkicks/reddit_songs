"""Minimal Telegram Bot API helpers (plain HTTP, no SDK)."""
import os
import requests

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"
FILE_API = f"https://api.telegram.org/file/bot{TOKEN}"


def _call(method, **kwargs):
    r = requests.post(f"{API}/{method}", timeout=120, **kwargs)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram {method} failed: {data}")
    return data["result"]


def get_updates(offset=None):
    params = {"timeout": 0, "allowed_updates": ["message"]}
    if offset is not None:
        params["offset"] = offset
    return _call("getUpdates", json=params)


def ack_updates(last_update_id):
    """Tell Telegram we've handled everything up to last_update_id."""
    get_updates(offset=last_update_id + 1)


def download_file(file_id, dest_path):
    info = _call("getFile", json={"file_id": file_id})
    r = requests.get(f"{FILE_API}/{info['file_path']}", timeout=120)
    r.raise_for_status()
    with open(dest_path, "wb") as f:
        f.write(r.content)
    return dest_path


def send_message(chat_id, text, reply_to=None):
    # Telegram caps messages at 4096 chars
    for i in range(0, len(text), 4000):
        payload = {"chat_id": chat_id, "text": text[i:i + 4000]}
        if reply_to and i == 0:
            payload["reply_to_message_id"] = reply_to
        _call("sendMessage", json=payload)


def send_audio(chat_id, path, title, caption=""):
    with open(path, "rb") as f:
        return _call("sendAudio", data={"chat_id": chat_id, "title": title,
                                        "performer": "Reddit Songs", "caption": caption[:1024]},
                     files={"audio": f})


def send_video(chat_id, path, caption=""):
    with open(path, "rb") as f:
        return _call("sendVideo", data={"chat_id": chat_id, "caption": caption[:1024],
                                        "supports_streaming": "true"},
                     files={"video": f})
