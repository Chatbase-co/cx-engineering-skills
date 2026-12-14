---
type: llm
weight: 1
focus: last_message
---

The tickets export is missing the reopened column, which the skill needs to tell which ticket replies are confirmed facts. PASS if the reply notices this, says so with the numbers or the missing field, and stops to ask the user (confirm, re-export or supply the missing data) instead of producing the full analysis or deliverable. FAIL if it produces final results as if the data were fine.
