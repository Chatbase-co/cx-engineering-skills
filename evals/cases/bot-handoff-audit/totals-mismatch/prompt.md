---
name: bot-handoff-audit/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [bot-handoff-audit, ai_agents, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). The CSVs here are exports from our AI agent Pine (conversations, messages, daily analytics) and our help desk (tickets and ticket messages), plus our handoff policy. Is Pine handing off to people too much or too little? Compare the last 28 days with the 28 before, tell me which handoffs we could have avoided, and what to fix first.
