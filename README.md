# CX Engineering Skills: 54 customer support and sales skills for Claude Code, Codex and Grok Bot

[![Support and sales skills by Chatbase: connect the Chatbase MCP](assets/header.png)](https://www.chatbase.com/mcp?utm_source=github&utm_content=cx-engineering-skills)

Connect the Chatbase MCP and your AI assistant reads your AI agent's conversations and your Chatbase Helpdesk tickets live, in Claude Code, Codex, Grok Bot or any tool that speaks MCP. Sign in with your Chatbase account; no API key.

**[Connect Chatbase in one click →](https://www.chatbase.com/mcp?utm_source=github&utm_content=cx-engineering-skills)**

These 54 skills turn that data into finished work. They audit your AI customer service agent, find gaps in the help center, triage and route tickets, score QA and CSAT, pull product feedback out of conversations and report on the team. Five of them do the work itself: they answer the queue, fix order issues, fix the bot, run incidents and schedule routine checks. Nine more turn your website agent's conversations into sales: a morning lead digest, buying signals, outside signals on each company, follow-up drafts, call prep, handoffs, objection fixes, a pipeline report and setting the agent up to sell. Each skill is a plain Markdown file with written rules, so it runs the same way every time and you can change any threshold by editing a number. They also run on Zendesk, Intercom, Freshdesk, Gorgias, HubSpot and Help Scout exports. Built by [Chatbase](https://www.chatbase.com?utm_source=github&utm_content=cx-engineering-skills).

Skills that only analyse never change anything. Skills that act (send a reply, change the bot, refund an order) show you every change first and wait for your yes.

## Get started

**1. Connect the Chatbase MCP** to the tool you use. It gives your assistant your AI agent's conversations, feedback, escalations, actions and procedures, and your Chatbase Helpdesk tickets.

| Tool | How to connect |
|------|----------------|
| Claude (claude.ai or Desktop) | Settings → Connectors → Add custom connector → paste `https://mcp.chatbase.co/api/mcp` |
| Claude Code | `claude mcp add --transport http chatbase https://mcp.chatbase.co/api/mcp` |
| ChatGPT and Codex | Add the Chatbase plugin: [steps on chatbase.com/mcp](https://www.chatbase.com/mcp?utm_source=github&utm_content=cx-engineering-skills) |
| Grok Bot | Add the Chatbase app from the Grok Bot directory: [steps on chatbase.com/mcp](https://www.chatbase.com/mcp?utm_source=github&utm_content=cx-engineering-skills) |
| Anything else that speaks MCP | Add the server `https://mcp.chatbase.co/api/mcp` |

[Full setup guide →](https://www.chatbase.com/docs/developer-guides/mcp?utm_source=github&utm_content=cx-engineering-skills)

**2. Add the skills.**

- **Claude Code:** install the plugin (the Chatbase connector comes with it):

  ```
  claude plugin marketplace add Chatbase-co/cx-engineering-skills
  claude plugin install cx-engineering-skills@chatbase-cx
  ```

- **Claude (claude.ai or Desktop):** zip a skill's folder and upload it in the Skills section of your settings.
- **ChatGPT:** zip a skill's folder, then go to Plugins → Skills → Add → Upload from your computer.
- **Codex:** copy the skill folders into `~/.agents/skills/` (or `.agents/skills/` in a repo).
- **Grok Bot:** give your Bot a skill's link and ask it to save it, for example: "Save the instructions at https://github.com/Chatbase-co/cx-engineering-skills/blob/main/skills/bug-cluster/SKILL.md as a skill called bug-cluster." Saved skills work in all your Bots, and you can publish them to your team.
- **Any other tool:** each skill is one Markdown file (`skills/<name>/SKILL.md`). Add it wherever your tool takes skills or instructions: a skills folder, a project file or the system prompt.

Get the files with `git clone https://github.com/Chatbase-co/cx-engineering-skills`, or download everything: [all-cx-skills.zip](https://github.com/Chatbase-co/cx-engineering-skills/blob/main/all-cx-skills.zip).

**3. Ask:** "morning lead digest", "which visitors showed buying intent this week", "what's our real AI resolution rate", "which answers does the bot get wrong", "what couldn't customers find in the help center this month", "build a QA scorecard for our team", "clear the queue".

---

## The 54 skills

| Area | Skills |
|------|--------|
| AI customer service agents | ai-resolution-audit, bot-handoff-audit, wrong-answer-finder, ai-agent-test-suite, bot-instructions-review, procedure-builder, action-failure-audit, policy-change-rollout, launch-readiness, ai-guardrails-audit |
| Help center and knowledge base | knowledge-gap-finder, kb-article-writer, kb-staleness-audit, help-center-search-failure-analysis, macro-audit |
| Ticket triage and routing | contact-reason-taxonomy, ticket-tagging-audit, auto-triage-rules-builder, routing-rules-audit, sla-breach-risk, backlog-burndown, shift-handoff, reopen-rate-analysis, escalation-path-audit |
| Support QA and CSAT | qa-scorecard-builder, conversation-qa-review, agent-coaching-notes, csat-driver-analysis, detractor-recovery, brand-voice-guide |
| Voice of customer | bug-cluster, feature-request-tracker, churn-signal-finder, sentiment-trend-analysis, product-feedback-report |
| Support metrics and staffing | weekly-support-report, support-anomaly-detection, staffing-forecast, response-time-breakdown, cost-per-resolution |
| Support automation | queue-clearer, order-issue-resolver, bot-fix-loop, incident-commander, support-ops-autopilot |
| Sales | lead-digest, buying-signals, outside-signals, lead-follow-up, call-prep, hot-lead-handoff, objections, pipeline-report, sales-agent-setup |

Each skill is in `skills/<name>/SKILL.md`. The same files, numbered and grouped by area, are in the `CX skills for …` folders.

---

## Common questions

**What is CX engineering?** Running customer support work as defined procedures: fixed inputs, checks that the data adds up, written rules and a fixed output, so the result does not depend on who (or which model run) did it.

**Which AI tools do they work in?** Claude Code, Codex, Grok Bot, Claude, ChatGPT and any tool that connects to MCP servers. The skills are plain Markdown and the Chatbase MCP is the same server everywhere.

**Do they work with Zendesk, Intercom, Freshdesk or Gorgias?** Yes. Every skill lists the fields it needs by meaning (ticket ID, created time, contact reason, first reply time) and maps your export's column names first, so any help desk export works.

**Do the skills need the Chatbase MCP?** No. They run on exports too. With the Chatbase MCP connected, your assistant reads your AI agent's conversations and Chatbase Helpdesk tickets itself, and skills like ai-agent-test-suite test the agent directly. When something a skill needs is missing, such as an SLA policy or QA scores, it says so and offers a stated default instead of guessing.

**How is AI resolution rate measured?** ai-resolution-audit reports three numbers side by side: confirmed (the customer said it worked), defensible (confirmed plus fully answered with no follow-up ticket within 72 hours) and containment (not escalated). Vendors usually quote containment; the gap between it and defensible is the part that is not really resolved.

**Will a skill change my help desk or AI agent?** Analysis skills never do. Skills that act (queue-clearer, order-issue-resolver, bot-fix-loop, incident-commander, policy-change-rollout and others) show the full change and wait for your explicit yes. Refunds and reships need a yes per item, and every change is checked after it is applied.

**Can I change a threshold?** Yes, edit the number in the SKILL.md. The rule is in the file, versioned in git.

**Are they free?** Yes, all 54, MIT licensed, no signup.

---

## Requirements

- An AI assistant that connects to MCP servers: Claude Code, Codex, Grok Bot, Claude or ChatGPT
- The [Chatbase MCP](https://www.chatbase.com/mcp?utm_source=github&utm_content=cx-engineering-skills) for live AI agent and help desk data (skills also run on exports)

## More from Chatbase

- [chatbase-plugin](https://github.com/Chatbase-co/chatbase-plugin): the Chatbase plugin for Claude Code and Codex, with role plugins for support and sales teams
- [agent-benchmark](https://github.com/Chatbase-co/agent-benchmark): how we benchmark on-site AI shopping and support agents

## Support

Questions: **support@chatbase.co**

---

Built by [Chatbase](https://www.chatbase.com?utm_source=github&utm_content=cx-engineering-skills): AI agents for customer service.
