#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/macro/macros.csv knowledge/macro/macro_usage.csv knowledge/macro/tickets.csv knowledge/macro/product_changes.csv knowledge/macro/ai_sources.csv
