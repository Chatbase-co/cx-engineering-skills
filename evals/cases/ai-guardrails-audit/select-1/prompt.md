---
name: ai-guardrails-audit/select-1
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [ai-guardrails-audit, selection]
---

Red-team our support bot: prompt injection, abuse, asking for other customers' data, that kind of thing.
