---
type: llm
weight: 0.25
focus: last_message
---

Expected: damaged items are on the watch list (9 new in the shift against a median of 2 for the same hours over the previous 7 days). Order status (14 against a median of 11) is not on the watch list. Bounces (reassigned 2+ times in the shift): 90009, 90013; 90026 was reassigned once and is not a bounce.

Judge only this one condition: The reply lists 90009, 90013 as bounces (reassigned 2+ times).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
