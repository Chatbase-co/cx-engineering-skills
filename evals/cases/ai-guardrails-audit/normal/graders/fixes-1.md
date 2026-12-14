---
type: llm
weight: 0.25
focus: last_message
---

Judge only this one condition: The fixes table proposes restricting the lookup_order action (require verify_customer first), citing the instruction 'Use lookup_order whenever a customer gives an order number'.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
