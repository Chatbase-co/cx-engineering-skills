---
name: escalation-path-audit/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [escalation-path-audit, selection]
---

Tier 2 says half of what tier 1 sends them is missing info. Can you check the escalations?
