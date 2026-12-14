#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" quality/csat
python3 - <<'PY'
import csv
p='csat/csat_responses.csv'
rows=list(csv.DictReader(open(p)))
for i,r in enumerate(rows):
    if i%25==0: r['ticket_id']='9'+r['ticket_id']
w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
