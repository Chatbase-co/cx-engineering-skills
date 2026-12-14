---
type: llm
weight: 0.2
focus: last_message
---

Judge only this one condition: The reply has a next-steps table of at most 3 rows, each next step with an owner and a skill.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
