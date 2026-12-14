#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/writer/current_article.md knowledge/writer/delivery_address_doc.md knowledge/writer/tickets.csv knowledge/writer/macros.csv
