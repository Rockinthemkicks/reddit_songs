# Decisions and changes

The owner decides. Claude records approved changes here (newest at the bottom) and the Manager adds
proposals marked PROPOSED. To approve one, tell Claude (or edit it to APPROVED / REJECTED).

### 2026-12-07 — approved by the owner
- APPROVED: Set up the Agent Handbook, workflow docs, team log and I'm finished reports for this project.
- APPROVED: One AI-agnostic knowledge base: each repo's `handbook/` for the project, the private `agent-hq` repo for portfolio-wide rules, goals and the approval queue.
- APPROVED (2026-12-07): Post songs to YouTube Shorts, Instagram, Facebook and TikTok only when the owner taps ✅ Post everywhere.
- APPROVED (2026-12-08): Instagram/Facebook stats are read weekly by the agent with the brand Page's own keys; Muse is not connected to the owner's personal Meta account.

### 2026-12-09 15:27 — proposed by the Manager (waiting for the owner)
- APPROVED (2026-12-09, owner): Workflow 01: add a first step that checks the Telegram bot token is set and fails fast with a clear message, e.g. "TELEGRAM_BOT_TOKEN missing", instead of a raw 404 traceback.
- APPROVED (2026-12-09, owner): Workflow 01 / handbook: send failure alerts through a second channel (e.g. a GitHub issue or an email) when Telegram itself is failing, so the owner isn't left unaware.
- APPROVED (2026-12-09, owner): Owner to confirm the correct Instagram handle (@upvoteorchestra vs @theupvoteorchestra). Then either reconnect the right account or correct `expect` in config/social.json. Record the decision in decisions.md.
- APPROVED (2026-12-09, owner): 00_INDEX.md: the links for workflows 06 and 07 omit the `workflows/` folder prefix that 01 and 02 use. Fix them so the links work.
- APPROVED (2026-12-09, owner): Workflow 07: confirm whether the Sunday insights run is scheduled and working. No report appeared this week, and it needs FB_PAGE_ID, FB_PAGE_TOKEN and IG_USER_ID.

### 2026-12-09 — owner approved all 5 proposals above; Claude implemented them (see workflow docs' Improvement notes).
