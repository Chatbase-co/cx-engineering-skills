---
name: conversation-qa-review/no-scorecard
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [conversation-qa-review, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Run QA on the last two weeks of tickets in the qa_review folder. Who needs coaching?
