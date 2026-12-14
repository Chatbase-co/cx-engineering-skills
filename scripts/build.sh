#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

rm -rf "Claude skills for "*/ "CX skills for "*/ all-cx-skills.zip
tail -n +2 scripts/catalog.tsv | while IFS=$'\t' read -r number name area _; do
  [ -f "skills/$name/SKILL.md" ] || { echo "missing skills/$name/SKILL.md" >&2; exit 1; }
  mkdir -p "CX skills for $area"
  cp "skills/$name/SKILL.md" "CX skills for $area/$number-$name.md"
done
zip -qr all-cx-skills.zip skills
echo "built $(ls skills | wc -l | tr -d ' ') skills"
