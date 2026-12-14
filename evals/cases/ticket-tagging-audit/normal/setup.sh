#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/tagging/tickets.csv knowledge/tagging/tag_list.csv knowledge/tagging/helpdesk_totals.json
