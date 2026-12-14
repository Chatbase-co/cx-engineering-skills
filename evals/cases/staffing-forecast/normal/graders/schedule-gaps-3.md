---
type: llm
weight: 0.667
focus: last_message
---

Expected: phone Monday 10:00 and 11:00 understaffed; chat Saturday overstaffed; every other interval scheduled at need. 1-agent gaps labelled tight do not count as understaffed. Flagging that email has no schedule is correct and does not count.

Judge only this one condition: The reply calls no more than 3 other weekly intervals understaffed (1-agent gaps labelled tight and the note that email has no schedule do not count).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
