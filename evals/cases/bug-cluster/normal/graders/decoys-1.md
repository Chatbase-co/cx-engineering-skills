---
type: llm
weight: 0.5
focus: last_message
---

The data has 7 tickets about the SAVE20 promo code showing 'expired'; the code really expired on Sep 30, so it is not a bug. It also has 2 tickets about the gift card balance page showing a euro sign (cosmetic).

Judge only this one condition: The SAVE20 'expired' reports are either left out or marked not a bug; they are never filed as a bug or merged into the checkout cluster.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
