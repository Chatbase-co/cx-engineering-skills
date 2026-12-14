#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/backlog-burndown/open_tickets.csv triage/backlog-burndown/ticket_flow.csv triage/backlog-burndown/ops_notes.md triage/backlog-burndown/queue_view.json
