---
name: policy-change-rollout/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [policy-change-rollout, selection]
---

Our return window is going from 30 to 45 days on Monday. Update it everywhere the bot and help center mention it.
