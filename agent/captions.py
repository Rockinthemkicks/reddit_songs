"""Lyric captions: karaoke-style, timed lyrics burned into the video (ASS subtitles via libass).

Why: most viewers scroll with the sound off, and AI vocals are not always clear enough for the
jokes to land. Captions show the line being sung, sweep-highlight each word as it is sung, and
preview the next line underneath.

Each of the three looks in video.py has its own caption template so the captions match the frame:
- record_label  : charcoal serif on cream, words fill burnt orange, gold section tag
- comment_choir : cream sans on charcoal, words fill golden yellow, orange section tag
- gig_poster    : cream serif in the charcoal band, words fill golden yellow, orange outline

Timing, best source first:
1. song["word_timings"]: [{"word": "It", "start": 1.20, "end": 1.41}, ...] (seconds). Use this
   when a music provider returns word timestamps. Words are matched to the lyric lines in order.
2. Otherwise: each section's planned "seconds" (the same plan sent to the music API), scaled to
   the real audio length, split across lines and words by syllable count.
Estimated timing is close but not exact; check the pilot songs by eye before trusting it.

Turn captions off with LYRIC_CAPTIONS=0.
"""
import os
import re

W, H = 1080, 1920
ENABLED = os.environ.get("LYRIC_CAPTIONS", "1") != "0"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# ASS colours are &HAABBGGRR (alpha first, 00 = opaque, then blue, green, red).
def _c(rgb, alpha=0):
    r, g, b = rgb
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


ORANGE, CREAM, CHARCOAL, GOLD = (255, 87, 31), (245, 230, 205), (36, 36, 36), (234, 184, 61)

