---
type: llm
weight: 0.333
focus: last_message
---

About 14% of tickets fit no existing value.

Judge only this one condition: The reply reports that tickets fitting no existing reason are above 10%, of its sample or of all tickets.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
