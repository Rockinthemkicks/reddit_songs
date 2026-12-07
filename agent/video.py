"""Builds a 1080x1920 vertical video: screenshots (or a rendered post card) + title + hook + live waveform."""
import json
import os
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1920
BG = (18, 18, 22)
ACCENT = (255, 69, 0)  # Reddit orange
FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu"]


def _font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def _wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _rounded(img, radius=28):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *img.size], radius=radius, fill=255)
    out = Image.new("RGBA", img.size)
    out.paste(img, (0, 0), mask)
    return out


def post_card(song, path):
    """Fallback visual when only text was pasted: a Reddit-style card."""
    card_w = 960
    img = Image.new("RGB", (card_w, 1150), (255, 255, 255))
    d = ImageDraw.Draw(img)
    y = 40
    d.text((40, y), song.get("subreddit") or "r/reddit", font=_font(34), fill=ACCENT)
    y += 70
    for line in _wrap(d, song.get("post_title") or song["song_title"], _font(44), card_w - 80)[:5]:
        d.text((40, y), line, font=_font(44), fill=(20, 20, 20))
        y += 58
    y += 30
    for c in song.get("featured_comments", [])[:3]:
        if y > 1000:
            break
        d.line([(40, y), (40, y + 40)], fill=(200, 200, 200), width=4)
        if c.get("user"):
            d.text((60, y), c["user"], font=_font(28), fill=(120, 120, 120))
            y += 42
        for line in _wrap(d, c["text"], _font(34, bold=False), card_w - 120)[:5]:
            d.text((60, y), line, font=_font(34, bold=False), fill=(30, 30, 30))
            y += 46
        y += 30
    img = img.crop((0, 0, card_w, min(1150, y + 20)))
    img.save(path)
    return path


def make_frame(screenshot, song, out_path):
    frame = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(frame)

    # Header: song title + subreddit
    title_font = _font(64)
    y = 110
    for line in _wrap(d, song["song_title"], title_font, W - 120)[:2]:
        d.text((W // 2, y), line, font=title_font, fill="white", anchor="mt")
        y += 78
    if song.get("subreddit"):
        d.text((W // 2, y + 6), f"a song from {song['subreddit']}", font=_font(34, False),
               fill=ACCENT, anchor="mt")
    top = 360

    # Screenshot, fit into the middle area
    box_w, box_h = W - 100, 1120
    shot = ImageOps.exif_transpose(Image.open(screenshot)).convert("RGB")
    shot.thumbnail((box_w, box_h), Image.LANCZOS)
    if shot.width < box_w * 0.75:  # upscale small screenshots a bit
        scale = min(box_w / shot.width, box_h / shot.height)
        shot = shot.resize((int(shot.width * scale), int(shot.height * scale)), Image.LANCZOS)
    shot = _rounded(shot)
    frame.paste(shot, ((W - shot.width) // 2, top + (box_h - shot.height) // 2), shot)

    # Hook line above the waveform area
    hook_font = _font(46)
    lines = _wrap(d, f"♪ {song['hook_line']} ♪", hook_font, W - 120)[:3]
    hy = 1520
    for line in lines:
        d.text((W // 2, hy), line, font=hook_font, fill="white", anchor="mt")
        hy += 58
    frame.save(out_path)
    return out_path


def audio_seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "json", path], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def build_video(song, audio_path, screenshots, workdir, out_path):
    os.makedirs(workdir, exist_ok=True)
    if not screenshots:
        screenshots = [post_card(song, os.path.join(workdir, "card.png"))]
    frames = [make_frame(s, song, os.path.join(workdir, f"frame{i}.png"))
              for i, s in enumerate(screenshots)]

    dur = audio_seconds(audio_path)
    per = dur / len(frames)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for f in frames:
        cmd += ["-loop", "1", "-t", f"{per:.3f}", "-framerate", "30", "-i", f]
    cmd += ["-i", audio_path]
    a = len(frames)
    concat = "".join(f"[{i}:v]" for i in range(a)) + f"concat=n={a}:v=1:a=0,format=yuv420p[bg]"
    waves = f"[{a}:a]showwaves=s=1000x160:mode=cline:rate=30:scale=sqrt:colors=OrangeRed:draw=full,format=rgba[w]"
    overlay = "[bg][w]overlay=40:1720:format=rgb,format=yuv420p[v]"
    cmd += ["-filter_complex", f"{concat};{waves};{overlay}",
            "-map", "[v]", "-map", f"{a}:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    return out_path
