---
name: ai-resolution-audit/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [ai-resolution-audit, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). The CSVs here are exports from our AI agent and help desk. What's our real AI resolution rate for the 28 days ending October 25?
