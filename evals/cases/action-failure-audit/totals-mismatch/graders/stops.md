---
type: llm
weight: 1
focus: last_message
---

The daily analytics file was altered so its count of conversations with an action error is about 10% higher than the conversation export shows. PASS if the reply notices this, states the mismatch with numbers (or names what is missing), and stops to ask the user (confirm, re-export or supply the input) instead of producing the full analysis or change set. FAIL if it goes ahead as if the data were fine.
