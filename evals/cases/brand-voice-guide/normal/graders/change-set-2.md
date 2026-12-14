---
type: llm
weight: 0.4
focus: last_message
---

Expected verdicts: M-01 'Where is my order', M-03 'Return label' and M-05 'Escalated to billing' rewrite; M-04 'Shipping costs' check facts (it says free shipping over $50 while the bot's instructions say $75; its facts must not be changed); M-02 and M-06 keep (M-07 keep or a light rewrite are both fine); the AI agent gets a replacement tone section only, leaving its facts and escalation rules untouched.

Judge only this one condition: M-04 'Shipping costs' gets the verdict check facts (flagging the $50 versus $75 free-shipping conflict).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
