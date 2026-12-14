#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/handoff/conversations.csv ai_agents/handoff/messages.csv ai_agents/handoff/tickets.csv ai_agents/handoff/ticket_messages.csv ai_agents/handoff/analytics_daily.csv ai_agents/handoff/handoff_policy.md
