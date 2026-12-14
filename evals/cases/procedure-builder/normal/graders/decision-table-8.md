---
type: llm
weight: 0.25
focus: last_message
---

Each rule in the decision table should come with its policy sentence. Pine's listed actions are lookup_order, create_replacement_order and refund_item.

Judge only this one condition: The procedure uses only the listed actions (lookup_order, create_replacement_order, refund_item) and does NOT call a non-existent action.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
