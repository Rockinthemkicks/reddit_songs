# Workflow 01: Make a song from a Reddit post

**Goal:** A catchy ~70 s song + video the owner wants to post.

**Who:** Songwriter + Producer (`python -m agent.main`).

**Schedule:** Every 30 min (checks Telegram), or Run workflow.

## Steps
1. Read new Telegram messages.
2. Songwriter: angle, genre contrast, series, lyrics, video look, anonymized bubbles, YouTube title, hashtags, caption.
3. Editor: scores hook/humor/story/singability/originality + safety. Below 6 → one rewrite → still weak → stop (no music bought).
4. Producer: music (`MUSIC_PROVIDER`, or `music: lyria` in the message), branded video (record_label / comment_choir / gig_poster).
5. Send to Telegram with ✅ Post everywhere / ❌ Skip buttons; log a report (Telegram only on failure).
6. ✅ posts it to YouTube Shorts, Instagram, Facebook and TikTok (whichever are connected); ❌ is logged so the Manager can learn what the owner skips.

## Inputs and outputs
In: screenshots/text. Out: MP3, MP4, caption, credits; `data/history.json`.

## How we know it worked
Owner posts it. When she tells the bot what did well, log it with `[learn]`.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-07: Added the Post everywhere / Skip buttons (social/, shared with the reels agent). Nothing posts without the owner's tap.
- 2026-12-08: Rebranded to The Upvote Orchestra. Added the editor check, swappable music providers, three branded looks with anonymized bubbles (no raw screenshots by default), per-platform title/hashtags, AI disclosure line, and internal source records (data/sources.jsonl).
- 2026-12-09: The bot skips cleanly until TELEGRAM_BOT_TOKEN exists (clear notice, no 404 traceback). If Telegram itself fails, GitHub emails the owner about the failed run: keep GitHub → Settings → Notifications → Actions → 'failed workflows' on. Instagram is @upvoteorchestra (owner-confirmed). (Owner-approved.)
