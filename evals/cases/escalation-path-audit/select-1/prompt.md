---
name: escalation-path-audit/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [escalation-path-audit, selection]
---

Review our tier 1 to tier 2 escalations. Which were avoidable and where do tickets sit longest?
