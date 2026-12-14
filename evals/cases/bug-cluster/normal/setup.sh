#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" tickets.csv ticket_messages.csv ai_conversations.csv ai_messages.csv release_log.csv open_issues.csv
