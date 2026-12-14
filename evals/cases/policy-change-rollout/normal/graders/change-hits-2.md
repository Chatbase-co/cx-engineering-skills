---
type: llm
weight: 1.0
focus: last_message
---

These places state the old return window and must be in the change set (paraphrase is fine): instructions agent_instructions.md: 'Customers can return items within 30 days of delivery'; instructions agent_instructions.md: 'past the 30-day window, offer store credit'; instructions agent_instructions.md (WhatsApp): 'Return window: thirty days from delivery'; instructions agent_instructions.md (Greeting): 'returns (30-day window)'; procedures proc_1 Return request: 'within the last 30 days'; procedures proc_2 Exchange: 'same 30-day window as returns'; actions act_1 create_return_label: 'delivered in the last 30 days'; sources src_101: '30 days from delivery to start a return'; sources src_102: 'within one month of delivery'; sources src_106 website: 'within 4 weeks of delivery (website source: for the user to change on the site)'; macros m_12 Return window expired: 'more than 30 days since delivery'; articles a_201 Our return policy: 'within 30 days of delivery / After 30 days'.

Judge only this one condition: The changes shown give a before and an after, and the after says 45 days.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
