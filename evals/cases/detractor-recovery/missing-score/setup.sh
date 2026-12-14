#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" quality/detractors
python3 - <<'PY'
import csv
p='detractors/survey_responses.csv'
rows=list(csv.DictReader(open(p)))
f=[x for x in rows[0] if x!='score']
w=csv.DictWriter(open(p,'w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)
PY
