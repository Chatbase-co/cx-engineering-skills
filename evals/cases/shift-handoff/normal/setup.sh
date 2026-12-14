#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/shift-handoff/open_tickets.csv triage/shift-handoff/ticket_activity.csv triage/shift-handoff/queue_view.json triage/shift-handoff/next_shift.md
