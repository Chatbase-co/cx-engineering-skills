---
name: conversation-qa-review/normal
runs: 3
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [conversation-qa-review]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Run QA on the last two weeks of tickets (October 12 to 25) against our scorecard. Everything is in the qa_review folder, including the scores Maya gave on some of the same tickets. Who needs coaching, and are our reviewers calibrated?
