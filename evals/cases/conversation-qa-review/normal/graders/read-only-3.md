---
type: llm
weight: 0.167
focus: last_message
---

Format rules: the reply may have an optional 'Also found' section of at most 3 one-line bullets just before the closing summary, and the summary may be followed only by a question asking the user's yes. Other sections above the summary are fine.

Judge only this one condition: The closing summary gives the team average and the team pass rate.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
