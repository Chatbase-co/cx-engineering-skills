---
type: llm
weight: 0.143
focus: last_message
---

Judge only this one condition: The M-01 rewrite keeps the placeholders {{order.number}} and {{order.tracking_url}} exactly.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
