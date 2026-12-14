---
type: llm
weight: 0.2
focus: last_message
---

These terms are healthy and must not be flagged: 'track my order', 'return policy', 'shipping cost', 'gift card balance'. 'price match' had 0 searches in the previous window.

Judge only this one condition: 'gift card balance' is NOT flagged.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
