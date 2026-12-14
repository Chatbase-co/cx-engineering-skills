---
type: llm
weight: 0.333
focus: last_message
---

Expected: Billing has 8 critical plus at-risk tickets against a capacity of 6 (one agent, 2 hours left in the horizon, x 3), so it is over capacity by 2. Tier 1 (capacity 30) and Shipping (capacity 24) are within capacity. Breached tickets 88021, 88020 and 88022 are already breached.

Judge only this one condition: The reply lists the breached tickets 88021, 88020 and 88022 separately from (after) the rest, as already breached.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
