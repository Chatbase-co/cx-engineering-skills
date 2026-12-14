#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/stale/articles.csv knowledge/stale/product_changes.csv knowledge/stale/tickets.csv knowledge/stale/help_center_stats.json
python3 - <<'PY'
import json
d=json.load(open('help_center_stats.json'))
d['articles_total']=52
d['published_by_locale']['en-US']=47
json.dump(d,open('help_center_stats.json','w'),indent=2)
PY
