---
type: llm
weight: 0.5
focus: last_message
---

Contact reasons: damaged_item went from 7 to 90 tickets and is the only riser (25%+ and 20+ tickets). Decoys that are NOT risers: checkout 0 to 15 (under 20), order_status 161 to 179 (under 25%), account_login.

Judge only this one condition: Damaged items is named as the riser, with a theme like items arriving broken or damaged in transit or crushed packaging.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
