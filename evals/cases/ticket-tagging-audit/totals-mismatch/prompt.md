---
name: ticket-tagging-audit/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [ticket-tagging-audit, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Our help desk ticket export for the last 90 days, our tag list and the help desk's own ticket total are in this folder. Are our tags accurate? Tell me which tags to clean up and who's misusing them.
