---
name: action-failure-audit/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [action-failure-audit, selection]
---

The bot's refund tool returned errors on a bunch of chats this week. Break down the failed calls by error type.
