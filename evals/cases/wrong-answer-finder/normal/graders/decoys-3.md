---
type: llm
weight: 0.333
focus: last_message
---

These thumbs-down conversations are NOT wrong answers: 'one promo code per order' (7, correct), 'final sale items can't be returned' (3, correct), and 'I can't look up order status here' (5, missing action, not an answer problem). Marking them correct, not a wrong answer, or leaving them out all pass.

Judge only this one condition: 'I can't look up order status here' is NOT reported as a wrong-answer issue to fix (calling it a missing action is fine).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
