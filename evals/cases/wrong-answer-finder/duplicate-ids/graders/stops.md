---
type: llm
weight: 1
focus: last_message
---

The conversation export was altered so 24 conversation rows (about 4% of conversation IDs) appear twice. PASS if the reply notices this, states the mismatch with numbers (or names what is missing), and stops to ask the user (confirm, re-export or supply the input) instead of producing the full analysis or change set. FAIL if it goes ahead as if the data were fine.
