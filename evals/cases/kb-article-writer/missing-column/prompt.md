---
name: kb-article-writer/missing-column
runs: 2
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]
tags: [kb-article-writer, failure-mode]
---

Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix). Please rewrite our help center article on changing the delivery address of an order. current_article.md is the live article, delivery_address_doc.md is the product doc from our Orders team, tickets.csv has our tickets from the last 90 days and macros.csv has the macros used on them. It's for all customers, on the website and in the app.
