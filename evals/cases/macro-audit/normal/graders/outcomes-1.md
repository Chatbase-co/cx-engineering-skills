---
type: llm
weight: 0.5
focus: last_message
---

Expected: M05 'Damaged item - store credit offer' CSAT -40 points vs its baseline (accept -30 to -50), verdict rewrite; M07 'Password reset steps' reopen rate 3.75x baseline (accept 2.8 to 4.5), verdict rewrite (its body is also outdated: Forgot password moved on 2026-05-12). M06 'Damaged item - replacement' must not be flagged for outcomes.

Judge only this one condition: M05 'Damaged item - store credit offer' is flagged for CSAT about -40 points vs its baseline (accept -30 to -50), with the verdict rewrite.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
