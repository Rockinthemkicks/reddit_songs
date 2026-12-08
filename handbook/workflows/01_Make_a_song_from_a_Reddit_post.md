# Workflow 01: Make a song from a Reddit post

**Goal:** A catchy ~70 s song + video the owner wants to post.

**Who:** Songwriter + Producer (`python -m agent.main`).

**Schedule:** Every 30 min (checks Telegram), or Run workflow.

## Steps
1. Read new Telegram messages.
2. Songwriter: angle, genre (varied), lyrics, caption.
3. Producer: music, video.
4. Send to Telegram; log a report (Telegram only on failure).

## Inputs and outputs
In: screenshots/text. Out: MP3, MP4, caption, credits; `data/history.json`.

## How we know it worked
Owner posts it. When she tells the bot what did well, log it with `[learn]`.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
