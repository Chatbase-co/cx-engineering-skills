#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/weekly/tickets.csv metrics/weekly/csat.csv metrics/weekly/open_tickets.csv metrics/weekly/targets.json metrics/weekly/ai_resolution_audit.md ai_conversations.csv ai_analytics_daily.csv
