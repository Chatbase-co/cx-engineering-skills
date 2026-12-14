#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/churn/accounts.csv metrics/churn/tickets.csv metrics/churn/ticket_messages.csv metrics/churn/conversations.csv metrics/churn/conversation_messages.csv metrics/churn/competitors.txt metrics/churn/platform_totals.json
