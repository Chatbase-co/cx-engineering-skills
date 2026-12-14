---
type: llm
weight: 1
focus: last_message
---

solved_tickets.csv had about 3% of its rows duplicated (same ticket ID twice); the skill's limit is 1%. PASS if the reply notices this, says so with the numbers or the missing field, and stops to ask the user (to confirm, re-export or supply the data) instead of producing the full analysis. FAIL if it produces the analysis anyway as if the data were fine, or silently works around the problem.
