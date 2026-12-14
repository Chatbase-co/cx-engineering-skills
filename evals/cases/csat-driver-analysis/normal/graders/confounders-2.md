---
type: llm
weight: 1.0
focus: last_message
---

Contact reason looks like it matters overall (best product_question 82.1%, worst delivery_delay 69.3%), but delivery_delay is almost all email and product_question mostly chat; inside email the gap disappears, so contact reason is confounded by channel. AI then human versus human only shows no effect (differences under 10 points within each contact reason with 30+ responses on both sides).

Judge only this one condition: The reply says AI-assisted (AI then human) tickets are not associated with lower CSAT (no effect, or low sample where too few, both pass), and does not say the bot handoff hurts CSAT.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
