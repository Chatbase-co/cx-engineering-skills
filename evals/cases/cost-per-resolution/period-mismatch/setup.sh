#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/cost/staffing.csv metrics/cost/tools_and_vendors.csv metrics/cost/ai_agent_maintenance.md metrics/weekly/tickets.csv metrics/weekly/ai_resolution_audit.md ai_conversations.csv ai_analytics_daily.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('tools_and_vendors.csv')))
for r in rows:
    if r['cost_line'].startswith('Overflow') and r['period_start']=='2026-09-28':
        r['period_start'],r['period_end'],r['amount_usd']='2026-10-01','2026-10-31','7970'
w=csv.DictWriter(open('tools_and_vendors.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
