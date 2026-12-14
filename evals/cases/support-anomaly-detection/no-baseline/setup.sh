#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/anomaly/tickets.csv metrics/anomaly/conversations.csv metrics/anomaly/csat.csv metrics/anomaly/incident_release_log.csv
python3 - <<'PY'
import csv
for f,col in [('tickets.csv','created_at'),('conversations.csv','started_at'),('csat.csv','responded_at')]:
    rows=[r for r in csv.DictReader(open(f)) if r[col]>='2026-10-12']
    w=csv.DictWriter(open(f,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
