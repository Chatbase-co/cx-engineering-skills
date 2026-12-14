---
type: llm
weight: 0.091
focus: last_message
---

Expected signal summary (accept within 1 for each): cancellation intent 2 accounts, competitor mention 2, repeated issue 3, stalled ticket 3, falling CSAT 2, billing dispute 3, with a previous-30-days column. The summary should say 3 high-risk accounts with combined ARR $142,000.

Judge only this one condition: The summary names damaged deliveries as the contact reason shared by high-risk accounts.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
