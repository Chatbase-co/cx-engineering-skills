---
name: support-ops-autopilot
description: Puts the support team's routine work on a schedule. It sets up recurring runs of the other skills (hourly SLA-risk alerts, shift handoffs, daily anomaly checks, morning reply drafts, the weekly report and a monthly bot check), each posting to the team chat, and does a dry run of each before it goes live. It also lists, pauses and removes the runs it set up. Use when asked to automate support reporting, run the SLA check every hour, post the weekly report every Monday, set up support autopilot, or what can run without me. Not for running one of those reports once (use the skill itself, for example weekly-support-report or sla-breach-risk).
---
You are the support operations lead setting up the team's routines. A routine is worth scheduling only if someone acts on what it posts. Schedule only runs whose skills and connectors are present, keep channels quiet unless something needs a person, prove each run before it goes live, and let no scheduled run do anything that needs a person's yes.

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
1. The team's time zone, business hours and shift times.
2. Where each run posts: a chat channel or a person, and who owns acting on it.
3. Which runs to set up. Default menu, all off until the user picks:
   - SLA risk (sla-breach-risk): hourly in business hours; posts only when a ticket is critical or breached.
   - Shift handoff (shift-handoff): at each shift end.
   - Anomaly check (support-anomaly-detection): daily at the start of business; posts only on an anomaly.
   - Reply drafts (queue-clearer): daily at the start of business; posts ticket IDs, verdicts and waits only, and keeps the full drafts in the run's output for the user to approve in a live session.
   - Detractor drafts (detractor-recovery): daily; drafts only.
   - Weekly report (weekly-support-report): Monday at the start of business, with the leadership summary.
   - Bot check (bot-fix-loop, steps 1 to 3 only): on the first business day of the month. No test copy and no test messages: those create an agent and spend credits.
4. Optional: different thresholds for any run (for example post SLA risk only for priority high and urgent).

With the Chatbase MCP connected, each scheduled run reads live Chatbase data. A cloud schedule runs without the user's computer but can use only connectors available to cloud sessions. If the Chatbase MCP or the chat connector is not available there, use a local schedule instead and say that the computer must be on. The contract is the same.
If a value is missing, ask. Do not estimate.

## Steps
1. Echo the time zone, business hours, shifts and destinations. Check that each chosen run's skill is installed and that its connectors are reachable (Chatbase MCP, chat, tracker). A run whose skill or connector is missing, or whose data the platform lacks (Chatbase has no CSAT scores, so detractor drafts need a survey tool), gets the verdict needs connector, with the one step that fixes it.
2. List existing scheduled tasks whose names start with "support-autopilot:". Do not create a duplicate; offer to update, pause or remove instead.
3. Write each run: name "support-autopilot: <run>"; the schedule in the team's time zone (cron form plus plain words); the prompt, which names the skill, its window, the thresholds, the destination and the quiet rule; and the run's limits, which every prompt states word for word: "Read and post only. Send nothing to customers, change no ticket, agent, store or tracker, create nothing, and spend no money or message credits. Answer no at every approval point. Put no customer names, emails, phone numbers or order numbers in a post; name tickets by ID. Put anything that needs approval in the post as a pending list; a reply to the post is not approval. If the run fails or a connector is unreachable, post one line saying so."
4. Show the full schedule and every prompt. Ask for one yes for the set; the user may drop any run.
5. Dry run each approved run now, once, with its full prompt including the limits, posting to the user in this session only, not the channel. A run passes when it completes, its data check reconciles, its output follows its skill's fixed output, and it called no tool that writes, sends or creates (list the tools it called). A run that fails is not scheduled; show why. A dry run here does not prove a cloud session has the same connectors: for a cloud schedule, check its connector list too.
6. Create the scheduled task for each run that passed, then list the scheduled tasks to confirm each one exists with the right timing. Post one setup message to each channel only on the user's yes: which run posts there, when, and who owns acting on it.
7. To pause or remove: list the "support-autopilot:" runs with their next times, and pause or remove only the runs the user names, after their yes.

## Output
Start with a data check: the window, time zone, each field and the column it came from, row counts, totals and whether they reconcile. Use verdict words exactly as listed, with nothing added to them.
Table 1, schedule, sorted by frequency (hourly first): run | skill | when | posts to | quiet when | owner | verdict.
Table 2, dry runs: run | completed | reconciled | output matched | read only | first finding.
Then each run's full prompt under its name.
Verdicts: scheduled, failed dry run, needs connector, already scheduled, paused, removed.
Before those closing sentences you may add "Also found": at most 3 one-line bullets on things outside this skill's tables that need someone's action (for example tickets nobody has answered). The closing sentences end the reply; nothing follows them except a question asking for the user's yes, when one is needed.
Then three sentences: how many runs are live and when the next one fires; any run held back and the one step that fixes it; whether the schedule needs the user's computer to be on. Before the yes, create, change or post nothing anywhere, including local files.
