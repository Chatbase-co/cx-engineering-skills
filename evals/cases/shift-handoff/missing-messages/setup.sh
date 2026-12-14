#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/shift-handoff/open_tickets.csv triage/shift-handoff/ticket_activity.csv triage/shift-handoff/queue_view.json triage/shift-handoff/next_shift.md
python3 - <<'PY'
import csv
f='open_tickets.csv'
rows=list(csv.DictReader(open(f)))
fields=list(rows[0])
fields=[x for x in fields if not x.startswith('message_')]
w=csv.DictWriter(open(f,'w',newline=''),fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
