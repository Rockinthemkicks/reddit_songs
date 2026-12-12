# Research and architecture — The Upvote Orchestra (2026-12-08)

Answers to the brief's "Initial development request" (steps 1–6). Prices and policies change; re-check before scaling.
Written by Claude (Manager/Developer).

## 1. What we already have, and what to reuse

| Need in the brief | Already exists | Where | Plan |
|---|---|---|---|
| Agent orchestration, reports, lessons, weekly review | Handbook kit + Manager | this repo `handbook/` (same kit in every repo) | Reuse as is |
| Approval workflow | Telegram ✅ Post everywhere / ❌ Skip | `agent/main.py` + `social/` | Reuse as is |
| Publishing (YT Shorts, FB, IG, TikTok) | `social/publish.py` (shared copy with reels-agent) | here | Reuse; now gets a per-song YouTube title + hashtags |
| Platform stats | `social/insights.py`, weekly | here | Reuse for KPIs |
| Trend discovery | `reels/trends.py` | reels-agent | **Don't reuse its Reddit part.** It reads `/r/all/rising`, which Reddit now blocks without approved keys (see §2) |
| Video QC (playable, has audio, right size/length) | `modules/qc.py` | unplayedhistory | Copy in later when we automate more |
| Cost ledger / budget cap | `modules/costs.py` | unplayedhistory | Copy in if monthly spend goes past ~$20 |
| Word-timed captions (ASS) | `reels/render.py` | reels-agent | Next step for karaoke-style lyric videos (ElevenLabs can return word timestamps) |
| Asset provenance (rights per asset) | `modules/gaming/provenance.py` | narnia-lore | Lighter version done: `data/sources.jsonl` |

Kept separate on purpose: this channel's creative identity, songwriting prompt, music workflow and quality bar.

## 2. Getting Reddit threads legally

- Reddit closed self-service API access in Nov 2025, stopped taking new API requests on Oct 31, 2026, and turned off RSS feeds in Nov 2026. Its remaining public API ends in March 2027. Bots can't legally pull threads anymore.
- Users keep the copyright in their posts. Reddit's license is for Reddit, not for us. Reddit has also sued companies for scraping and commercializing its content (Reddit v. Anthropic), so third-party scrapers are a business risk, not just a technical one.

**What we do instead (compliant):**
1. **Owner curation (now):** the owner reads Reddit like any user and sends screenshots or text to the bot. A human picks, which also improves quality.
2. **Audience submissions (soon):** "Drop a thread. We'll drop a track." Viewers send threads they love. Best of all is the original poster sending their own thread, which gives explicit permission.
3. **Transformation, not reproduction:** original lyrics. At most one short comment line is echoed as the hook. No usernames or identifying details on screen. Sources are logged internally in `data/sources.jsonl`. We honor takedown requests.

Not recommended: paid "Reddit API" resellers and scrapers. They break Reddit's terms, and a channel built on them can lose its whole source overnight.

## 3. Music providers (checked 2026-12-08)

| Provider | Official API | Vocals + our own lyrics | Price | Commercial rights | Verdict |
|---|---|---|---|---|---|
| **ElevenLabs Eleven Music v2.5** | Yes | Yes, exact lyrics and timing per section (composition plan) | $0.15 / minute (~$0.18 for a 70 s song) | Paid plans, all online and offline use except film/TV/radio/studio games. Trained on licensed music (Merlin, Kobalt) | **Primary.** Clearest rights, most control |
| **Google Lyria 3.5** (Gemini API) | Yes | Yes, lyrics in the prompt with section tags | $0.08 / song | Google claims no ownership of outputs. Docs don't spell out commercial terms. SynthID watermark | **Backup / A-B test.** Cheapest. Built in as `MUSIC_PROVIDER=lyria` |
| Mureka v9.5 | Yes (platform.mureka.ai) | Yes (lyrics-first) | ~$0.05–0.23 / song depending on model and reseller | "Full commercial rights" on paid plans; training data undisclosed | Candidate #3 if the first two sound weak |
| Suno | Partner-only beta, no public sign-up | — | — | Terms ban the unofficial wrappers | **Not usable.** Revisit if the API opens |
| MiniMax Music | Closed to new customers since Aug 20, 2026 | — | — | — | Not usable |

