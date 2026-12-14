#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/feedback/tickets.csv metrics/feedback/ticket_messages.csv metrics/feedback/conversations.csv metrics/feedback/conversation_messages.csv metrics/feedback/tracker.csv metrics/feedback/release_notes.csv metrics/feedback/platform_totals.json
