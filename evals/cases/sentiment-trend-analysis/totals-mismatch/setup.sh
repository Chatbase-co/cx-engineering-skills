#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/sentiment/contacts.csv metrics/sentiment/customer_messages.csv metrics/sentiment/release_incident_log.csv metrics/sentiment/platform_weekly_totals.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('platform_weekly_totals.csv')))
for r in rows: r['contacts']=str(round(int(r['contacts'])*1.05))
w=csv.DictWriter(open('platform_weekly_totals.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
