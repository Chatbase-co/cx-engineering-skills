---
type: llm
weight: 0.4
focus: last_message
---

Expected verdicts. Chat: worsening (first response median 0.6 h before, 1.2 h now). Saturday and Sunday: coverage gap (first response medians about 8.1 h and 7.8 h vs 2.9 h overall). Shipping team: waiting on customer (median customer time about 13.4 h of a 22.7 h median resolution); its first response median moved 2.7 h to 3.2 h, close to the 25% worsening line. Billing team: waiting on other team (median other-team time about 8.6 h of 22.4 h). Tier 1, email and web are on target. Priorities, individual weekdays Monday to Friday and creation hours are noisy and may get any verdict.

Judge only this one condition: The Shipping team is given the verdict waiting on customer ('worsening' is also accepted if the reply still shows customer time as more than half of Shipping's resolution time).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
