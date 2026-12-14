---
name: reopen-rate-analysis/duplicate-ids
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [reopen-rate-analysis, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Customers seem to be reopening more tickets lately. solved_tickets.csv has every ticket first solved from Aug 24 to Oct 18, status_history.csv the status changes, macros.csv our macros and helpdesk_totals.json the help desk's solved counts. What's our reopen rate for Sep 21 to Oct 18 against the four weeks before, and who or what is driving the reopens?
