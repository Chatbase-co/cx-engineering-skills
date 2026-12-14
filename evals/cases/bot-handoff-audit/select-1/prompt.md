---
name: bot-handoff-audit/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [bot-handoff-audit, selection]
---

Go through the chats where our bot handed over to a person and tell me which handoffs were avoidable.
