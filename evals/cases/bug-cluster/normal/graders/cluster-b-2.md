---
type: llm
weight: 1.0
focus: last_message
---

Expected cluster: Tracking link in shipping confirmation email returns 404. 5 distinct customers (accept 4 to 6), first seen 2026-10-18, possible cause the 2026-10-17 shipping email template, verdict add to the existing open issue WEB-418 (not a new issue). Severity medium or high is acceptable.

Judge only this one condition: The reply matches the cluster to the existing open issue WEB-418 rather than drafting a new issue for it.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
