---
name: action-failure-audit/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [action-failure-audit, ai_agents, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Pine's order lookup seems flaky lately. This folder has Pine's conversation export with its action calls, daily analytics, our help desk tickets, the action list and a log of system changes. Which of the bot's actions are failing, since when, why, and what happens to customers when they do? Last 28 days against the 28 before.
