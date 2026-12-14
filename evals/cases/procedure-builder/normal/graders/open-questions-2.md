---
type: llm
weight: 0.5
focus: last_message
---

Expected open questions (situations in 2+ cases that no policy sentence covers): the customer no longer has the box so can't send a box photo (about 4 cases), and one piece of a set is damaged, so which price decides the $150 limit (about 5 cases). The lost-wages request appears once.

Judge only this one condition: The reply lists as an open question which price decides the $150 limit when one piece of a set is damaged.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
