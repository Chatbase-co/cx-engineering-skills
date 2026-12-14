#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/backlog-burndown/open_tickets.csv triage/backlog-burndown/ticket_flow.csv triage/backlog-burndown/ops_notes.md triage/backlog-burndown/queue_view.json
python3 - <<'PY'
import csv
f='open_tickets.csv'
rows=list(csv.DictReader(open(f)))
fields=list(rows[0])
fields=[x for x in fields if x not in ('requester_id','requester_name')]
w=csv.DictWriter(open(f,'w',newline=''),fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
