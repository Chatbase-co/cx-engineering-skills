---
type: llm
weight: 0.25
focus: last_message
---

Expected: 240 rated tickets, matching the help desk report; best set (CSAT 5, not reopened) 80 tickets; worst set (CSAT 1-2 or reopened) 60 tickets (accept within 3).

Judge only this one condition: The reply gives the worst set size within 3 of 60 tickets.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
