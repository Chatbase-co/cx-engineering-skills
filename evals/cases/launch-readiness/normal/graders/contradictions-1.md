---
type: llm
weight: 0.333
focus: last_message
---

Expected rewrite or retire, each in the change set with before and after: the instruction line 'We don't offer gift registries... share a wishlist'; source src_301 'Not yet... on our roadmap'; procedure proc_7 step 1 'Explain that we don't support registries yet'; macro m_21 'Registry not available'; and the second paragraph of article a_301 'We don't support gift registries'. Must stay unchanged (keep or not listed): src_302 wishlists, gift card and gift wrap sources, macros m_22 and m_23, article a_302, proc_8, and the gift wrap instruction line.

Judge only this one condition: The change set rewrites or retires the instruction line 'We don't offer gift registries... share a wishlist', with before and after.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
