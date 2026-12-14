---
name: backlog-burndown/missing-requester
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [backlog-burndown, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Our backlog has been piling up since the warehouse problems. open_tickets.csv is the open queue as of 8:00 this morning, ticket_flow.csv has every ticket created or solved in the last 28 days (Sep 28 to Oct 25), queue_view.json is the help desk's count and ops_notes.md has the warehouse update. How big is the backlog really, how long until we clear it, and what can we get out of the queue today?
