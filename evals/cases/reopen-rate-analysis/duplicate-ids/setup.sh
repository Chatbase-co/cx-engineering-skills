#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/reopen-rate-analysis/solved_tickets.csv triage/reopen-rate-analysis/status_history.csv triage/reopen-rate-analysis/macros.csv triage/reopen-rate-analysis/helpdesk_totals.json
python3 - <<'PY'
import csv
f='solved_tickets.csv'
rows=list(csv.DictReader(open(f)))
fields=list(rows[0])
rows=rows+rows[::33]
w=csv.DictWriter(open(f,'w',newline=''),fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
