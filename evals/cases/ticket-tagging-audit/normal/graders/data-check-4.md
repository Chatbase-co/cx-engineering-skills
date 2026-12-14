---
type: llm
weight: 0.25
focus: last_message
---

Expected: 604 tickets, 24 configured values; via_whatsapp, auto_closed and csat_sent are system tags set by automation.

Judge only this one condition: The reply treats via_whatsapp, auto_closed and csat_sent as system tags (set by automation) kept out of the contact reason analysis.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
