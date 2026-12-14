#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/taxonomy/tickets.csv knowledge/taxonomy/conversations.csv knowledge/taxonomy/messages.csv knowledge/taxonomy/platform_totals.json
