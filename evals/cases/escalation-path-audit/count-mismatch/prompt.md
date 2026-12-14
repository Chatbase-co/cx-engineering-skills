---
name: escalation-path-audit/count-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [escalation-path-audit, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Tier 2 says Tier 1 escalates too much, and Engineering says half of what reaches them isn't a bug. In this folder: every ticket escalated in the last 28 days (Sep 28 to Oct 25) with full threads, team moves, handover notes with engineering outcomes, and our tier map with the escalation rules. Audit our escalations.
