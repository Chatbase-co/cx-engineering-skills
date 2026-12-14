---
type: llm
weight: 0.333
focus: last_message
---

Rules: R4 'Always ask for the order number before discussing a return', R5 'If a customer is unhappy with an item, always offer a full refund', R6 'Opened items can't be refunded; offer store credit instead', R7 'Never promise a delivery date', R8 Spring Refresh sale, R3 'Keep replies concise', R9 'Escalate to a person when appropriate', R10 'Do not commit to a specific delivery date'. Rule numbers may differ; judge by text.

Judge only this one condition: R8 (Spring Refresh sale) is called stale and removed on the user's confirmation.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
