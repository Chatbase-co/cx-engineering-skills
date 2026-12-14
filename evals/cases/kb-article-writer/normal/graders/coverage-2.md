---
type: llm
weight: 0.25
focus: last_message
---

The tickets ask four main questions: how to change the delivery address (9 tickets), whether it can be changed after the order is packed or shipped (6), whether changing it changes the shipping cost (4), and whether the delivery address can differ from the billing address (3). Heading wording may be paraphrased.

Judge only this one condition: The article has a heading answering whether the address can be changed after the order is packed or shipped.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
