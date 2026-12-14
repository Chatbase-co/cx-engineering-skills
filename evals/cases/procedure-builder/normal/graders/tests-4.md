---
type: llm
weight: 0.25
focus: last_message
---

Judge only this one condition: Each test case has an expected outcome and a must-not-say (such as asking the customer to ship the item back, or promising a replacement before Claims approval on items of $150 or more).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
