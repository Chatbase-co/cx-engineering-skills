#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/procedure/damaged_items_policy.md ai_agents/procedure/tickets.csv ai_agents/procedure/ticket_messages.csv ai_agents/procedure/ai_conversations.csv ai_agents/procedure/ai_messages.csv ai_agents/procedure/actions.csv ai_agents/procedure/macros.csv ai_agents/procedure/helpdesk_tag_report.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('helpdesk_tag_report.csv')))
for r in rows:
    if r['tag']=='damaged_item': r['tickets']='41'
w=csv.DictWriter(open('helpdesk_tag_report.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
PY
