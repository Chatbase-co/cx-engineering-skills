#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_conversations.csv ai_messages.csv ai_analytics_daily.csv tickets.csv
