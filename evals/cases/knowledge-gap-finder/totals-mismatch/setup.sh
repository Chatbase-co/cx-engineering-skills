#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/gap/conversations.csv knowledge/gap/messages.csv knowledge/gap/analytics_daily.csv knowledge/gap/tickets.csv knowledge/gap/knowledge_sources.csv knowledge/gap/agent_instructions.md
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('analytics_daily.csv')))
c='conversations';t=sum(int(r[c]) for r in rows);x=round(t*1.06)-t
for i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)
w=csv.DictWriter(open('analytics_daily.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
