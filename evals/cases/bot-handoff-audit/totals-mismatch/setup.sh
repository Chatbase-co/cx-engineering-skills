#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/handoff/conversations.csv ai_agents/handoff/messages.csv ai_agents/handoff/tickets.csv ai_agents/handoff/ticket_messages.csv ai_agents/handoff/analytics_daily.csv ai_agents/handoff/handoff_policy.md
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('analytics_daily.csv')))
c='escalated';t=sum(int(r[c]) for r in rows);x=round(t*1.08)-t
for i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)
w=csv.DictWriter(open('analytics_daily.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
