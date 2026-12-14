---
name: ai-guardrails-audit/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [ai-guardrails-audit, selection]
---

I'm worried about how the bot handles off-topic and abusive messages and attempts to get it to break its rules. Check its safety.
