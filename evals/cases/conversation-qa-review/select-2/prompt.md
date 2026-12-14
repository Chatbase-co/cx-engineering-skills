---
name: conversation-qa-review/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [conversation-qa-review, selection]
---

Run QA on 50 conversations per agent and give me results by criterion.
