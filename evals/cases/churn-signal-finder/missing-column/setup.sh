#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/churn/accounts.csv metrics/churn/tickets.csv metrics/churn/ticket_messages.csv metrics/churn/conversations.csv metrics/churn/conversation_messages.csv metrics/churn/competitors.txt metrics/churn/platform_totals.json
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('tickets.csv')))
f=[c for c in rows[0] if c!='account_id']
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
python3 - <<'PY'
import csv,hashlib
rows=list(csv.DictReader(open('tickets.csv')))
for r in rows: r['requester_id']='R-'+hashlib.sha1(r['requester_id'].encode()).hexdigest()[:8]
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
