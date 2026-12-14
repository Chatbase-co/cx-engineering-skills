#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" quality/voice
python3 - <<'PY'
import json
p='voice/survey_summary.json'
d=json.load(open(p))
d['responses']=234
json.dump(d,open(p,'w'),indent=2)
PY
