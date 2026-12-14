---
type: llm
weight: 0.333
focus: last_message
---

Expected customer outcomes after a failure: conversations hit by a failure 120 counting error statuses only, or 139 counting the confirmed empty results (accept either, within 6), about 14% to 16% of conversations; escalated is the largest outcome (about 52, accept within 8).

Judge only this one condition: The reply reports the conversations hit by a failure as 120 or 139 (either, within 6), or as a share of about 14% to 16% of conversations.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
