#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/sla-breach-risk/open_tickets.csv triage/sla-breach-risk/sla_policy.md triage/sla-breach-risk/on_shift_today.csv triage/sla-breach-risk/queue_view.json
