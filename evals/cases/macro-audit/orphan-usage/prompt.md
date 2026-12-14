---
name: macro-audit/orphan-usage
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [macro-audit, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). These are exports from our help desk: macros, macro usage events, tickets from the last 90 days, plus our product and policy change log and our AI agent's sources. Which macros should we clean up, which ones are hurting CSAT, and what could the AI agent or automations take over?
