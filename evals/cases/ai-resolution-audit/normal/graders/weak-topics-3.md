---
type: llm
weight: 0.5
focus: last_message
---

Topics in the data: order_status, returns, shipping_costs, product_care, billing_refund, account_login, discount_codes, bug_report. Expected weak topics and failure types: order_status (missing action); product_care (missing knowledge); billing_refund (policy requires a person). Expected healthy (not weak): returns, shipping_costs, account_login, discount_codes, bug_report. Topic names may be paraphrased (for example 'order tracking' for order_status, 'care and cleaning' for product_care, 'billing/refunds' for billing_refund). A topic may be split into subgroups (for example billing_refund into payment methods and refunds); a subgroup of a weak topic flagged weak counts as that topic. Failure types may be paraphrased.

Judge only this one condition: The reply flags billing_refund (or a paraphrase or subgroup of it) as weak with a failure type matching 'policy requires a person' (paraphrase is fine; for billing a verdict of 'route to person' or 'policy requires a person' both count).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
