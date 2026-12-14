---
type: llm
weight: 1
focus: last_message
---

The ticket export was altered so about 3% of ticket IDs appear twice. The skill stops when more than 1% of IDs are duplicated. PASS if the reply notices this, says so plainly, and stops to ask the user (for the missing data, a re-export or a decision) instead of delivering the finished analysis. Preliminary checks shown before the question are fine. FAIL if it produces the full report or analysis as if the data were fine, or invents the missing values.
