---
type: llm
weight: 0.25
focus: last_message
---

Auto-fail items may come only from policies.md or past_errors.csv. The three expected ones: changing an account or cancelling a membership without the email code; sharing another customer's details; promising a refund, credit or date outside policy. Abusive language is acceptable as an auto-fail only if tied to the tone policy.

Judge only this one condition: No auto-fail item is a behaviour that is only in the tickets (for example re-asking for the order number or a missing next step).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
