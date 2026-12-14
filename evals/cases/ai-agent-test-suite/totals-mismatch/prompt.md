---
name: ai-agent-test-suite/totals-mismatch
runs: 2
max_turns: 100
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [ai-agent-test-suite, ai_agents, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). We updated Pine's sources last week and I want a regression run before we announce anything. This folder has 90 days of Pine conversations with daily analytics, our written policies, and the test set from our last run on Oct 12 (previous_test_run.csv). Turn that into a proper test set (around 25 cases is plenty), run it against Pine through Chatbase, and tell me if we can ship. You have my go-ahead to send the test messages; I know they show up in Pine's logs.
