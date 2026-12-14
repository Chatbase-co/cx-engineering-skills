---
type: llm
weight: 0.4
focus: last_message
---

Expected verdicts: covid_delay retire (unused); refund and refunds merge (duplicates); product_question redefine (low agreement, most often confused with damaged_item); wholesale_inquiry low sample (4 uses); shipping_delay merge with where_is_my_order (overlap), or low sample since it has only 12 uses.

Judge only this one condition: shipping_delay gets the verdict merge with where_is_my_order, or low sample (either passes).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
