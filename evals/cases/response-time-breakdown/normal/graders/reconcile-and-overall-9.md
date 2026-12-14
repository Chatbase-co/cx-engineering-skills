---
type: llm
weight: 0.222
focus: last_message
---

Expected: 703 tickets in the window (721 before), matching the help desk report; 31 excluded with no agent reply (spam or closed without a reply; accept within 3); about 9 solved tickets excluded from the time split for gaps in status history (accept 6 to 14); calendar hours (no targets). Overall first response median 2.9 h (accept within 0.3), p90 7.6 h (accept within 1.0); resolution median 20.5 h (accept within 1.5), p90 33.1 h (accept within 3). Previous window: first response median 2.8 h, resolution median 20.0 h.

Judge only this one condition: The reply reports the previous window's first response median of about 2.8 h and resolution median of about 20.0 h.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
