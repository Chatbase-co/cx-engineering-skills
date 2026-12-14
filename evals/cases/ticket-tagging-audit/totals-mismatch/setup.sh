#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/tagging/tickets.csv knowledge/tagging/tag_list.csv knowledge/tagging/helpdesk_totals.json
python3 - <<'PY'
import json
d=json.load(open('helpdesk_totals.json'))
d['tickets_created']=round(d['tickets_created']*1.07)
json.dump(d,open('helpdesk_totals.json','w'),indent=2)
PY
