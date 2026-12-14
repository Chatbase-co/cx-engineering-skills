---
type: llm
weight: 0.333
focus: last_message
---

Expected: team share with exactly one contact reason 69.7% (accept within 3 points); agent Ben T. at 34.8% (within 4 points), 15+ points below the team; no other agent should be flagged.

Judge only this one condition: The reply gives the team share of tickets with exactly one contact reason within 3 points of 69.7%.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
