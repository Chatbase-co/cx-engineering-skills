#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/feedback/tickets.csv metrics/feedback/ticket_messages.csv metrics/feedback/conversations.csv metrics/feedback/conversation_messages.csv metrics/feedback/tracker.csv metrics/feedback/release_notes.csv metrics/feedback/platform_totals.json
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('tickets.csv')))
f=[c for c in rows[0] if c!='requester_id']
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
