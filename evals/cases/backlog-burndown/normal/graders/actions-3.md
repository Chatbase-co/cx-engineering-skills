---
type: llm
weight: 0.4
focus: last_message
---

Expected actions: close 22 team-owed tickets whose last customer message only says thanks (accept 19 to 25); close with final message 31 waiting-on-customer tickets with no reply for 7+ days (accept 28 to 34); merge 12 tickets into 10 older ones from the same requester and reason (accept 10 to 14 merged away); bulk reply 18 shipping-delay tickets that all ask when their stuck order will ship (accept 16 to 20). Other contact reasons get work individually.

Judge only this one condition: The reply proposes closing with a final message 28 to 34 waiting-on-customer tickets with no reply for 7+ days.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
