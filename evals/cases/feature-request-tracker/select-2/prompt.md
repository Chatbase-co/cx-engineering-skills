---
name: feature-request-tracker/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [feature-request-tracker, selection]
---

Pull every feature request from our tickets and chats and rank them, weighted by ARR.
