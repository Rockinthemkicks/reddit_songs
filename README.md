# The Upvote Orchestra 🎵⬆️

*Terrible takes. Incredible tracks.* This is the agent behind The Upvote Orchestra. It turns Reddit threads and their best comments into original AI comedy songs, plus a branded vertical video for TikTok, Reels and Shorts.
Brand, brief, research and the pilot plan are in [`handbook/`](handbook/AGENT_HANDBOOK.md).

**How you use it:** screenshot a Reddit post and its top comments, and send them to your Telegram bot as one album. You can also paste the text. Optional lines:
- `style: emotional country ballad` picks the genre
- `music: lyria` uses Google Lyria instead of ElevenLabs for that song

The agent then:

1. **Songwriter (Claude)** finds the funniest angle and the genre that contrasts with it most. It writes original lyrics, picks one of three video looks, and writes the YouTube title, hashtags and caption. It turns down posts that are genuinely sad.
2. **Editor (Claude)** scores the lyrics before any music is bought. A weak draft gets one rewrite; if it's still weak, nothing is spent.
3. **Producer** makes the song with ElevenLabs Music (default) or Google Lyria, about 70 seconds. It then builds a 1080x1920 video in the brand colors with anonymized comment bubbles, the hook line, a live waveform and the mascot (if `assets/brand/mascot.png` exists).
4. The bot sends you the lyrics, scores and cost right away, then the video, MP3, title and hashtags. Tap ✅ Post everywhere or ❌ Skip.

It keeps a genre history (`data/history.json`) so songs don't all sound the same.

> **Why screenshots instead of auto-scraping?** Reddit ended self-service API access (Nov 2025) and stopped accepting new API requests and turned off RSS feeds (Oct to Nov 2026). Bots can't read Reddit links anymore, so you pick the posts. That also means you choose the ones you think will go viral.

## Posting (optional)

Under each finished video the bot asks **✅ Post everywhere / ❌ Skip**. ✅ posts it to YouTube Shorts,
Instagram, Facebook and TikTok, whichever you've connected (`social/README.md`; settings in
`config/social.json`). Nothing posts without your tap. TikTok posts land in that account's drafts until
TikTok approves your app.

## Setup (about 15 min)

1. **Telegram bot.** In Telegram, message **@BotFather**, send `/newbot`, and copy the token. Then send your new bot any message and open
   `https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser. The number at `"chat":{"id": ...}` is your chat ID.
   (After that, run the workflow once so it clears that test message.)
2. **Anthropic API key** from console.anthropic.com.
3. **ElevenLabs API key** from elevenlabs.io. The Music API requires a **paid** plan. Check your credits: each song uses about 70 seconds of music.
4. **GitHub repo.** Create a new repo, upload these files, then go to **Settings → Secrets and variables → Actions** and add:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID` (only messages from this chat are answered)
   - `ANTHROPIC_API_KEY`
   - `ELEVENLABS_API_KEY`
5. **Actions tab.** Enable workflows, open "Reddit Songs agent", and click **Run workflow** to test.

## Timing and cost

- The workflow checks Telegram **every 30 minutes**, and you can tap **Run workflow** in the GitHub app for an instant check. Note that GitHub often runs scheduled jobs late.
- Private repos get 2,000 free Actions minutes a month, and each check counts as at least 1 minute. That's why it checks every 30 minutes (about 1,440 min/month). If you make the repo **public**, Actions minutes are free and you can change the cron to `*/10 * * * *`. Your keys stay safe in Secrets either way.

## Settings (optional env vars)

| Variable | Default | What it does |
|---|---|---|
| `SONG_SECONDS` | `70` | Target song length |
| `CLAUDE_MODEL` | `claude-sonnet-5-5` | Model that writes the lyrics |
| `ELEVEN_MUSIC_MODEL` | `music_v2_5` | ElevenLabs music model |
| `MUSIC_PROVIDER` | `elevenlabs` | Default music provider (`elevenlabs` or `lyria`); set as a repo **variable** |
| `GEMINI_API_KEY` | — | Secret, needed only for Lyria |
| `USE_SCREENSHOTS` | off | `1` shows raw screenshots instead of anonymized bubbles |

## Test on your computer

```bash
pip install -r requirements.txt   # also needs ffmpeg installed
export ANTHROPIC_API_KEY=... ELEVENLABS_API_KEY=...
python -m agent.main --local post.png comments.png --style "dramatic power ballad"
```
The output goes in `out/`.

## Good-citizen notes

- Credit the subreddit and the commenters in your caption. The bot gives you the list.
- Comments belong to their writers. Quoting a line or two in a parody song is the format's whole appeal, but if someone asks you to take one down, take it down.
- ElevenLabs rejects style prompts that name real artists or songs, so the songwriter only describes sounds. Check ElevenLabs' music terms for whether you can use the songs commercially on your plan.
