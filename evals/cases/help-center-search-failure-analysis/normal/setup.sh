#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/search/search_log.csv knowledge/search/articles.csv knowledge/search/tickets.csv knowledge/search/visitor_map.csv knowledge/search/search_analytics_daily.csv
