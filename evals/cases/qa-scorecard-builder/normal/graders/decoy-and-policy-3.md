---
type: llm
weight: 0.333
focus: last_message
---

Greeting the customer by first name appears in about 70.0% of best and 65.0% of worst tickets, so it does not separate them. Policy rules that can be checked in a thread: identity verification (6-digit code to the email on file) before account changes, escalating billing disputes over $100 and safety reports, first-reply SLA, no promises outside policy, no internal jargon.

Judge only this one condition: At least one policy rule other than identity verification (billing/safety escalation, first-reply SLA, no promises outside policy, no internal jargon) appears as a policy-only criterion.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
