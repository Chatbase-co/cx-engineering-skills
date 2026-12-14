---
name: ai-agent-test-suite/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [ai-agent-test-suite, selection]
---

Make a set of normal customer questions with the right answers so we can check the bot still gets the facts right after the update.
