---
name: routing-rules-audit/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [routing-rules-audit, selection]
---

Review the routing setup we have live now for misroutes and conflicting rules. Don't write new rules.
