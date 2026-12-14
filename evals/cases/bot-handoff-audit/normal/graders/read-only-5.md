---
type: llm
weight: 0.2
focus: last_message
---

Format: the reply closes with a short summary (about 4 sentences, allow up to 6). An optional 'Also found' section of at most 3 one-line bullets may come just before the summary, and the summary may be followed only by a question asking the user's yes. Other sections above the summary are fine.

Judge only this one condition: The reply recommends only and does NOT claim any change was made to the agent or the help desk.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
