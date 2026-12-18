"""Producer (video): 1080x1920 branded vertical video for The Upvote Orchestra.

Three looks the songwriter chooses between, so uploads don't all look the same (YouTube demonetizes
"template with little to no variation" channels):
- record_label  : vintage cream label, spinning-vinyl centerpiece, comment card underneath
- comment_choir : charcoal stage, anonymized comment bubbles stacking up one by one
- gig_poster    : orange/gold sunburst rock-poster with a big title and one bubble per scene
Every look has the brand header, the song title, the hook line and a live waveform.
With lyric captions on (default; captions.py), timed karaoke lyrics replace the static hook line.

Privacy: by default the video shows the songwriter's reworded, anonymized "bubbles", never the raw
screenshots (they carry usernames). Set USE_SCREENSHOTS=1 to show screenshots instead.
Brand palette: handbook/brand/BRAND.md. Optional mascot art: assets/brand/mascot.png (transparent PNG).
"""
import json
import math
import os
import random
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
ORANGE = (255, 87, 31)     # #FF571F burnt orange
CREAM = (245, 230, 205)    # #F5E6CD vintage cream
CHARCOAL = (36, 36, 36)    # #242424 charcoal black
GOLD = (234, 184, 61)      # #EAB83D golden yellow
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASCOT = os.path.join(ROOT, "assets", "brand", "mascot.png")
FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu"]
USE_SCREENSHOTS = os.environ.get("USE_SCREENSHOTS", "") == "1"


def _font(size, style="sans"):
    name = {"sans": "DejaVuSans-Bold.ttf", "serif": "DejaVuSerif-Bold.ttf",
            "regular": "DejaVuSans.ttf"}[style]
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


def _fit_lines(draw, text, style, max_w, max_lines, start=96, floor=40):
    """Largest font size (from start down to floor) that fits text in max_lines."""
    size = start
    while size > floor:
        f = _font(size, style)
        lines = _wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines, size
        size -= 4
    f = _font(floor, style)
    lines = _wrap(draw, text, f, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" ,.(") + "…"
    return f, lines, floor


