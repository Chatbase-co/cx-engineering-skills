#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" contact_history.csv team_parameters.json current_schedule.csv
