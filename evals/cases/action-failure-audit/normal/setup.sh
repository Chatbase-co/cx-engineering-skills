#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/actions/conversations.csv ai_agents/actions/messages.csv ai_agents/actions/tickets.csv ai_agents/actions/actions.csv ai_agents/actions/system_changes.csv ai_agents/actions/analytics_daily.csv