# Per-look caption templates. "unsung" = colour before the word is sung, "sung" = after.
# Band = the vertical zone the captions live in (between the bubbles and the waveform).
TEMPLATES = {
    "record_label": {"font": "DejaVu Serif", "size": 72, "unsung": CHARCOAL, "sung": ORANGE,
                     "outline": CREAM, "outline_w": 3, "next": CHARCOAL, "tag": ORANGE,
                     "line_y": 1560, "next_y": 1650, "tag_y": 1490, "mascot_side": "right"},
    "comment_choir": {"font": "DejaVu Sans", "size": 70, "unsung": CREAM, "sung": GOLD,
                      "outline": CHARCOAL, "outline_w": 4, "next": CREAM, "tag": ORANGE,
                      "line_y": 1560, "next_y": 1650, "tag_y": 1490, "mascot_side": "left"},
    "gig_poster": {"font": "DejaVu Serif", "size": 72, "unsung": CREAM, "sung": GOLD,
                   "outline": ORANGE, "outline_w": 2, "next": CREAM, "tag": ORANGE,
                   "line_y": 1565, "next_y": 1650, "tag_y": 1485, "mascot_side": None},
}
SIDE_MARGIN = 70
MASCOT_MARGIN = 310  # keeps captions clear of the mascot when assets/brand/mascot.png exists


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def _ts(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _esc(text):
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


def plan_lines(song, audio_seconds=None):
    """List of caption lines: {section, text, start, end, words: [(word, start, end)]}."""
    sections = song.get("sections", [])
    planned = sum(int(s.get("seconds", 0)) for s in sections) or 1
    scale = (audio_seconds / planned) if audio_seconds else 1.0
    out, t = [], 0.0
    for s in sections:
        dur = int(s.get("seconds", 0)) * scale
        lines = [ln.strip() for ln in s.get("lines", []) if ln.strip()]
        if lines:
            # sing in the middle 90% of the section; leave breathing room at the edges
            lead, usable = dur * 0.04, dur * 0.92
            weights = [sum(syllables(w) for w in ln.split()) for ln in lines]
            total = sum(weights) or 1
            lt = t + lead
            for ln, wt in zip(lines, weights):
                ld = usable * wt / total
                words, wt0 = [], lt
                sung = ld * 0.88  # the last bit of each line is held / a breath
                for w in ln.split():
                    wd = sung * syllables(w) / wt
                    words.append((w, wt0, wt0 + wd))
                    wt0 += wd
                out.append({"section": s.get("name", ""), "text": ln, "start": lt, "end": lt + ld,
                            "words": words})
                lt += ld
        t += dur
    if song.get("word_timings"):
        _apply_word_timings(out, song["word_timings"])
    return out


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def _apply_word_timings(lines, timings):
    """Replace estimated word times with real ones, matching words in order (skips mismatches)."""
    i = 0
    for ln in lines:
        new = []
        for w, s, e in ln["words"]:
            j = i
            while j < len(timings) and j < i + 4 and _norm(timings[j]["word"]) != _norm(w):
                j += 1
            if j < len(timings) and _norm(timings[j]["word"]) == _norm(w):
                s, e, i = float(timings[j]["start"]), float(timings[j]["end"]), j + 1
            new.append((w, s, e))
        ln["words"] = new
        ln["start"] = min(ln["start"], new[0][1] - 0.15) if new else ln["start"]
        ln["end"] = max(ln["end"], new[-1][2] + 0.2) if new else ln["end"]
    for a, b in zip(lines, lines[1:]):  # never overlap two lines in the same slot
        a["end"] = min(a["end"], b["start"])


def build_ass(song, audio_seconds=None, mascot=False):
    look = song.get("visual_template") or "record_label"
    tp = TEMPLATES.get(look, TEMPLATES["record_label"])
    ml = mr = SIDE_MARGIN
    if mascot and tp["mascot_side"] == "right":
        mr = MASCOT_MARGIN
    elif mascot and tp["mascot_side"] == "left":
        ml = MASCOT_MARGIN
    cx = (ml + (W - mr)) // 2
    size = tp["size"]
    styles = [
        # Name, Font, Size, Primary(sung), Secondary(unsung), Outline, Back, Bold, ... Align, ML, MR, MV
        f"Style: Line,{tp['font']},{size},{_c(tp['sung'])},{_c(tp['unsung'])},{_c(tp['outline'])},"
        f"&H64000000,-1,0,0,0,100,100,0,0,1,{tp['outline_w']},0,5,{ml},{mr},0",
        f"Style: Next,{tp['font']},{int(size * 0.62)},{_c(tp['next'], 0x70)},{_c(tp['next'], 0x70)},"
        f"{_c(tp['outline'], 0x90)},&H00000000,0,0,0,0,100,100,0,0,1,1,0,5,{ml},{mr},0",
        f"Style: Tag,DejaVu Sans,30,{_c(tp['tag'])},{_c(tp['tag'])},&H00000000,&H00000000,"
        f"-1,0,0,0,100,100,6,0,1,0,0,5,{ml},{mr},0",
    ]
    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
            "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
            "Shadow, Alignment, MarginL, MarginR, MarginV", *styles, "",
            "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    lines = plan_lines(song, audio_seconds)
    ev = []
    # Before the first sung line (intro): show the hook as a teaser so the joke lands in 2 seconds.
    def fit(text):  # shrink long lines so they stay on one row
        est = len(text) * size * 0.55
        return max(40, int(size * min(1.0, (W - ml - mr) / est))) if est else size

    first = lines[0]["start"] if lines else (audio_seconds or 0)
    if song.get("hook_line") and first > 1.0:
        hook = f"♪ {_esc(song['hook_line'])} ♪"
        ev.append(f"Dialogue: 1,{_ts(0)},{_ts(first)},Line,,0,0,0,,"
                  f"{{\\pos({cx},{tp['line_y']})\\fs{fit(hook)}\\fad(150,150)\\1c{_c(tp['sung'])}}}{hook}")
    for k, ln in enumerate(lines):
        s, e = ln["start"], ln["end"]
        # karaoke sweep: \kf durations in centiseconds, gaps become silent \k
        parts, cur = [], s
        for w, ws, we in ln["words"]:
            if ws > cur + 0.01:
                parts.append(f"{{\\k{int(round((ws - cur) * 100))}}}")
            parts.append(f"{{\\kf{max(1, int(round((we - ws) * 100)))}}}{_esc(w)} ")
            cur = we
        text = "".join(parts).rstrip()
        fs = fit(ln["text"])
        pop = "\\fscx92\\fscy92\\t(0,120,\\fscx100\\fscy100)"
        ev.append(f"Dialogue: 2,{_ts(s)},{_ts(e)},Line,,0,0,0,,"
                  f"{{\\pos({cx},{tp['line_y']})\\fs{fs}{pop}}}{text}")
        nxt = lines[k + 1] if k + 1 < len(lines) else None
        if nxt and nxt["start"] - e < 1.5:
            ev.append(f"Dialogue: 1,{_ts(s)},{_ts(e)},Next,,0,0,0,,"
                      f"{{\\pos({cx},{tp['next_y']})}}{_esc(nxt['text'])}")
        if k == 0 or lines[k - 1]["section"] != ln["section"]:
            run = k
            while run + 1 < len(lines) and lines[run + 1]["section"] == ln["section"]:
                run += 1
            send = lines[run]["end"]
            label = re.sub(r"\s+\d+$", "", ln["section"]).upper()
            ev.append(f"Dialogue: 0,{_ts(s)},{_ts(send)},Tag,,0,0,0,,"
                      f"{{\\pos({cx},{tp['tag_y']})\\fad(120,200)}}— {_esc(label)} —")
    return "\n".join(head + ev) + "\n"


def write_ass(song, path, audio_seconds=None, mascot=False):
    with open(path, "w", encoding="utf-8") as f:
        f.write(build_ass(song, audio_seconds, mascot))
    return path


def ffmpeg_filter(ass_path):
    """Filter snippet that burns the captions in. Paths are escaped for the filtergraph."""
    p = ass_path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    return f"ass='{p}':fontsdir='{FONT_DIR}'"
