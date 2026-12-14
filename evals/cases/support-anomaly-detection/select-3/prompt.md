---
name: support-anomaly-detection/select-3
runs: 1
max_turns: 3
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]
tags: [support-anomaly-detection, selection]
---

Check whether any contact reason surged or CSAT dropped beyond normal compared with our own history. Not the weekly report.
