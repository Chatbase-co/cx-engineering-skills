#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/auto-triage-rules-builder/labelled_tickets.csv triage/auto-triage-rules-builder/live_triage_rules.csv triage/auto-triage-rules-builder/helpdesk_report.json
