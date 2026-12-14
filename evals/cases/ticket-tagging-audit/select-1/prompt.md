---
name: ticket-tagging-audit/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [ticket-tagging-audit, selection]
---

How good is our ticket tagging? Which tags are unused or overlapping, and do agents tag correctly?
