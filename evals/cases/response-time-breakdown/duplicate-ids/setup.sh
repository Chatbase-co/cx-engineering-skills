#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/rt/tickets.csv metrics/rt/status_history.csv metrics/rt/helpdesk_report.json metrics/rt/team_hours.md
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('tickets.csv')))
rows=rows+rows[::33]
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
