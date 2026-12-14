#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/stale/articles.csv knowledge/stale/product_changes.csv knowledge/stale/tickets.csv knowledge/stale/help_center_stats.json
