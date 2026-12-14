---
type: llm
weight: 0.25
focus: last_message
---

Expected queue now: team-owed 47, unassigned team-owed 5, urgent or high 5 (or 4 counting team-owed only), waiting on customer 14, on hold 9, SLA breached 1. This shift: created 41, solved 59, reopened 3. Accept each within 2.

Judge only this one condition: The reply reports urgent or high 5 (or 4 counting team-owed only) and SLA breached 1 (accept each within 2).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
