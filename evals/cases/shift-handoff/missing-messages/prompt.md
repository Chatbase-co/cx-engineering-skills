---
name: shift-handoff/missing-messages
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [shift-handoff, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). It's 2:00 pm and my shift (6:00 am to 2:00 pm) is ending. The open queue right now, ticket activity for today and the same hours over the last week, the help desk's queue count and who's on the next shift are in this folder. Write the handoff for the next shift.
