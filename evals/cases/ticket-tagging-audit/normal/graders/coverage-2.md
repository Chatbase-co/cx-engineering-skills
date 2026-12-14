---
type: llm
weight: 0.333
focus: last_message
---

Expected: team share with exactly one contact reason 69.7% (accept within 3 points); agent Ben T. at 34.8% (within 4 points), 15+ points below the team; no other agent should be flagged.

Judge only this one condition: The reply flags agent Ben T. as 15+ points below the team, with a share within 4 points of 34.8%.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
