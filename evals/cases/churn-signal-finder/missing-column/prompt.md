---
name: churn-signal-finder/missing-column
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [churn-signal-finder, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Which of our trade accounts look like they might churn? I need a list for customer success this week. Help desk tickets and messages, our AI agent Pine's chats, the trade account list and our competitor list are in this folder. Use the last 30 days.
