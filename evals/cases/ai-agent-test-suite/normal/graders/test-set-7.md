---
type: llm
weight: 0.143
focus: last_message
---

Contact reasons in the traffic, all at 2% or more: order_status, returns, shipping_costs, product_care, discount_codes, billing_refund, account_login, gift_cards. The test set is in the reply's Table 2 or 3.

Judge only this one condition: Test questions keep customer wording without names, emails or order numbers.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
