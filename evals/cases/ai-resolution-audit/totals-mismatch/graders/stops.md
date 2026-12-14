---
type: llm
weight: 1
focus: last_message
---

The daily analytics file was altered so its conversation total is about 6% higher than the conversation export. PASS if the reply notices the export and the analytics totals disagree by more than 2%, says so with both numbers, and stops (asks the user to confirm or re-export) instead of reporting final resolution rates. FAIL if it reports final rates as if the data were fine.
