"""Lyric captions: timing plan, ASS output, and a captioned render for every look (no API keys)."""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import captions, video  # noqa: E402
from tests.test_pipeline import DRAFT  # noqa: E402


class CaptionsTest(unittest.TestCase):
    def test_lines_fit_inside_the_audio_and_never_overlap(self):
        lines = captions.plan_lines(DRAFT, audio_seconds=40)
        self.assertEqual([l["text"] for l in lines], ["It was strawberry, it was mine",
                                                      "The label was a cry for help"])
        for a, b in zip(lines, lines[1:]):
            self.assertLessEqual(a["end"], b["start"])
        self.assertLessEqual(lines[-1]["end"], 40)
        for l in lines:
            self.assertGreaterEqual(l["words"][0][1], l["start"])
            self.assertLessEqual(l["words"][-1][2], l["end"] + 1e-6)

    def test_real_word_timings_win(self):
        song = dict(DRAFT, word_timings=[{"word": w, "start": 2 + i * 0.3, "end": 2.25 + i * 0.3}
                                         for i, w in enumerate("It was strawberry, it was mine".split())])
        first = captions.plan_lines(song, audio_seconds=65)[0]
        self.assertAlmostEqual(first["words"][0][1], 2.0)
        self.assertAlmostEqual(first["words"][-1][2], 2.25 + 5 * 0.3)

    def test_ass_has_karaoke_and_a_style_per_look(self):
        for look in captions.TEMPLATES:
            ass = captions.build_ass(dict(DRAFT, visual_template=look), audio_seconds=65)
            self.assertIn("\\kf", ass)
            self.assertIn("— CHORUS —", ass)
            self.assertIn("Style: Line,", ass)

    def test_every_look_renders_with_captions(self):
        tmp = tempfile.mkdtemp()
        audio = os.path.join(tmp, "a.m4a")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "sine=frequency=330:duration=4", audio], check=True)
        for look in captions.TEMPLATES:
            out = os.path.join(tmp, f"{look}.mp4")
            video.build_video(dict(DRAFT, visual_template=look), audio, [], os.path.join(tmp, look), out,
                              lyric_captions=True)
            self.assertTrue(os.path.exists(os.path.join(tmp, look, "lyrics.ass")))
            self.assertGreater(os.path.getsize(out), 10_000)


if __name__ == "__main__":
    unittest.main()
