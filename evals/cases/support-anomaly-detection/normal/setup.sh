#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/anomaly/tickets.csv metrics/anomaly/conversations.csv metrics/anomaly/csat.csv metrics/anomaly/incident_release_log.csv
