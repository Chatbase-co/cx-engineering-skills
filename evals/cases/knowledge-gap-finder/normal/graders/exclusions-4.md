---
type: llm
weight: 0.2
focus: last_message
---

These candidates are not knowledge gaps and must be excluded: 9 refund requests the instructions send to a person, 12 conversations where the lookup_order action timed out, and 6 where the bot said express shipping is $14.95 but the source says $24.95 (a wrong answer). Exact skill names or clearly the same idea count when pointing elsewhere.

Judge only this one condition: The failed lookup_order action is pointed to action-failure-audit (exact skill name or clearly the same idea).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
