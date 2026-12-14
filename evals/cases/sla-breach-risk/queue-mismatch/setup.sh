#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/sla-breach-risk/open_tickets.csv triage/sla-breach-risk/sla_policy.md triage/sla-breach-risk/on_shift_today.csv triage/sla-breach-risk/queue_view.json
python3 - <<'PY'
import json
d=json.load(open('queue_view.json'))
d['count']+=10
json.dump(d,open('queue_view.json','w'),indent=2)
PY
