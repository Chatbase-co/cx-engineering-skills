---
type: llm
weight: 0.5
focus: last_message
---

Expected per-label outcomes: gift_cards has only 19 training and 15 held-out tickets, so it is 'low sample' (needs 50+ training and 20+ held-out). account_login gets a keyword rule (password, log in, sign in, locked out or similar) with held-out precision of 90% or more and verdict ship (a reference rule scores 94.7% precision, 81.8% recall). language = es (Spanish) gets a ship rule at 90%+ precision. The catch-all 'other' category must not get a ship rule (do not automate is expected). Category names may be paraphrased.

Judge only this one condition: The reply gives gift_cards (or gift cards, paraphrase allowed) the verdict low sample, or plainly says it has too few tickets to build a rule.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
