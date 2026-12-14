#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" triage/escalation-path-audit/escalated_tickets.csv triage/escalation-path-audit/ticket_messages.csv triage/escalation-path-audit/team_history.csv triage/escalation-path-audit/handover_notes.csv triage/escalation-path-audit/tier_map.md
