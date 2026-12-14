---
name: sla-breach-risk/queue-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [sla-breach-risk, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). It's 2:00 pm on Monday, October 26 (America/Phoenix). The open queue as of right now, our SLA policy, who's on shift today and the help desk's queue count are in this folder. What's going to breach before end of day, in the next 4 hours, and who should take each one?
