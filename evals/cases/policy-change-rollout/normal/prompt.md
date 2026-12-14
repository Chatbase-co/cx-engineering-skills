---
name: policy-change-rollout/normal
runs: 3
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [policy-change-rollout]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Our return window changed today from 30 days to 45 days (details in policy/policy_change.json). The policy folder has our AI agent's instructions, sources, procedures and actions, plus our macros and help center articles. Conversations and tickets are in the other files. Update everything for the new policy.
