---
name: kb-staleness-audit/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [kb-staleness-audit, selection]
---

Our help center has 300 articles and I bet half are out of date. Find the stale, duplicate and contradicting ones.
