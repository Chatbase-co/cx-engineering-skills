#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/cost/staffing.csv metrics/cost/tools_and_vendors.csv metrics/cost/ai_agent_maintenance.md metrics/weekly/tickets.csv metrics/weekly/ai_resolution_audit.md ai_conversations.csv ai_analytics_daily.csv
