#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/rt/tickets.csv metrics/rt/status_history.csv metrics/rt/helpdesk_report.json metrics/rt/team_hours.md
