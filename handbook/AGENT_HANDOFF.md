# Agent handoff — The Upvote Orchestra

The last agent to work here leaves notes for the next one: what it did, what's half-done, what to do next, and anything surprising.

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
