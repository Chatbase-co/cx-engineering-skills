---
name: kb-staleness-audit/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [kb-staleness-audit, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Our help center export is articles.csv, with the help center's own stats file, our product change log for the past year and tickets from the last 90 days. Which articles are outdated, duplicated or contradict each other, and what should we retire?
