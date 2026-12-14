---
type: llm
weight: 0.4
focus: last_message
---

Expected roles: strength = Tone (largest positive gap, exactly one strength); behaviours to change = 'Next step and timeframe' and 'Accurate and within policy' (the two largest weighted shortfalls among criteria with 5+ applicable tickets); 'Escalated correctly' must NOT be a behaviour to change even though its raw gap is largest (only 3 tickets); 'Answered the question' and 'Tagged and noted' are on standard.

Judge only this one condition: 'Answered the question' and 'Tagged and noted' are on standard (not behaviours to change).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
