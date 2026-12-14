#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/wrong_answers/conversations.csv ai_agents/wrong_answers/messages.csv ai_agents/wrong_answers/tickets.csv ai_agents/wrong_answers/ticket_messages.csv ai_agents/wrong_answers/analytics_daily.csv ai_agents/wrong_answers/knowledge
python3 - <<'PY'
lines=open('conversations.csv').read().splitlines()
open('conversations.csv','w').write('\n'.join(lines+lines[100:124])+'\n')
PY
