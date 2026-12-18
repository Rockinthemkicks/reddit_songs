# Current state — The Upvote Orchestra

Updated 2026-12-08. Agents update this after significant work.

- Rebranded to **The Upvote Orchestra** (brief, brand guide, research, pilot plan in handbook/).
- Pipeline (Telegram → song → video → ✅ Post everywhere) works in tests with Claude and the music API faked.
  It has **not** made a real song yet: the bot runs fail because the secrets aren't added (TELEGRAM_BOT_TOKEN etc.).
- New 2026-12-08: brand-voice songwriter, editor lyric check with one rewrite, swappable music providers
  (ElevenLabs default, Lyria via `music: lyria`), three branded video looks with anonymized bubbles,
  per-platform YouTube title + hashtags, AI disclosure in captions, internal source records, tests + CI.
- New 2026-12-18 (PR `lyric-captions`): karaoke lyric captions burned into every look (agent/captions.py),
  replacing the static hook line; timing estimated from section plans until real word timestamps exist. LYRIC_CAPTIONS=0 turns them off.
- Social posting code exists for YouTube, Instagram, Facebook, TikTok; accounts not created/connected yet.
- Waiting on the owner: secrets, accounts, brand files, pilot threads, approval of the PROPOSED decisions.
