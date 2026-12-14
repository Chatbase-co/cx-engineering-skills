#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" quality/scorecard
python3 - <<'PY'
import json
p='scorecard/helpdesk_report.json'
d=json.load(open(p))
d['rated_tickets']=255
d['by_score']['5']+=15
json.dump(d,open(p,'w'),indent=2)
PY
