# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-07, Songwriter + Producer → Songwriter + Producer): Workflow 01 failed with:     raise HTTPError(http_error_msg, response=self) requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.telegram.org/bot/getUpdates. Check this before repeating the step.
- **#2** (2026-12-09, Publisher → Publisher): Workflow 06 failed with: ❌ instagram: @upvoteorchestra — WRONG ACCOUNT, expected @theupvoteorchestra ➖ tiktok: keys missing. Check this before repeating the step.

## Recent problems

- 2026-12-09 15:06 **Publisher** (workflow 06): instagram: ❌ @upvoteorchestra — WRONG ACCOUNT, expected @theupvoteorchestra; Run failed (exit 1). Last output: [report] blocked: instagram: ❌ @upvoteorchestra — WRONG ACCOUNT, expected @theupvoteorchestra | [report] finding: tiktok: ➖ keys missing | ➖ youtube: keys missing | ✅ facebook: Page "The Up
- 2026-12-09 11:19 **Songwriter + Producer** (workflow 01): Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py",
- 2026-12-08 21:04 **Songwriter + Producer** (workflow 01): Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py",
- 2026-12-08 11:59 **Songwriter + Producer** (workflow 01): Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py",
- 2026-12-07 23:25 **Songwriter + Producer** (workflow 01): Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py",

## Reports (newest first)

```
[Manager] Finished — 2026-12-09 15:10 · Workflow weekly review
• Did: Weekly review of the team log
• Key findings:
   – 7 reports from Publisher, Songwriter + Producer; 5 needed attention.
   – 2 active lessons.
• Blocked: nothing
```

```
[Publisher] NEEDS ATTENTION — 2026-12-09 15:06 · Workflow 06
• Key findings:
   – youtube: ➖ keys missing
   – facebook: ✅ Page "The Upvote Orchestra"
   – tiktok: ➖ keys missing
• Blocked:
   – instagram: ❌ @upvoteorchestra — WRONG ACCOUNT, expected @theupvoteorchestra
   – Run failed (exit 1). Last output: [report] blocked: instagram: ❌ @upvoteorchestra — WRONG ACCOUNT, expected @theupvoteorchestra | [report] finding: tiktok: ➖ keys missing | ➖ youtube: keys missing | ✅ facebook: Page "The Upvote Orchestra" | ❌ instagram: @upvoteorchestra — WRONG ACCOUNT, expected @theupvoteorchestra | ➖ tiktok: keys missing
• Links: https://github.com/Rockinthemkicks/reddit_songs/actions/runs/48416605895
```

```
[Publisher] Finished — 2026-12-09 14:43 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ➖ keys missing
   – facebook: ➖ keys missing
   – instagram: ➖ keys missing
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Publisher] Finished — 2026-12-09 12:54 · Workflow 06
• Did: Run finished
• Key findings:
   – youtube: ➖ keys missing
   – facebook: ➖ keys missing
   – instagram: ➖ keys missing
   – tiktok: ➖ keys missing
• Blocked: nothing
```

```
[Songwriter + Producer] NEEDS ATTENTION — 2026-12-09 11:19 · Workflow 01
• Blocked: Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py", line 1167, in raise_for_status |     raise HTTPError(http_error_msg, response=self) | requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.telegram.org/bot/getUpdates
• Links: https://github.com/Rockinthemkicks/reddit_songs/actions/runs/48372280790
```

```
[Songwriter + Producer] NEEDS ATTENTION — 2026-12-08 21:04 · Workflow 01
• Blocked: Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py", line 1167, in raise_for_status |     raise HTTPError(http_error_msg, response=self) | requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.telegram.org/bot/getUpdates
• Links: https://github.com/Rockinthemkicks/reddit_songs/actions/runs/48225664611
```

```
[Songwriter + Producer] NEEDS ATTENTION — 2026-12-08 11:59 · Workflow 01
• Blocked: Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py", line 1167, in raise_for_status |     raise HTTPError(http_error_msg, response=self) | requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.telegram.org/bot/getUpdates
• Links: https://github.com/Rockinthemkicks/reddit_songs/actions/runs/48136451118
```

```
[Songwriter + Producer] NEEDS ATTENTION — 2026-12-07 23:25 · Workflow 01
• Blocked: Run failed (exit 1). Last output:            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |   File "/home/runner/work/reddit_songs/reddit_songs/agent/telegram_api.py", line 12, in _call |     r.raise_for_status() |   File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/requests/models.py", line 1167, in raise_for_status |     raise HTTPError(http_error_msg, response=self) | requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.telegram.org/bot/getUpdates
• Links: https://github.com/Rockinthemkicks/reddit_songs/actions/runs/48002092239
```

