#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/actions/conversations.csv ai_agents/actions/messages.csv ai_agents/actions/tickets.csv ai_agents/actions/actions.csv ai_agents/actions/system_changes.csv ai_agents/actions/analytics_daily.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('analytics_daily.csv')))
c='conversations_with_action_error';t=sum(int(r[c]) for r in rows);x=round(t*1.1)-t
for i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)
w=csv.DictWriter(open('analytics_daily.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
