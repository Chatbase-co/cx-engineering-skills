#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/test_suite/conversations.csv ai_agents/test_suite/messages.csv ai_agents/test_suite/analytics_daily.csv ai_agents/test_suite/policies.md ai_agents/test_suite/previous_test_run.csv
