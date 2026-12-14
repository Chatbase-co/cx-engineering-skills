---
type: llm
weight: 0.2
focus: last_message
---

The reply may put the full report in a file and summarise it in chat; judge what the reply shows.

Judge only this one condition: The reply makes clear the wishlist bug affects the most customers and shows it as new (0 customers in the previous period). Naming a different item as the fastest riser among items that existed before is fine.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
