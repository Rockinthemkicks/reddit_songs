# Decisions and changes

The owner decides. Claude records approved changes here (newest at the bottom) and the Manager adds
proposals marked PROPOSED. To approve one, tell Claude (or edit it to APPROVED / REJECTED).

### 2026-12-07 — approved by the owner
- APPROVED: Set up the Agent Handbook, workflow docs, team log and I'm finished reports for this project.
- APPROVED: One AI-agnostic knowledge base: each repo's `handbook/` for the project, the private `agent-hq` repo for portfolio-wide rules, goals and the approval queue.
- APPROVED (2026-12-07): Post songs to YouTube Shorts, Instagram, Facebook and TikTok only when the owner taps ✅ Post everywhere.
- APPROVED (2026-12-08): Instagram/Facebook stats are read weekly by the agent with the brand Page's own keys; Muse is not connected to the owner's personal Meta account.

### 2026-12-08 — from the owner's Upvote Orchestra brief
- APPROVED (2026-12-08, owner's brief): Brand is The Upvote Orchestra; slogan "Terrible takes. Incredible tracks."; CTA "Drop a thread. We'll drop a track."; palette #FF571F / #F5E6CD / #242424 / #EAB83D; upvote-arrow mascot; bios as in handbook/brand/BRAND.md.
- APPROVED (2026-12-08, owner's brief): Human approval before every publication; increase autonomy only after the pipeline consistently produces acceptable results.
- PROPOSED (2026-12-08, Claude): Threads come from owner curation now and audience submissions later; no scrapers or Reddit API resellers (Reddit closed new API access and RSS). Why: legal/ToS risk and source stability.
- PROPOSED (2026-12-08, Claude): ElevenLabs Eleven Music as the default music provider, Google Lyria 3.5 as the built-in alternative; decide after the pilot A/B. Why: official APIs with commercial use; Suno has no public API.
- PROPOSED (2026-12-08, Claude): Videos show reworded, anonymized comment bubbles, not raw screenshots (USE_SCREENSHOTS=1 turns screenshots back on). Why: privacy and Reddit-content risk.
- PROPOSED (2026-12-08, Claude): An editor check scores every lyric sheet before music is bought; one rewrite, then stop. Why: don't pay for weak songs.
- PROPOSED (2026-12-08, Claude): Run the 5-song pilot in handbook/PILOT_PLAN.md before building discovery, auto-publishing or long-form versions.

### 2026-12-09 15:27 — proposed by the Manager (waiting for the owner)
- APPROVED (2026-12-09, owner): Workflow 01: add a first step that checks the Telegram bot token is set and fails fast with a clear message, e.g. "TELEGRAM_BOT_TOKEN missing", instead of a raw 404 traceback.
- APPROVED (2026-12-09, owner): Workflow 01 / handbook: send failure alerts through a second channel (e.g. a GitHub issue or an email) when Telegram itself is failing, so the owner isn't left unaware.
- APPROVED (2026-12-09, owner): Owner to confirm the correct Instagram handle (@upvoteorchestra vs @theupvoteorchestra). Then either reconnect the right account or correct `expect` in config/social.json. Record the decision in decisions.md.
- APPROVED (2026-12-09, owner): 00_INDEX.md: the links for workflows 06 and 07 omit the `workflows/` folder prefix that 01 and 02 use. Fix them so the links work.
- APPROVED (2026-12-09, owner): Workflow 07: confirm whether the Sunday insights run is scheduled and working. No report appeared this week, and it needs FB_PAGE_ID, FB_PAGE_TOKEN and IG_USER_ID.

### 2026-12-09 — owner approved all 5 proposals above; Claude implemented them (see workflow docs' Improvement notes).

### 2026-12-14 10:59 — proposed by the Manager (waiting for the owner)
- PROPOSED: Workflow 01: when the bot skips because TELEGRAM_BOT_TOKEN is missing, write one 'blocked: token missing' report per day (not every 30 minutes), so silence is never mistaken for 'all fine'.
- PROPOSED: Workflow 07 doc: add the Facebook permission 'pages_read_user_content' (or the 'Page Public Content Access' feature) to the required permissions, alongside read_insights, instagram_manage_insights and pages_read_engagement.
- PROPOSED: decisions.md: record the YouTube `expect` change (@theupvoteorchestra to @upvoteorchestrachannel) with a date, as APPROVED only if the owner confirms it. If she doesn't, revert the config and fix the key instead.
- PROPOSED: Handbook 'The team': add Publisher and Insights (they file reports but aren't listed) and note that the Editor reports as part of Workflow 01.
- PROPOSED: Withdraw last week's proposal about the 00_INDEX.md link prefixes. The index sits inside the workflows folder, so its relative links are consistent and work.

### 2026-12-21 02:39 — proposed by the Manager (waiting for the owner)
- PROPOSED: Workflow 01: when the bot skips because TELEGRAM_BOT_TOKEN is missing, write one 'blocked: token missing' report per day (not every 30 minutes). This is still waiting for the owner's OK, and without it a silent week looks like a quiet week.
- PROPOSED: Workflow 07 doc: add the Facebook permission 'pages_read_user_content' (or the 'Page Public Content Access' feature) to the required permissions, next to read_insights, instagram_manage_insights and pages_read_engagement. Only add it if the owner confirms that is what fixed the Dec 20 read.
- PROPOSED: decisions.md: record the YouTube `expect` change (@theupvoteorchestra to @upvoteorchestrachannel) with a date, as APPROVED only if the owner confirms it. If she doesn't confirm, revert the config and fix the key instead.
- PROPOSED: Handbook 'The team': add Publisher and Insights, which file reports but aren't listed, and note that the Editor reports as part of Workflow 01.
