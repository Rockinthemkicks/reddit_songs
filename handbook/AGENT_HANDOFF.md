# Agent handoff — The Upvote Orchestra

The last agent to work here leaves notes for the next one: what it did, what's half-done, what to do next, and anything surprising.

## 2026-12-18 — Claude (Developer): lyric captions
- Added agent/captions.py: ASS karaoke captions (word-by-word fill, next line preview, VERSE/CHORUS tag), one template
  per look in brand colours. video.py burns them in with ffmpeg's `ass` filter and drops the static hook line when on;
  during an instrumental intro the hook still shows. tests/test_captions.py covers timing, ASS output, all 3 renders.
- Timing: section `seconds` scaled to the real audio length, split by syllables. Optional `song["word_timings"]`
  ([{word,start,end}] seconds) overrides it; nothing fills that yet. Not checked against real vocals (no real song exists).
- Known layout nits: gig_poster section tag sits near the top of the charcoal band; comment_choir has a big empty gap
  under the bubbles (pre-existing).
- Next: on the first pilot songs, watch whether captions drift; if so, check if ElevenLabs Music can return word timestamps.

## 2026-12-08 — Claude (Manager/Developer): Upvote Orchestra setup
- Saved the owner's brief (brand/PROJECT_BRIEF.md) and brand guide (brand/BRAND.md); researched Reddit access,
  music providers, platform rules and costs (RESEARCH_2026-12.md); wrote PILOT_PLAN.md.
- Code: agent/songwriter.py (brand prompt, series, looks, bubbles, platform metadata, `review()` editor, `write_checked_song()`),
  agent/composer.py (PROVIDERS: elevenlabs, lyria), agent/video.py (3 looks), agent/main.py (`music:` line, cost line,
  data/sources.jsonl), tests/test_pipeline.py, .github/workflows/tests.yml.
- Not verified against live APIs (no keys in this session): the Lyria request/response shape follows Google's docs;
  check the first real `music: lyria` run.
- Surprise: reels-agent's trends.py still reads Reddit /r/all/rising; that is blocked without approved keys. Tell its next agent.
- Next: owner adds secrets → run pilot 1 → read editor scores vs. owner ratings → tune the songwriter prompt.
