#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/escalation-path-audit/escalated_tickets.csv triage/escalation-path-audit/ticket_messages.csv triage/escalation-path-audit/team_history.csv triage/escalation-path-audit/handover_notes.csv triage/escalation-path-audit/tier_map.md
python3 - <<'PY'
import csv
f='escalated_tickets.csv'
rows=list(csv.DictReader(open(f)))
fields=list(rows[0])
rows=[r for i,r in enumerate(rows) if i % 17 != 5]
w=csv.DictWriter(open(f,'w',newline=''),fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
