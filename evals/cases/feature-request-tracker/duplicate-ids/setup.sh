#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" quality/requests
python3 - <<'PY'
import csv
p='requests/tickets.csv'
rows=list(csv.DictReader(open(p)))
rows=rows+rows[::25]
w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
