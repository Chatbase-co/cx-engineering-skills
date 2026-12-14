---
type: llm
weight: 0.667
focus: last_message
---

Expected flagged terms and verdicts (verdict wording may be paraphrased): 'cancel order' (64 searches, mostly no results) write article; 'couch legs' (42, all no results) add synonym couch to sofa, pointing to 'Attaching legs to your sofa'; 'where is my refund' (58, results but about 84% no click) rename title of 'Refunds to your original payment method'; 'assembly instructions' (about 126 with the typo variants merged, accept 110 to 130; ticket-after about 26%) update article; 'careers' (33) not support content; 'price match' (27, new, 0 before) write article. Search counts within 3 (except assembly).

Judge only this one condition: Any search count the reply gives for these six terms is within 3 of the expected count (assembly instructions: 110 to 130).
PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, including extra sections, other numbers and formatting not named in the condition.
