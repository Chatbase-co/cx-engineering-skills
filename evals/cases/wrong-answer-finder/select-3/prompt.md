---
name: wrong-answer-finder/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [wrong-answer-finder, selection]
---

Our bot told a customer we refund shipping costs, which we don't. Find every case like that, where it said something incorrect.
