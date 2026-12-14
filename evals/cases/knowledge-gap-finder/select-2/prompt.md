---
name: knowledge-gap-finder/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [knowledge-gap-finder, selection]
---

Find the topics where the bot says 'I don't have information on that' and rank them by how often they come up.
