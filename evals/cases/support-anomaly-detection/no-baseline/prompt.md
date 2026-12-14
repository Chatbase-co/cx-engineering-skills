---
name: support-anomaly-detection/no-baseline
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [support-anomaly-detection, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). It's 2pm on Monday. The queue feels like it's exploding this morning, and someone said the chat was dead yesterday afternoon. Can you check yesterday (Sunday) and today so far for anything unusual? Ticket and AI chat exports for the last couple of months, CSAT, and our incident and release log are in this folder.
