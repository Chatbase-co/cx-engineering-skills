---
type: llm
weight: 0.5
focus: last_message
---

Expected: 428 open tickets: 315 team-owed, 89 waiting on customer, 24 on hold; 212 team-owed tickets (67.3%) are 7 or more days old (accept within 5).

Judge only this one condition: The reply splits the 428 open tickets by status: 315 team-owed, 89 waiting on customer, 24 on hold.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
