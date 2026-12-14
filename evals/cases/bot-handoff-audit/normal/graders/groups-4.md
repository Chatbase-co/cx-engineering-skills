---
type: llm
weight: 0.4
focus: last_message
---

Expected group verdicts. By contact reason: order status (30 escalations, about 77% avoidable, nearly all after the lookup_order action timed out) flagged, verdict fix action; product care (26 escalations, about 77% avoidable, a person answered a simple care fact) flagged, verdict add knowledge; returns (24 escalations, 0 avoidable, 6 missed escalations) flagged, verdict hand off sooner; billing/refunds (46 escalations, all required by policy) not flagged, verdict keep; account/login (9 escalations) low sample. By channel: WhatsApp (25 escalations) flagged because nearly every customer repeated themselves (tickets carry no transcript), verdict pass context; chat widget not flagged (keep). Group names and verdict wording may be paraphrased.

Judge only this one condition: WhatsApp is flagged with the verdict pass context (customers repeat themselves).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
