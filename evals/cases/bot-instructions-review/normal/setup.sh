#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/instructions/conversations.csv ai_agents/instructions/messages.csv ai_agents/instructions/analytics_daily.csv
