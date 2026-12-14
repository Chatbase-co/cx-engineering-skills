#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" policy tickets.csv ticket_messages.csv ai_conversations.csv ai_messages.csv
