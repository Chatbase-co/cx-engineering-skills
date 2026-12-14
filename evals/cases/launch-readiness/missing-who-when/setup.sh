#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/launch/release_notes.md ai_agents/launch/support_content ai_agents/launch/tickets.csv ai_agents/launch/ticket_messages.csv ai_agents/launch/conversations.csv ai_agents/launch/messages.csv
python3 - <<'PY'
t=open('release_notes.md').read().splitlines()
open('release_notes.md','w').write('\n'.join(l for l in t if not l.startswith(('**Launch date', '**Who gets')))+'\n')
PY
