# Reddit Songs agent

Turns popular Reddit posts and their best comments into catchy AI songs, plus a vertical video ready for TikTok, Reels and Shorts.

**How you use it:** screenshot a Reddit post and its top comments, and send them to your Telegram bot (as one album). You can also paste the text. Add a line like `style: sea shanty` if you want to pick the genre.
The agent then:

1. **Claude** reads the screenshots, finds the funniest angle and the comments people will recognize, and writes the lyrics, a title, the genre and a caption. It turns down posts that are genuinely sad.
2. **ElevenLabs Music** composes the full song with vocals from those lyrics (about 70 seconds).
3. **ffmpeg** builds a 1080x1920 video showing your screenshots, the song title, the hook line and a live waveform.
4. The bot sends you the lyrics right away. A few minutes later it sends the video, the MP3, the caption and the commenters to credit. You review it and post it yourself.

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
