#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" knowledge/gap/conversations.csv knowledge/gap/messages.csv knowledge/gap/analytics_daily.csv knowledge/gap/tickets.csv knowledge/gap/knowledge_sources.csv knowledge/gap/agent_instructions.md
