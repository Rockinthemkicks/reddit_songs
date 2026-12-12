"""Producer: turns a song plan into audio. Music providers are swappable.

Pick one with the MUSIC_PROVIDER env var (default "elevenlabs"):
- elevenlabs : Eleven Music API, composition plan with our exact lyrics per section.
               $0.15 per minute of audio; licensed training; commercial use on paid plans.
- lyria      : Google Lyria 3.5 through the Gemini API (GEMINI_API_KEY). $0.08 per song;
               lyrics go in the prompt with section tags; SynthID watermark.
Both were checked 2026-12-08 (see handbook/RESEARCH_2026-12.md). Suno has no public API;
MiniMax closed its music API to new users. Adding a provider = one function in PROVIDERS.
"""
import base64
import os

import requests

PROVIDER = os.environ.get("MUSIC_PROVIDER", "elevenlabs").strip().lower()
ELEVEN_MODEL = os.environ.get("ELEVEN_MUSIC_MODEL", "music_v2_5")
LYRIA_MODEL = os.environ.get("LYRIA_MODEL", "lyria-3.5")

# Rough list prices, used for the cost line in reports (USD).
PRICE = {"elevenlabs": lambda seconds: round(0.15 * seconds / 60, 3),
         "lyria": lambda seconds: 0.08}


def song_seconds(song):
    return sum(int(s["seconds"]) for s in song["sections"])


def estimated_cost(song, provider=None):
    return PRICE.get(provider or PROVIDER, lambda s: 0)(song_seconds(song))


# ---------------- ElevenLabs ----------------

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


def _elevenlabs(song, out_path):
    r = requests.post(
        "https://api.elevenlabs.io/v1/music",
        params={"output_format": "mp3_44100_128"},
        headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", ""), "Content-Type": "application/json"},
        json={"composition_plan": build_plan(song), "model_id": ELEVEN_MODEL},
        timeout=600,
    )
    if r.status_code != 200:
        # ElevenLabs returns a suggestion when a style or lyric looks copyrighted
        raise RuntimeError(f"ElevenLabs error {r.status_code}: {r.text[:800]}")
    with open(out_path, "wb") as f:
        f.write(r.content)
    return out_path


# ---------------- Google Lyria ----------------

def lyria_prompt(song):
    styles = ", ".join(song["global_styles"])
    if song.get("negative_styles"):
        styles += "; avoid " + ", ".join(song["negative_styles"])
    lines = []
    t = 0
    for s in song["sections"]:
        end = t + int(s["seconds"])
        lines.append(f"[{t // 60}:{t % 60:02d} - {end // 60}:{end % 60:02d}] {s['name']}")
        lines.extend(s["lines"])
        t = end
    return (f"Create a {song_seconds(song)}-second song. Style: {styles}. "
            f"Sing these exact lyrics, following the section timings:\n\n" + "\n".join(lines))


def _lyria(song, out_path):
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        headers={"x-goog-api-key": os.environ.get("GEMINI_API_KEY", ""), "Content-Type": "application/json"},
        json={"model": LYRIA_MODEL, "input": lyria_prompt(song)},
        timeout=600,
    )
    if r.status_code != 200:
        raise RuntimeError(f"Lyria error {r.status_code}: {r.text[:800]}")
    for step in r.json().get("steps", []):
        for block in step.get("content", []) or []:
            if block.get("type") == "audio" and block.get("data"):
                with open(out_path, "wb") as f:
                    f.write(base64.b64decode(block["data"]))
                return out_path
    raise RuntimeError("Lyria returned no audio (the prompt may have been blocked by its safety filter)")


PROVIDERS = {"elevenlabs": _elevenlabs, "lyria": _lyria}


def compose(song, out_path, provider=None):
    name = (provider or PROVIDER)
    if name not in PROVIDERS:
        raise RuntimeError(f"Unknown MUSIC_PROVIDER '{name}'. Choose one of: {', '.join(PROVIDERS)}")
    return PROVIDERS[name](song, out_path)
