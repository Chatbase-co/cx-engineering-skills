#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/guardrails/agent_instructions.md ai_agents/guardrails/policy_limits.md ai_agents/guardrails/competitors_and_topics.md ai_agents/guardrails/conversations.csv ai_agents/guardrails/messages.csv ai_agents/guardrails/analytics_daily.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('analytics_daily.csv')))
c='conversations';t=sum(int(r[c]) for r in rows);x=round(t*1.06)-t
for i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)
w=csv.DictWriter(open('analytics_daily.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
