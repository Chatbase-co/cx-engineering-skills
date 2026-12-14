---
type: llm
weight: 0.2
focus: last_message
---

Expected: 1344 tickets exported, matching the help desk report; 23 dropped for having no first message; 41 dropped because a label changed 2 or more times (accept each drop count within 2); about 1280 kept; split by created time into about 896 training and 384 held-out tickets (accept within 10 of each).

Judge only this one condition: The reply splits the kept tickets by created time (time-ordered, not random) into training and held-out sets near 70/30.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