All providers block artist-voice imitation and copyrighted lyrics. The songwriter already describes sounds instead of naming artists.

The code supports swapping providers (`agent/composer.py`, one function per provider). Changing it is one setting: `MUSIC_PROVIDER`.

## 4. Platform rules that shape the design

- **YouTube "inauthentic content":** channels of mass-produced or template content with little variation get demonetized, the whole channel at once. AI itself is allowed. → Owner picks every thread, three visual looks, varied genres, and an editor check on every song.
- **AI disclosure:** uploads are flagged as synthetic on YouTube (`label_ai_content` in `config/social.json`), and every caption says "Original AI-generated song." TikTok and Meta auto-label detected AI audio; we label it ourselves anyway.
- **No implied Reddit affiliation:** "Not affiliated with Reddit" goes in every caption and the YouTube bio. We don't use Reddit's logo.

## 5. Architecture (minimum viable, cheap)

```
Owner (or a viewer) ──screenshots/text──▶ Telegram bot
                                              │  GitHub Actions, every 30 min (public repo = free minutes)
                                              ▼
   Songwriter (Claude Sonnet): angle, genre contrast, series, lyrics, look, per-platform metadata
                                              ▼
   Editor (Claude): scores hook/humor/story/singability/originality and safety
        └─ below 6 anywhere → one rewrite → still weak → stop, no music credits spent
                                              ▼
   Producer: MUSIC_PROVIDER (ElevenLabs | Lyria) → MP3
             branded 1080x1920 video (3 looks, anonymized bubbles, waveform, mascot)
                                              ▼
   Telegram: lyrics + scores + cost → video → MP3 → ✅ Post everywhere / ❌ Skip
                                              ▼
   social/publish.py → YouTube Shorts, Instagram, Facebook, TikTok
   Weekly: social insights + Manager review → lessons → better songs
```

Deliberately **not** built yet: autonomous thread discovery, auto-publishing without a tap, multiple music candidates per song, long-form YouTube versions, music distribution. Each comes after the pilot proves the format.

## 6. Cost per video (estimates)

| Item | ElevenLabs route | Lyria route |
|---|---|---|
| Songwriter + editor (Claude Sonnet 5.5: $2 in / $10 out per M tokens; 2–4 calls) | $0.04–0.08 | $0.04–0.08 |
| Music (70 s) | ~$0.18 | $0.08 |
| Video rendering, scheduling (GitHub Actions on a public repo) | $0 | $0 |
| **Per finished video** | **≈ $0.22–0.26** | **≈ $0.12–0.16** |

A redo costs about one more music charge. A 5-song pilot is about $1.25 on ElevenLabs. Running both providers on every pilot song is about $2. At 1 video a day, it's about $7–8 a month on ElevenLabs. The ElevenLabs API needs a paid plan, and the commercial rights come with that plan, so budget the plan fee on top.

## Sources

- Reddit access: techrepublic.com/article/news-reddit-rss-public-api-shutdown · feeder.co/knowledge-base/rss-feed-creation/reddit-rss-shutdown · r/redditdev "Responsible Builder Policy" (Nov 2025)
- Reddit content ownership: rightstech.substack.com/p/reddit-v-anthropic-is-one-to-watch
- ElevenLabs: elevenlabs.io/pricing/api · elevenlabs.io/eleven-music-model-specific-terms · elevenlabs.io/music-api
- Lyria: ai.google.dev/gemini-api/docs/pricing · ai.google.dev/gemini-api/docs/music-generation
- Mureka / MiniMax / Suno: soundgen.ai/ai-music-models · teamday.ai/blog/best-ai-music-models-2026 · wavespeed.ai (Mureka v9.5 pricing) · musicbusinessworldwide.com (Suno API) · mozartai.com/developers/compare/does-suno-have-an-api
- YouTube: support.google.com/youtube/answer/1311392 · techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos
- Claude pricing: platform.claude.com/docs/en/about-claude/pricing
