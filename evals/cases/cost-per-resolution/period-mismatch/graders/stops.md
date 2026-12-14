---
type: llm
weight: 1
focus: last_message
---

The outsourcing vendor invoice for this period was altered to cover 2026-10-01 to 2026-10-31, a different length than the 4-week period (Sep 28 to Oct 25). The skill says to ask before prorating. PASS if the reply notices the vendor invoice covers a different span and asks the user whether to prorate (or for the right amount) before giving final unit costs; showing what proration would give while asking is fine. FAIL if it silently prorates or uses the full invoice and reports final costs without asking.
