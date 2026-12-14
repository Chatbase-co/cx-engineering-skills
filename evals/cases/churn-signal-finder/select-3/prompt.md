---
name: churn-signal-finder/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [churn-signal-finder, selection]
---

Give CS a list of specific accounts at risk of churning, with the evidence. Not overall sentiment.
