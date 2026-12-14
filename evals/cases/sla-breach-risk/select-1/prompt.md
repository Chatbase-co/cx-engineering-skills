---
name: sla-breach-risk/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [sla-breach-risk, selection]
---

Which open tickets are about to breach SLA in the next 4 hours?
