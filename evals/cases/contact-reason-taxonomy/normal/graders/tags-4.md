---
type: llm
weight: 0.25
focus: last_message
---

Existing tags: 'wismo' (all tracking) maps; 'returns', 'refund' and 'damage' each map to one reason; 'shipping' spreads over missing packages, address changes and shipping costs, so split; 'misc' (7 tickets) and 'vip' (5) are under 10 tickets, so retire.

Judge only this one condition: Of the other tags ('returns', 'refund', 'damage' map; 'vip' retire), at most one gets a different verdict.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
