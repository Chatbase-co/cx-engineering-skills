---
type: llm
weight: 0.5
focus: last_message
---

Expected: M04 'Free shipping threshold' says free over $50, changed to $75 on 2026-04-01; M10 'Design+ Room Planner help' covers a removed feature; M11, M12 and M13 are active with 0 uses; M03 'WISMO tracking info' duplicates M02 'Where is my order - tracking link'.

Judge only this one condition: M03 'WISMO tracking info' is merged into M02 'Where is my order - tracking link', with M02 as the keeper.
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
