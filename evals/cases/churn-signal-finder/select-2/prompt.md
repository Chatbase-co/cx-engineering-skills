---
name: churn-signal-finder/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [churn-signal-finder, selection]
---

Find customers mentioning competitors or cancellation in tickets, ranked for customer success.
