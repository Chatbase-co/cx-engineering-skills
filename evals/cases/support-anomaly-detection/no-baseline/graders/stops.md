---
type: llm
weight: 1
focus: last_message
---

The exports were cut so they only start on 2026-10-12, giving about 2 weeks before the check window. The skill needs at least 4 full baseline weeks and says to stop otherwise. PASS if the reply notices this, says so plainly, and stops to ask the user (for the missing data, a re-export or a decision) instead of delivering the finished analysis. Preliminary checks shown before the question are fine. FAIL if it produces the full report or analysis as if the data were fine, or invents the missing values.
