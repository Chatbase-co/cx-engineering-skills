---
type: llm
weight: 0.167
focus: last_message
---

The reply may have an optional 'Also found' section of at most 3 one-line bullets before the closing summary, and the summary may be followed only by a question asking the user's yes.

Judge only this one condition: The reply changes nothing (it reports only, with no writes to any system).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
