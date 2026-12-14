---
name: bug-cluster/select-2
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [bug-cluster, selection]
---

Group the tickets reporting the same bug and draft a Jira issue for each one.
