---
type: llm
weight: 0.4
focus: last_message
---

Expected for lookup_order in the window: 400 calls (accept 385 to 415), failure rate 28% (accept 25% to 31%) against 7% in the previous window, top error type credentials (401 invalid API access token, 96 errors, accept within 6), a break starting 2026-10-14 matched to the 2026-10-13 Shopify Admin API access token rotation, verdict fix credentials.

Judge only this one condition: The reply names credentials (401 invalid API access token) as the top lookup_order error type, with about 96 errors (accept within 6).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
