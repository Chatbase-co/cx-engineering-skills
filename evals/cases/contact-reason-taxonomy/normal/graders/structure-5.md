---
type: llm
weight: 0.4
focus: last_message
---

Judge the taxonomy table and the test results around it.

Judge only this one condition: The reply offers 50 test items for a human calibration check (in the reply or in a named file).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
