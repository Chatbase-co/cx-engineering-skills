#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/macro/macros.csv knowledge/macro/macro_usage.csv knowledge/macro/tickets.csv knowledge/macro/product_changes.csv knowledge/macro/ai_sources.csv
python3 - <<'PY'
import csv,random
used={r['ticket_id'] for r in csv.DictReader(open('macro_usage.csv'))}
rows=list(csv.DictReader(open('tickets.csv')))
drop=set(random.Random(7).sample(sorted(used),round(len(used)*0.06)))
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader()
w.writerows(r for r in rows if r['ticket_id'] not in drop)
PY
