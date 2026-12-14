---
name: ai-resolution-audit/normal
runs: 3
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [ai-resolution-audit]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). The CSVs in this folder are exports from our AI support agent, Pine, and our help desk. What's our real AI resolution rate for the 28 days ending October 25, compared with the 28 days before? Which topics is the bot failing on?
