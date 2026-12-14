#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$here/data/tickets.csv" ] || python3 "$here/generate.py" >/dev/null
for f in "$@"; do cp -R "$here/data/$f" .; done
