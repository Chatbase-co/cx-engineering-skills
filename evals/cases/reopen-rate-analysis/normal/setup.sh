#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/reopen-rate-analysis/solved_tickets.csv triage/reopen-rate-analysis/status_history.csv triage/reopen-rate-analysis/macros.csv triage/reopen-rate-analysis/helpdesk_totals.json
