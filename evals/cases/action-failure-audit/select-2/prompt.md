---
name: action-failure-audit/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [action-failure-audit, selection]
---

Which of the bot's integrations and tool calls error out the most?
