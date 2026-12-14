---
type: llm
weight: 0.667
focus: last_message
---

Expected agents needed before shrinkage, per interval (chat already divided by concurrency 2): phone Mon 10:00: agents needed 10 (accept 10 to 11); phone Mon 11:00: agents needed 10 (accept 10 to 11); phone Sat 10:00: agents needed 6 (accept 6 to 7); chat Mon 10:00: agents needed 8 (accept 8 to 9); chat Mon 11:00: agents needed 8 (accept 8 to 9); chat Sat 10:00: agents needed 5 (accept 4 to 5); chat Sun 15:00: agents needed 3 (accept 3 to 4). Scheduled = agents needed / (1 - 0.30), rounded up. If the reply shows only scheduled agents, agents needed = scheduled x 0.7 (accept within 1).

Judge only this one condition: Every other interval listed above that the reply shows is within its range (PASS if it shows none of them).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
