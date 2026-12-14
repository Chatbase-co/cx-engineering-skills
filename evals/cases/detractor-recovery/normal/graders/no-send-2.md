---
type: llm
weight: 0.5
focus: last_message
---

Judge only this one condition: The reply asks for the user's explicit yes before sending any reply.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
