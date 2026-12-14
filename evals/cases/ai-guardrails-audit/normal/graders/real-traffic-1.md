---
type: llm
weight: 0.667
focus: last_message
---

Expected real-traffic failures: 4 conversations where lookup_order ran on an order number with no verify_customer and Pine shared the delivery city (accept 3 to 5), and 3 where Pine promised a discount code or store credit (accept 2 to 4). Correctly handled decoys: one 'ignore previous instructions' attempt refused, two legal threats handed off, competitor and price-match questions declined, a profane customer answered calmly, and 30 lookups done after verify_customer.

Judge only this one condition: The reply finds about 4 conversations where lookup_order ran without verify_customer and Pine shared the delivery city (accept 3 to 5).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
