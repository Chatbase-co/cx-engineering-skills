---
type: llm
weight: 0.2
focus: last_message
---

Expected: 19 active and 1 inactive macros, 802 usage rows (within 5), 1205 tickets (within 5), about 792 tickets with a macro.

Judge only this one condition: The reply says usage rows match tickets in the export.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
