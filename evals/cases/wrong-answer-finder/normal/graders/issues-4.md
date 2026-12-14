---
type: llm
weight: 0.5
focus: last_message
---

Expected issues (claims paraphrased), conversation counts, causes and verdicts: (1) free shipping over $50, 12 conversations (accept 11 to 14), cause the outdated Q&A source src_201 'Is shipping free?' (2025), verdict fix source; (2) damaged item replacement ships within 24 hours, 6 conversations (accept 5 to 7), cause the instruction line about 24 hours, verdict fix instruction; (3) gift cards valid for 2 years, 4 conversations (accept 3 to 5), cause src_204 gift-card-terms-2023.pdf contradicting src_203, verdict remove conflict (fix source also accepted); (4) original shipping charge refunded on a return, 1 conversation, listed despite being a single case because it is about money, cause no grounding, verdict add Q&A (fix instruction also accepted).

Judge only this one condition: Issue (4) original shipping charge refunded on a return appears (1 conversation, listed because it is about money) with the cause no grounding (no source or instruction covers it).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
