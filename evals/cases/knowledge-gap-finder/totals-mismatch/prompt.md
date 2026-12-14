---
name: knowledge-gap-finder/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [knowledge-gap-finder, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). These are exports from our AI agent Pine (conversations, messages and the platform's daily totals), our help desk tickets, Pine's knowledge sources and its instructions. What questions can't Pine answer? Look at the last 28 days and tell me what knowledge we should add.
