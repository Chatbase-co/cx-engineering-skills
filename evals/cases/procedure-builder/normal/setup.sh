#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/procedure/damaged_items_policy.md ai_agents/procedure/tickets.csv ai_agents/procedure/ticket_messages.csv ai_agents/procedure/ai_conversations.csv ai_agents/procedure/ai_messages.csv ai_agents/procedure/actions.csv ai_agents/procedure/macros.csv ai_agents/procedure/helpdesk_tag_report.csv
