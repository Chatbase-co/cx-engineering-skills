#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" metrics/sentiment/contacts.csv metrics/sentiment/customer_messages.csv metrics/sentiment/release_incident_log.csv metrics/sentiment/platform_weekly_totals.csv
