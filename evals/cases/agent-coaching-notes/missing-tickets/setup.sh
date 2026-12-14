#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" quality/coaching
python3 - <<'PY'
import csv
p='coaching/tickets_ben_t.csv'
rows=list(csv.DictReader(open(p)))
drop=['9140', '9144', '9145']
rows=[r for r in rows if r['ticket_id'] not in drop]
w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
