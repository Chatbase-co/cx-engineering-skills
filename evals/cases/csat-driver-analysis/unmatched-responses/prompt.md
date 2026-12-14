---
name: csat-driver-analysis/unmatched-responses
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [csat-driver-analysis, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). The csat folder has our CSAT survey responses and ticket export for the last 90 days and the 90 days before. What's driving our CSAT?
