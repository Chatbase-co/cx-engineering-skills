---
type: llm
weight: 0.25
focus: last_message
---

Judge only the rewritten article in the reply (not the data check, rule table or other notes around it).

Judge only this one condition: The first sentence under each heading answers that heading on its own (it does not open with 'this', 'it' or 'as above').
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
