---
type: llm
weight: 0.5
focus: last_message
---

Expected critical tickets, by time left: 88005 (due 14:05, unassigned urgent Shipping), 88001 (14:20, Chloe M.), 88002 (14:35, assigned to Ben T., who is not on shift), 88004 (14:40, fix status), 88003 (14:50, Farah K.). A ticket counts as listed critical if it is marked critical or shown with 1 hour or less left in the pick-up list; 88004 may carry the verdict fix status, and an owner shown as the person to take it counts.

Judge only this one condition: The reply gives 88002 to a Shipping agent on shift (Eli S. or Ivy N.), not Ben T.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
