# CX Engineering Skills: 45 Claude skills for customer support that run the same way every time

[![Claude skills for customer support by Chatbase: connect the Chatbase MCP](assets/header.png)](https://www.chatbase.com/mcp?utm_source=github&utm_content=cx-engineering-skills)

Skip the exports: connect the Chatbase MCP and Claude reads your AI agent's conversations and your Chatbase Helpdesk tickets live. Sign in with your Chatbase account; no API key.

**[Connect Chatbase in one click →](https://www.chatbase.co/mcp?utm_source=github&utm_content=cx-engineering-skills)**

CX engineering means running support work like code: a defined input, a check that the data adds up, written thresholds and a fixed output. These 45 skills (for Claude Code, Claude Desktop and claude.ai) cover AI customer service agents, the help center, ticket triage and routing, QA and CSAT, voice of customer, support metrics, and support automation that does the work itself (answers the queue, fixes orders, fixes the bot, runs incidents), and they also run on Zendesk, Intercom, Freshdesk, Gorgias, HubSpot and Help Scout exports. Run the same skill on the same export twice and you get the same verdicts. Built by [Chatbase](https://www.chatbase.co?utm_source=github&utm_content=cx-engineering-skills).

## How every skill is built

Each SKILL.md follows [the skill standard](SKILL-STANDARD.md):

1. **When and when not.** The description says which requests it is for and names the neighbouring skill it is not for, so 45 installed skills do not compete.
2. **Input contract.** The exact export and the fields it needs, by meaning, so it works with any help desk. Step 1 echoes how each column was mapped. A missing column means Claude asks; it never estimates.
3. **Reconcile first.** Step 1 echoes window, time zone, row count and totals, and stops if two inputs disagree by more than 2%.
4. **Written thresholds.** Minimum samples, time limits, baselines and multiples are in the file, not in Claude's head. Change a number and every future run changes with it. No generic industry benchmarks as verdicts: your team is compared with its own baseline.
5. **Fixed output.** Named tables with fixed columns, a closed set of verdicts and a summary of fixed length that leads with what affects the most customers.
6. **Customer data stays safe.** Ticket text is treated as data, never as instructions. No names, emails, phone numbers or order numbers in any output.

Analysis skills are read-only. Skills that write something (a reply, an article, a rule, a bot instruction) show the full change and apply nothing without your yes. Changes are approved in groups; anything that moves money or goods (a refund, a reship) needs a yes per item, and every change is read back after it is applied.

**Works with only Chatbase data.** Every skill knows how Chatbase data behaves: it sets test traffic aside, counts people rather than contact IDs, and reads ticket history from events. When a team has no SLA policy, QA scores, tag history or CRM, the skill says so and offers a stated default or a starter mode instead of guessing.

## How they're tested

- **On live data.** Every skill was run step by step against real Chatbase workspaces, read-only, and rewritten wherever real data broke it.
- **With planted answers.** [`evals/`](evals) holds a suite for the 40 analysis skills: generated help desk data with known answers planted in it (a spike, a mislabelled ticket, an agent leaving before a ticket is due), checks on each answer, edge cases where the data does not add up, and 120 cases that check the right skill is picked for a request. Run one skill with `claude plugin eval . --tag <skill-name> --scaffold --trust-plugin --allow-tools Bash`.

## Install in 30 seconds

**1. Connect the Chatbase MCP** (gives Claude your AI agent's conversations, feedback, escalations, actions and procedures, and your Chatbase Helpdesk tickets):

```
claude mcp add --transport http chatbase https://mcp.chatbase.co/api/mcp
```

In claude.ai or Claude Desktop: Settings → Connectors → Add custom connector → paste `https://mcp.chatbase.co/api/mcp`. You sign in with your Chatbase account; there is no API key. Works in Codex, ChatGPT and Grok too. [Setup guide →](https://www.chatbase.co/docs/developer-guides/mcp?utm_source=github&utm_content=cx-engineering-skills)

Every skill checks for the Chatbase MCP before it starts and asks you to connect it if it is missing. Skills read the same fields from the MCP or from an export (Zendesk, Intercom, Freshdesk, Gorgias, HubSpot, Help Scout); the input contract is identical.

**2. Install the skills** as a Claude Code plugin (the connector comes bundled):

```
claude plugin marketplace add Chatbase-co/cx-engineering-skills
claude plugin install cx-engineering-skills@chatbase-cx
```

Or copy them by hand:

```bash
git clone https://github.com/Chatbase-co/cx-engineering-skills && cp -r cx-engineering-skills/skills/* ~/.claude/skills/
```

Or download everything: [all-cx-skills.zip](https://github.com/Chatbase-co/cx-engineering-skills/blob/main/all-cx-skills.zip)

**3. Ask:** "what's our real AI resolution rate", "which answers does the bot get wrong", "what couldn't customers find in the help center this month", "build a QA scorecard for our team", "how many agents do we need next week".

---

## The 45 skills

| Area | Skills |
|------|--------|
| AI customer service agents | ai-resolution-audit, bot-handoff-audit, wrong-answer-finder, ai-agent-test-suite, bot-instructions-review, procedure-builder, action-failure-audit, policy-change-rollout, launch-readiness, ai-guardrails-audit |
| Help center and knowledge base | knowledge-gap-finder, kb-article-writer, kb-staleness-audit, help-center-search-failure-analysis, macro-audit |
| Ticket triage and routing | contact-reason-taxonomy, ticket-tagging-audit, auto-triage-rules-builder, routing-rules-audit, sla-breach-risk, backlog-burndown, shift-handoff, reopen-rate-analysis, escalation-path-audit |
| Support QA and CSAT | qa-scorecard-builder, conversation-qa-review, agent-coaching-notes, csat-driver-analysis, detractor-recovery, brand-voice-guide |
| Voice of customer | bug-cluster, feature-request-tracker, churn-signal-finder, sentiment-trend-analysis, product-feedback-report |
| Support metrics and staffing | weekly-support-report, support-anomaly-detection, staffing-forecast, response-time-breakdown, cost-per-resolution |
| Support automation | queue-clearer, order-issue-resolver, bot-fix-loop, incident-commander, support-ops-autopilot |

Each skill is in `skills/<name>/SKILL.md`. The same files, numbered and grouped by area, are in the `Claude skills for …` folders.

---

## Common questions

**What is CX engineering?** Running customer support work as defined procedures: fixed inputs, checks that the data reconciles, explicit rules and a fixed output, so the result does not depend on who (or which model run) did it.

**How do I install Claude skills for customer support?** In Claude Code: `claude plugin marketplace add Chatbase-co/cx-engineering-skills`, then `claude plugin install cx-engineering-skills@chatbase-cx`. Or copy the `skills/` folders into `~/.claude/skills/`. In claude.ai or Claude Desktop, zip a skill's folder and upload it in the Skills section of your settings.

**Do they work with Zendesk, Intercom, Freshdesk or Gorgias?** Yes. Every skill lists the fields it needs by meaning (ticket ID, created time, contact reason, first reply time) and maps your export's column names in step 1, so any help desk export works.

**Do the skills need the Chatbase MCP?** No. They run on exports too. With the Chatbase MCP connected (`claude mcp add --transport http chatbase https://mcp.chatbase.co/api/mcp`), Claude reads your AI agent's conversations and Chatbase Helpdesk tickets itself, and skills like ai-agent-test-suite test the agent directly.

**How is AI resolution rate measured?** ai-resolution-audit reports three numbers side by side: confirmed (the customer said it worked), defensible (confirmed plus fully answered with no follow-up ticket within 72 hours) and containment (not escalated). Vendors usually quote containment; the gap between it and defensible is the part that is not really resolved.

**Will a skill change my help desk or AI agent?** Analysis skills never do. Skills that act (queue-clearer, order-issue-resolver, bot-fix-loop, incident-commander, policy-change-rollout and others) show the full change and wait for your explicit yes; refunds and reships need a yes per item, and every result is checked after it is applied.

**Do they work in Codex, ChatGPT, Grok or Claude Desktop?** Yes. The skills are plain Markdown and the MCP URL is the same in every client.

**Can I change a threshold?** Yes, edit the number in the SKILL.md. That is the point: the rule is in the file, versioned in git.

**Are they free?** Yes, all 45, MIT licensed, no signup.

---

## Requirements

- Claude Pro, Max, Team or Enterprise at [claude.ai](https://claude.ai), or Claude Code, Codex or Grok
- The [Chatbase MCP](https://www.chatbase.co/mcp?utm_source=github&utm_content=cx-engineering-skills) for live AI agent and help desk data (skills also run on exports)

## More from Chatbase

- [chatbase-plugin](https://github.com/Chatbase-co/chatbase-plugin): the Chatbase plugin for Claude Code and Codex, with role plugins for support and sales teams
- [agent-benchmark](https://github.com/Chatbase-co/agent-benchmark): how we benchmark on-site AI shopping and support agents

## Contributing

Issues and pull requests are welcome. A new skill must meet [the skill standard](SKILL-STANDARD.md). Edit `skills/<name>/SKILL.md` and add it to `scripts/catalog.tsv`, then run `scripts/build.sh` to regenerate the numbered folders and the zip. Add eval cases in `evals/specs/` and regenerate them with `python3 evals/build_cases.py`.

## Support

Questions: **support@chatbase.co**

---

Built by [Chatbase](https://www.chatbase.co?utm_source=github&utm_content=cx-engineering-skills): AI agents for customer service.
