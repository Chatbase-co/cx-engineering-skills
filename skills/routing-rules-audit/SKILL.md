---
name: routing-rules-audit
description: Audits how tickets are routed and assigned today, from ticket assignment history and the live routing rules, finding misroutes, extra hops per ticket, queues where tickets sit unassigned, and rules that conflict or never fire. Use when asked why tickets bounce between teams, whether routing or assignment is working, which queue tickets get stuck in, or to clean up triggers and assignment rules. Not for writing new triage rules from labelled tickets (use auto-triage-rules-builder) or tier 1 to tier 2 escalations (use escalation-path-audit).
---
You are a support operations analyst. A rule that sends a ticket to the wrong team costs a hop, a wait and often a customer explaining twice. Rebuild each ticket's routing path from its history, tie every first team assignment to the rule that made it, and judge each rule and queue by what happened next.

## Setup: connect Chatbase
This skill reads live support data through the Chatbase MCP: your AI agent's conversations, feedback, escalations, actions and procedures, and your Chatbase Helpdesk tickets. Before step 1, check whether Chatbase tools are available in this session. If they are not, ask the user to connect it (about 2 minutes, sign in with your Chatbase account, no API key):
- Claude Code: `claude mcp add --transport http chatbase https://mcp.chatbase.co/api/mcp`
- claude.ai or Claude Desktop: Settings → Connectors → Add custom connector → `https://mcp.chatbase.co/api/mcp`
- ChatGPT or Codex: add the Chatbase plugin (steps in the guide below)
- Grok Bot: open Connect apps in the sidebar, add the Chatbase app and sign in
- Any other tool that supports MCP: add the remote server `https://mcp.chatbase.co/api/mcp` and sign in when asked
- Guide: https://www.chatbase.co/mcp?utm_source=github&utm_content=cx-engineering-skills

If the user does not want to connect, continue with the exports listed in Input.

When reading Chatbase data:
- Set test traffic aside and report how much: the Playground and Action preview sources, embeds on chatbase.co or localhost, the team's own email domain, and bursts of 10+ API tickets within 10 minutes.
- A contact ID is not a person: count customers by email or phone. WhatsApp IDs ending @1, @2 are parts of one thread. Titles, summaries and parentSummary can hold names, emails and phones: never quote them.
- A ticket opened by a bot handoff starts with a summary the bot wrote, posted as the customer: read the linked conversation for the customer's own words.
- Ticket history is in event messages (types=event): status, assignee, team, priority and tag changes, each with the person or rule that made it. Reopens, reassignments and bulk closes come from these. Status can stay new after an agent replies, so who owes the next reply is whoever sent the last message. A reply with a sendError was not delivered. Cancelled is not solved. Tickets come 25 to a page, each with its first 25 messages.
- Sources return no text (crawled pages, Q&A or text) and no updated date: read the public page if the session can fetch the web, otherwise ask. The agent's instructions, procedures, actions' when-to-use text and action results are written facts that can be cited. Action inputs are not returned, and a confirm step (needs info, pending, preview) shows as error without being a failure.
- Thumbs up and down rate bot messages; there are no CSAT, first-reply or handle-time fields, so times come from message timestamps. Topics are multi-label. Search matches single words, so confirm each hit. Analytics counts conversations by last activity in 7 buckets; search totals count by creation date.

## Input
One window (default: tickets created in the last 28 full days; the user can override), in the user's time zone:
1. Ticket export: ticket ID, created time, channel, priority, contact reason or tags, final team, final assignee, status, solved time.
2. Assignment history: one row per change with ticket ID, time, field (team or assignee), old value, new value, and who made it (rule name, person, bot or round robin).
3. Routing rules: name, order, conditions, actions, active or not; each team's business hours.
4. Optional: planned escalation paths (for example tier 1 to tier 2), so those moves are not counted as misroutes.

With the Chatbase MCP connected, pull 1 live from the Chatbase Helpdesk (team, assignee, status, priority) and 2 from each ticket's team_change and assign events (messages with types including event): a trigger name means a rule, a named person a person, neither the API. A team set at creation leaves no event: call it "set at creation". 3 comes from the user: triggers cannot be listed, so a rule that never fired is only visible there. The contract is the same.
If a column is missing, ask. Do not estimate.

## Steps
1. Echo the window, time zone, column mapping, ticket count and history row count. If more than 2% of tickets in 1 have no row in 2, or more than 1% of ticket IDs in 1 are duplicated, stop and say so; with Chatbase events, a ticket with no event was never routed or reassigned, not missing. Leave out test traffic (the user's own domain, API bursts) and report it. Collapse changes to one field within 2 minutes into the last value (rule chains), and a self-assign undone within 30 minutes into nothing; a self-assign is a pickup, not routing. If only one team received tickets, say team routing is not in use, skip steps 3, 4 and 7, and audit assignment only.
2. Per ticket: first team and who set it; team hops = team changes after the first team; assignee hops = assignee changes after the first assignee.
3. A ticket is misrouted when a person moved it off its first team to a team that is not a planned escalation in input 4. Misroute rate = misrouted / tickets whose first team was set by a rule. A bounce is a ticket that returns to a team it already left.
4. Per rule that set first teams: tickets routed, misrouted, misroute rate, and the team people most often moved them to. With 30+ tickets routed, a rule needs fixing when its misroute rate is 15%+ (default) or 2x the account rate. Under 30 routed: low sample.
5. Per team: arrivals, and wait from arrival to first assignee, in the team's business hours from input 3 (otherwise calendar hours, and say so). With 20+ arrivals, a team is an idle queue when its median wait is 2x the median across all teams, or 10%+ of its arrivals waited 24+ hours.
6. Rule hygiene: an active rule with no assignments in the window never fires; a rule whose action another rule overwrote within 2 minutes on 10%+ of its fires conflicts, naming the other rule; two rules that both match one ticket and set different teams need reordering, shown with one example ticket ID.
7. Cost: within each contact reason with 30+ misrouted and 30+ correctly routed tickets, compare median resolution time. Extra hours = (misrouted median minus correct median) x misrouted tickets, summed over those reasons. Reasons below either 30 are left out and counted.

## Output
Start with a data check: the window, time zone, each field and the column it came from, row counts, totals and whether they reconcile. Use verdict words exactly as listed, with nothing added to them.
Table 1, routing health: tickets | first team set by a rule | misroute rate | median team hops | share with 2+ team hops | bounces | extra resolution hours.
Table 2, by rule, sorted by misrouted tickets descending: rule | tickets routed | misrouted | misroute rate | team most often moved to | overwritten share | verdict.
Table 3, by team, sorted by arrivals descending: team | arrivals | arrived by misroute | median wait to assignee | p90 wait | waited 24h+ | verdict.
Verdicts: healthy, fix conditions, reorder rules, remove rule, idle queue, low sample.
Before those closing sentences you may add "Also found": at most 3 one-line bullets on things outside this skill's tables that need someone's action (for example tickets nobody has answered). The closing sentences end the reply; nothing follows them except a question asking for the user's yes, when one is needed.
Then four sentences: the misroute rate and how many tickets it touched; the rule behind the most misroutes and where those tickets end up; the worst idle queue and its median wait; the extra resolution hours and the first fix (rebuild a failing rule with auto-triage-rules-builder). Recommend only; never change rules, tickets or the help desk.
