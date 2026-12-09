"""End-to-end pipeline test with Claude and the music provider faked (no API keys, no credits).

Run: python -m pytest tests/ -q     (or: python -m unittest discover tests)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import composer, main, songwriter, video  # noqa: E402

DRAFT = {
    "skip": False, "subreddit": "r/AITAH", "post_title": "AITA for eating my roommate's labeled yogurt?",
    "featured_comments": [{"user": "u/someone", "text": "The label was a cry for help"}],
    "song_title": "The Yogurt Had My Name On It", "genre": "power ballad",
    "global_styles": ["power ballad", "dramatic female vocals", "piano", "big drums"],
    "sections": [{"name": "Verse 1", "lines": ["It was strawberry, it was mine"], "seconds": 25},
                 {"name": "Chorus", "lines": ["The label was a cry for help"], "seconds": 30},
                 {"name": "Outro", "lines": [], "seconds": 10}],
    "hook_line": "The label was a cry for help", "caption": "When the yogurt is labeled. #aita",
    "series": "Am I the Asshole: The Musical", "visual_template": "gig_poster",
    "bubbles": ["I ate my roommate's labeled yogurt", "The label was a cry for help"],
    "youtube_title": "AITA: The Yogurt Ballad", "hashtags": ["#aita", "comedy song"],
}


def fake_audio(song, out_path):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=330:duration=4",
                    out_path], check=True)
    return out_path


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.patches = [mock.patch.object(main, "OUT", os.path.join(self.tmp, "out")),
                        mock.patch.object(main, "HISTORY", os.path.join(self.tmp, "history.json")),
                        mock.patch.object(main, "SOURCES", os.path.join(self.tmp, "sources.jsonl")),
                        mock.patch.dict(composer.PROVIDERS, {"elevenlabs": fake_audio})]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_normalize_adds_disclosure_and_cleans_tags(self):
        s = songwriter.normalize(json.loads(json.dumps(DRAFT)))
        self.assertIn("Not affiliated with Reddit", s["caption"])
        self.assertEqual(s["hashtags"], ["aita", "comedysong"])
        self.assertTrue(55 <= composer.song_seconds(s) <= 90)

    def test_rewrite_then_pass_makes_a_video(self):
        reviews = iter([{"scores": {"hook": 5, "humor": 6, "story": 7, "singability": 7, "originality": 8},
                         "verdict": "rewrite", "fixes": "Stronger first line"},
                        {"scores": {"hook": 8, "humor": 8, "story": 7, "singability": 8, "originality": 8},
                         "verdict": "pass"}])
        calls = []

        def fake_claude(system, tool, content, max_tokens=4000):
            calls.append(tool["name"])
            return json.loads(json.dumps(DRAFT)) if tool["name"] == "write_song" else next(reviews)

        with mock.patch.object(songwriter, "_claude", fake_claude):
            song, mp3, mp4 = main.make_song([], "pasted thread text", notify=lambda m: None)
        self.assertEqual(calls, ["write_song", "review_lyrics", "write_song", "review_lyrics"])
        self.assertTrue(os.path.exists(mp4))
        self.assertAlmostEqual(video.audio_seconds(mp4), 4.0, delta=0.3)
        rec = json.loads(open(main.SOURCES).read().splitlines()[-1])
        self.assertEqual(rec["featured_comments"][0]["user"], "u/someone")  # kept internally only

    def test_weak_lyrics_spend_no_music_credits(self):
        bad = {"scores": {"hook": 3, "humor": 4, "story": 5, "singability": 5, "originality": 5},
               "verdict": "rewrite", "fixes": "Not funny"}

        def fake_claude(system, tool, content, max_tokens=4000):
            return json.loads(json.dumps(DRAFT)) if tool["name"] == "write_song" else bad

        with mock.patch.object(songwriter, "_claude", fake_claude), \
                mock.patch.dict(composer.PROVIDERS, {"elevenlabs": mock.Mock(side_effect=AssertionError)}):
            song, mp3, mp4 = main.make_song([], "thread", notify=lambda m: None)
        self.assertTrue(song["skip"])
        self.assertIsNone(mp3)

    def test_every_look_renders(self):
        for look in video.LOOKS:
            s = songwriter.normalize(dict(json.loads(json.dumps(DRAFT)), visual_template=look))
            frames = video.render_frames(s, [], os.path.join(self.tmp, look))
            self.assertGreaterEqual(len(frames), 1)

    def test_lyria_prompt_has_timed_sections(self):
        s = songwriter.normalize(json.loads(json.dumps(DRAFT)))
        p = composer.lyria_prompt(s)
        self.assertIn("[0:00 - ", p)
        self.assertIn("The label was a cry for help", p)


if __name__ == "__main__":
    unittest.main()
