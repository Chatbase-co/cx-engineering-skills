#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/writer/current_article.md knowledge/writer/delivery_address_doc.md knowledge/writer/tickets.csv knowledge/writer/macros.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('tickets.csv')))
f=[c for c in rows[0] if c!='reopened']
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
