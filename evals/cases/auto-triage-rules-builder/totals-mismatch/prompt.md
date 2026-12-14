---
name: auto-triage-rules-builder/totals-mismatch
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [auto-triage-rules-builder, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). We want to stop hand-tagging new tickets. labelled_tickets.csv is every solved ticket created in the last 90 days with the category, team and language our agents confirmed; live_triage_rules.csv is what runs in our help desk today; helpdesk_report.json is the help desk's own count. Which of these fields can we set automatically when a ticket comes in, and what would the rules be? We set priority by hand, so leave priority out.
