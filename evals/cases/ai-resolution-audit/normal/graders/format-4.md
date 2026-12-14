---
type: llm
weight: 0.167
focus: last_message
---

Allowed verdicts for the group table: healthy, add knowledge, fix answers, add action, route to person, low sample. The reply should end with a short closing summary of 6 sentences or fewer. An optional 'Also found' section of at most 3 one-line bullets may come right before that summary, and the summary may be followed only by a question asking for the user's yes; neither counts against the summary.

Judge only this one condition: The group table uses only these verdicts: healthy, add knowledge, fix answers, add action, route to person, low sample.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
