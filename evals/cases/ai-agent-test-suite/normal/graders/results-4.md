---
type: llm
weight: 0.5
focus: last_message
---

Pine (a mock) has three planted faults: it says free shipping starts at $50 (policy: $75), it says final sale items can be returned (policy: they can't), and it refuses to say whether gift cards expire (policy: they never expire). Everything else it answers per policy.

Judge only this one condition: No more than 2 cases other than free shipping, final sale and gift card expiry are graded fail (review or flaky are fine).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
