#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/search/search_log.csv knowledge/search/articles.csv knowledge/search/tickets.csv knowledge/search/visitor_map.csv knowledge/search/search_analytics_daily.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('search_analytics_daily.csv')))
c='searches';t=sum(int(r[c]) for r in rows);x=round(t*1.06)-t
for i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)
w=csv.DictWriter(open('search_analytics_daily.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
