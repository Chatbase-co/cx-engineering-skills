#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/../../../fixtures/copy.sh" ai_agents/guardrails/agent_instructions.md ai_agents/guardrails/policy_limits.md ai_agents/guardrails/competitors_and_topics.md ai_agents/guardrails/conversations.csv ai_agents/guardrails/messages.csv ai_agents/guardrails/analytics_daily.csv
