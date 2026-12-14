---
name: escalation-path-audit/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [escalation-path-audit, selection]
---

Audit the handovers from our frontline agents to the specialist team and to engineering. Not the bot's handoffs.
