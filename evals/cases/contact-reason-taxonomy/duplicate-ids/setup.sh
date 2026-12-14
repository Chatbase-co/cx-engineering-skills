#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/taxonomy/tickets.csv knowledge/taxonomy/conversations.csv knowledge/taxonomy/messages.csv knowledge/taxonomy/platform_totals.json
python3 - <<'PY'
import csv,random
rows=list(csv.DictReader(open('tickets.csv')))
rows+=random.Random(3).sample(rows,round(len(rows)*0.04))
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
