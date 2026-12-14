---
type: llm
weight: 1.0
focus: last_message
---

Planted ground truth: tracking an order that hasn't arrived is the largest reason, 14% of all items (accept 10% to 24% of the build or test set; a narrower 'order in transit' reason counts). Orders and delivery (tracking, missing packages, address changes, cancellations, rescheduling) is 31% of items; it may be one category or split into two, and then the returns category may be the largest single category. Reasons that must exist in some form (merges with a neighbour are fine): report a damaged item, start a return, check a refund status, cancel an order, change a delivery address, fix a promo code, dispute a charge, reset a password, check a gift card balance, ask for a price match.

Judge only this one condition: Tracking an order (or a narrower 'order in transit' reason) is the largest reason, with a share from 10% to 24% of the build or test set.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
