---
name: bot-handoff-audit/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [bot-handoff-audit, selection]
---

I want to know which AI-to-agent transfers last month shouldn't have happened, and which chats should have been transferred but weren't.
