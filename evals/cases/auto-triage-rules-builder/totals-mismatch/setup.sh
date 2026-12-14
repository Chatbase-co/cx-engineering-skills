#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/auto-triage-rules-builder/labelled_tickets.csv triage/auto-triage-rules-builder/live_triage_rules.csv triage/auto-triage-rules-builder/helpdesk_report.json
python3 - <<'PY'
import json
d=json.load(open('helpdesk_report.json'))
d['count']=round(d['count']*1.06)
json.dump(d,open('helpdesk_report.json','w'),indent=2)
PY
