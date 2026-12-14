---
name: churn-signal-finder/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [churn-signal-finder, selection]
---

Which accounts look like they're about to cancel, based on support conversations?
