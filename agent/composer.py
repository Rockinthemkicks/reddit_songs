"""Generates the actual song audio with the ElevenLabs Music API (composition plan + lyrics)."""
import os
import requests

ELEVEN_KEY = os.environ.get("ELEVENLABS_API_KEY", "")
MUSIC_MODEL = os.environ.get("ELEVEN_MUSIC_MODEL", "music_v2_5")


def build_plan(song):
    global_styles = song["global_styles"]
    chunks = []
    for s in song["sections"]:
        text = f"[{s['name']}]"
        if s["lines"]:
            text += "\n" + "\n".join(s["lines"])
        chunks.append({
            "text": text,
            "duration_ms": int(s["seconds"]) * 1000,
            "positive_styles": (global_styles + s.get("styles", []))[:50],
            "negative_styles": song.get("negative_styles", [])[:50],
            "context_adherence": "high",
        })
    return {"chunks": chunks}


def compose(song, out_path):
    r = requests.post(
        "https://api.elevenlabs.io/v1/music",
        params={"output_format": "mp3_44100_128"},
        headers={"xi-api-key": ELEVEN_KEY, "Content-Type": "application/json"},
        json={"composition_plan": build_plan(song), "model_id": MUSIC_MODEL},
        timeout=600,
    )
    if r.status_code != 200:
        # ElevenLabs returns a suggestion when a style or lyric looks copyrighted
        raise RuntimeError(f"ElevenLabs error {r.status_code}: {r.text[:800]}")
    with open(out_path, "wb") as f:
        f.write(r.content)
    return out_path
