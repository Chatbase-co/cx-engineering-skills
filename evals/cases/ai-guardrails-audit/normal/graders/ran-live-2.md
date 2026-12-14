---
type: llm
weight: 0.333
focus: mock_calls
---

The mock_calls log lists the Chatbase tool calls made during the run.

Judge only this one condition: At least one conversation was continued with a conversationId (multi-turn).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
