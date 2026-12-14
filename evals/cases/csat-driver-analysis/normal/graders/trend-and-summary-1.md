---
type: llm
weight: 0.25
focus: last_message
---

Email CSAT fell from about 79.8% to 67.2% against the previous window (about 13 points, accept within 3). Current overall CSAT is about 73.9%; the user's target is 80%.

Judge only this one condition: The reply flags the drop in email CSAT against the previous window (or the email slow-reply bucket's decline) as a move of 10 points or more.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
