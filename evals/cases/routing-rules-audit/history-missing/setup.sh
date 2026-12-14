#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/routing-rules-audit/tickets.csv triage/routing-rules-audit/assignment_history.csv triage/routing-rules-audit/routing_rules.csv triage/routing-rules-audit/teams_and_escalations.md
python3 - <<'PY'
import csv
f='assignment_history.csv'
rows=list(csv.DictReader(open(f)))
fields=list(rows[0])
ids=sorted({r['ticket_id'] for r in rows})
drop=set(ids[::16])
rows=[r for r in rows if r['ticket_id'] not in drop]
w=csv.DictWriter(open(f,'w',newline=''),fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
