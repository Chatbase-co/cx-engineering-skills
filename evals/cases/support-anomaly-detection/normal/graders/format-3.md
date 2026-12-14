---
type: llm
weight: 0.25
focus: last_message
---

The reply may have an optional 'Also found' section of at most 3 one-line bullets before the closing summary, and the summary may be followed only by a question asking the user's yes.

Judge only this one condition: The reply closes with a summary of about three sentences (allow up to 5) naming a first action and a skill; extra sections above it are fine, and it may be followed only by a question asking the user's yes.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
