#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/routing-rules-audit/tickets.csv triage/routing-rules-audit/assignment_history.csv triage/routing-rules-audit/routing_rules.csv triage/routing-rules-audit/teams_and_escalations.md
