---
name: policy-change-rollout/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [policy-change-rollout, selection]
---

We raised the free shipping threshold to $75. Find every place that still says $50 and fix it.