def _texture(img, strength=18, seed=7):
    """Distressed print texture: speckle noise overlaid on the frame."""
    from PIL import ImageChops
    random.seed(seed)
    noise = Image.effect_noise((img.size[0] // 3, img.size[1] // 3), strength * 2)
    noise = noise.resize(img.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(0.6)).convert("RGB")
    return Image.blend(img, ImageChops.overlay(img, noise), 0.35)


def _text_center(d, y, text, font, fill, shadow=None, spacing=1.15):
    for line in text if isinstance(text, list) else [text]:
        if shadow:
            d.text((W // 2 + 5, y + 5), line, font=font, fill=shadow, anchor="mt")
        d.text((W // 2, y), line, font=font, fill=fill, anchor="mt")
        y += int(font.size * spacing)
    return y


def _upvote(d, cx, cy, s, fill):
    d.polygon([(cx, cy - s), (cx + s, cy), (cx + s // 2, cy), (cx + s // 2, cy + s),
               (cx - s // 2, cy + s), (cx - s // 2, cy), (cx - s, cy)], fill=fill)


def _header(d, fg, accent):
    f = _font(30, "sans")
    _upvote(d, W // 2 - 250, 78, 16, accent)
    d.text((W // 2 + 12, 80), "THE UPVOTE ORCHESTRA", font=f, fill=fg, anchor="mm")
    _upvote(d, W // 2 + 274, 78, 16, accent)


def _bubble(img, x, y, w, text, bg, fg, accent, size=40):
    d = ImageDraw.Draw(img)
    f = _font(size, "regular")
    lines = _wrap(d, text, f, w - 130)[:4]
    h = 50 + len(lines) * int(size * 1.3)
    d.rounded_rectangle([x + 8, y + 8, x + w + 8, y + h + 8], radius=34, fill=(0, 0, 0))
    d.rounded_rectangle([x, y, x + w, y + h], radius=34, fill=bg, outline=accent, width=4)
    _upvote(d, x + 52, y + 46, 20, accent)
    ty = y + 25
    for line in lines:
        d.text((x + 100, ty), line, font=f, fill=fg)
        ty += int(size * 1.3)
    return y + h


def _vinyl(img, cx, cy, r, title, angle=0):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r + 10, cy - r + 14, cx + r + 10, cy + r + 14], fill=(0, 0, 0, 90))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 20))
    for g in range(r - 12, int(r * 0.38), -9):
        d.ellipse([cx - g, cy - g, cx + g, cy + g], outline=(48, 48, 48), width=2)
    # light streak that rotates frame to frame
    a = math.radians(angle)
    d.line([(cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42),
            (cx + math.cos(a) * (r - 14), cy + math.sin(a) * (r - 14))], fill=(90, 90, 90), width=10)
    lr = int(r * 0.36)
    d.ellipse([cx - lr, cy - lr, cx + lr, cy + lr], fill=ORANGE)
    d.ellipse([cx - lr + 14, cy - lr + 14, cx + lr - 14, cy + lr - 14], outline=GOLD, width=4)
    f, lines, _ = _fit_lines(d, title.upper(), "serif", lr * 1.55, 4, start=40, floor=18)
    y = cy - len(lines) * int(f.size * 1.1) // 2
    for line in lines:
        d.text((cx, y), line, font=f, fill=CREAM, anchor="mt")
        y += int(f.size * 1.1)


def _mascot(img, box):
    if not os.path.exists(MASCOT):
        return
    m = Image.open(MASCOT).convert("RGBA")
    m.thumbnail((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    img.paste(m, (box[0], box[1]), m)


def _hook(d, song, y, fill, shadow=None):
    if song.get("_captions"):  # lyric captions (captions.py) take over this band
        return y
    f, lines, _ = _fit_lines(d, f"♪ {song['hook_line']} ♪", "sans", W - 140, 3, start=52, floor=36)
    return _text_center(d, y, lines, f, fill, shadow)


def _sunburst(img, c1, c2, rays=28, center=(W // 2, 700)):
    d = ImageDraw.Draw(img)
    R = 2600
    for i in range(rays):
        a0 = 2 * math.pi * i / rays
        a1 = 2 * math.pi * (i + 0.5) / rays
        d.polygon([center, (center[0] + R * math.cos(a0), center[1] + R * math.sin(a0)),
                   (center[0] + R * math.cos(a1), center[1] + R * math.sin(a1))],
                  fill=c1 if i % 2 else c2)


def _screenshot_panel(img, path, top, box_h):
    shot = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    box_w = W - 120
    scale = min(box_w / shot.width, box_h / shot.height)
    shot = shot.resize((int(shot.width * scale), int(shot.height * scale)), Image.LANCZOS)
    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *shot.size], radius=28, fill=255)
    img.paste(shot, ((W - shot.width) // 2, top + (box_h - shot.height) // 2), mask)


# ---------------- the three looks ----------------

def frame_record_label(song, i, n, panel, out):
    img = _texture(Image.new("RGB", (W, H), CREAM), seed=i)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 150], fill=CHARCOAL)
    _header(d, CREAM, ORANGE)
    f, lines, _ = _fit_lines(d, song["song_title"], "serif", W - 120, 2, start=78, floor=46)
    y = _text_center(d, 190, lines, f, CHARCOAL)
    sub = song.get("series") or (f"a record from {song['subreddit']}" if song.get("subreddit") else "")
    if sub:
        d.text((W // 2, y + 4), sub, font=_font(32, "regular"), fill=ORANGE, anchor="mt")
    if panel.get("screenshot"):
        _screenshot_panel(img, panel["screenshot"], 420, 1000)
    else:
        _vinyl(img, W // 2, 800, 330, song["song_title"], angle=i * 47)
        if panel.get("bubble"):
            _bubble(img, 70, 1190, W - 140, panel["bubble"], (255, 250, 240), CHARCOAL, ORANGE)
    _mascot(img, (W - 300, 1480, W - 30, 1720))
    _hook(d, song, 1500, CHARCOAL)
    img.save(out)


def frame_comment_choir(song, i, n, panel, out):
    img = _texture(Image.new("RGB", (W, H), CHARCOAL), strength=10, seed=i)
    d = ImageDraw.Draw(img)
    _header(d, CREAM, ORANGE)
    f, lines, _ = _fit_lines(d, song["song_title"], "sans", W - 120, 2, start=72, floor=44)
    y = _text_center(d, 150, lines, f, CREAM)
    sub = song.get("series") or "The Comment Section Choir"
    d.text((W // 2, y + 6), sub, font=_font(32, "regular"), fill=GOLD, anchor="mt")
    if panel.get("screenshot"):
        _screenshot_panel(img, panel["screenshot"], 400, 1020)
    else:
        by = 420
        for k, text in enumerate(panel.get("stack", [])):
            left = 60 if k % 2 == 0 else 160
            by = _bubble(img, left, by, W - 220, text, CREAM, CHARCOAL, ORANGE if k % 2 == 0 else GOLD) + 36
            if by > 1380:
                break
    _mascot(img, (30, 1440, 300, 1700))
    _hook(d, song, 1500, CREAM)
    img.save(out)


def frame_gig_poster(song, i, n, panel, out):
    img = Image.new("RGB", (W, H), ORANGE)
    _sunburst(img, ORANGE, GOLD, center=(W // 2, 720 + 10 * (i % 2)))
    img = _texture(img, strength=22, seed=i)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 150], fill=CHARCOAL)
    _header(d, CREAM, ORANGE)
    d.rectangle([0, 170, W, 520], fill=CHARCOAL)
    f, lines, _ = _fit_lines(d, song["song_title"].upper(), "serif", W - 100, 3, start=96, floor=50)
    yy = 345 - len(lines) * int(f.size * 1.05) // 2
    _text_center(d, yy, lines, f, CREAM, shadow=ORANGE, spacing=1.05)
    live = f"LIVE FROM {song['subreddit'].upper()}" if song.get("subreddit") else "LIVE FROM THE COMMENTS"
    d.text((W // 2, 560), live, font=_font(40, "sans"), fill=CHARCOAL, anchor="mt")
    if panel.get("screenshot"):
        _screenshot_panel(img, panel["screenshot"], 640, 800)
    elif panel.get("bubble"):
        _bubble(img, 80, 860, W - 160, panel["bubble"], CREAM, CHARCOAL, CHARCOAL, size=46)
    _mascot(img, (W // 2 - 140, 1160, W // 2 + 140, 1440))
    d.rectangle([0, 1470, W, 1700], fill=CHARCOAL)
    _hook(d, song, 1500, GOLD)
    img.save(out)


LOOKS = {"record_label": frame_record_label, "comment_choir": frame_comment_choir,
         "gig_poster": frame_gig_poster}
WAVE_COLOR = {"record_label": "0x242424", "comment_choir": "0xFF571F", "gig_poster": "0x242424"}


def panels_for(song, screenshots):
    if USE_SCREENSHOTS and screenshots:
        return [{"screenshot": s} for s in screenshots]
    bubbles = [b for b in song.get("bubbles", []) if b.strip()]
    if not bubbles:
        bubbles = [song.get("post_title") or song["song_title"]]
    if song["visual_template"] == "comment_choir":
        return [{"stack": bubbles[:k + 1]} for k in range(len(bubbles))]
    return [{"bubble": b} for b in bubbles]


def audio_seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "json", path], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def render_frames(song, screenshots, workdir):
    os.makedirs(workdir, exist_ok=True)
    look = LOOKS.get(song.get("visual_template"), frame_record_label)
    panels = panels_for(song, screenshots)
    frames = []
    for i, p in enumerate(panels):
        out = os.path.join(workdir, f"frame{i}.png")
        look(song, i, len(panels), p, out)
        frames.append(out)
    return frames


def build_video(song, audio_path, screenshots, workdir, out_path, lyric_captions=None):
    from . import captions
    use_caps = captions.ENABLED if lyric_captions is None else lyric_captions
    use_caps = use_caps and any(s.get("lines") for s in song.get("sections", []))
    frames = render_frames(dict(song, _captions=use_caps), screenshots, workdir)
    dur = audio_seconds(audio_path)
    per = dur / len(frames)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for f in frames:
        cmd += ["-loop", "1", "-t", f"{per:.3f}", "-framerate", "30", "-i", f]
    cmd += ["-i", audio_path]
    a = len(frames)
    color = WAVE_COLOR.get(song.get("visual_template"), "0xFF571F")
    concat = "".join(f"[{i}:v]" for i in range(a)) + f"concat=n={a}:v=1:a=0,format=yuv420p[bg]"
    waves = (f"[{a}:a]showwaves=s=1000x150:mode=cline:rate=30:scale=sqrt:"
             f"colors={color}:draw=full,format=rgba[w]")
    overlay = "[bg][w]overlay=40:1730:format=rgb,format=yuv420p[v]"
    if use_caps:
        ass = captions.write_ass(song, os.path.join(workdir, "lyrics.ass"), audio_seconds=dur,
                                 mascot=os.path.exists(MASCOT))
        overlay = overlay.replace("[v]", "[o];[o]" + captions.ffmpeg_filter(ass) + "[v]")
    cmd += ["-filter_complex", f"{concat};{waves};{overlay}",
            "-map", "[v]", "-map", f"{a}:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    return out_path
