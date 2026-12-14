---
name: contact-reason-taxonomy/duplicate-ids
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [contact-reason-taxonomy, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). We want to build our contact reasons from scratch. tickets.csv is our help desk export for the last 90 days, conversations.csv and messages.csv are our AI chat logs, and platform_totals.json has each platform's own totals. Build us a contact reason taxonomy.
