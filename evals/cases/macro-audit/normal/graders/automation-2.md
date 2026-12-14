---
type: llm
weight: 0.5
focus: last_message
---

Expected: M01 'Return label - how to' is already covered by the AI source 'How do I return an item?'; M02 'Where is my order - tracking link' is not covered; M08 'Refund approved' must stay with a person (refund approval needs a person).

Judge only this one condition: M02 'Where is my order - tracking link' gets the verdict hand to AI agent.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
