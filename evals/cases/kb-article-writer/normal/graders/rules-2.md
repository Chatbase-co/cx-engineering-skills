---
type: llm
weight: 0.25
focus: last_message
---

Judge only the rewritten article in the reply (not the data check, rule table or other notes around it).

Judge only this one condition: The article title uses plain words, with no exclamation mark and no marketing words ('easy', 'simple', 'with Harbor & Pine!').
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
