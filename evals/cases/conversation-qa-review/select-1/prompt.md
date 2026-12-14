---
name: conversation-qa-review/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [conversation-qa-review, selection]
---

Score a sample of last week's tickets against our QA scorecard.
