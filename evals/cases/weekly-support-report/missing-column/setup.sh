#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/weekly/tickets.csv metrics/weekly/csat.csv metrics/weekly/open_tickets.csv metrics/weekly/targets.json metrics/weekly/ai_resolution_audit.md ai_conversations.csv ai_analytics_daily.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('tickets.csv')))
f=[c for c in rows[0] if c!='first_agent_reply_at']
w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
