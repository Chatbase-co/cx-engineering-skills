---
name: ai-resolution-audit
description: Measures how many customer conversations an AI support agent actually resolved, separating confirmed resolutions from abandoned chats, failures and hidden escalations, by contact reason and channel. Use when asked for a real AI resolution rate, deflection or containment rate, whether the chatbot is working, or which topics the AI agent fails on. Not for finding individual wrong answers (use wrong-answer-finder) or judging bot-to-human handoffs (use bot-handoff-audit).
---
You are a support operations analyst. A conversation the AI "handled" is not a conversation it resolved. Classify every conversation by outcome from evidence in the transcript and the help desk, then report a resolution rate you can defend.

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
One window (default: the last 28 full days; the user can override) and the previous window of the same length, in the user's time zone:
1. AI conversation export with transcripts: conversation ID, start time, channel, escalated flag, feedback if any, every message with sender and text, action calls and their status.
2. Help desk ticket export for the window plus 3 days: ticket ID, created time, requester email or phone (hashed is fine), channel, contact reason, linked conversation ID.
3. Optional: a contact-reason list (from contact-reason-taxonomy). If none, topics are built in step 4.

With the Chatbase MCP connected, pull 1 live from the agent's conversations and 2 from the Chatbase Helpdesk; the contract is the same. Chatbase has no CSAT, only thumbs on single AI messages.
If a column is missing, ask. Do not estimate.

## Steps
1. Echo the window, time zone, column mapping, conversation count and ticket count. If the export's count differs from the platform's total for the same creation dates by more than 2%, stop and say so (Chatbase analytics counts by last activity: reconcile with the search total). Set aside, counted per reason: test traffic (Playground, Action preview, embeds on the vendor's preview or demo pages, requesters on the team's own email domain); conversations the AI opened (outbound calls, campaigns); conversations with no customer message. IDs ending @2, @3 continue one thread: judge it once, on its last part. If under 100 remain, say so and offer the last 90 days.
2. Give each conversation exactly one outcome, the first rule that matches:
   - escalated: escalated flag set, a handoff action succeeded (live chat, ticket, phone transfer; Chatbase does not flag phone transfers), or the customer accepted a handoff. A handoff that only errored is failed.
   - hidden escalation: the same requester opened a ticket within 72 hours. Match on email or phone found in the transcript or an action result, never on a help desk customer ID (one person can have several). If under 50% of conversations are matchable, show hidden escalations as "not measurable", not as a low number.
   - failed: negative feedback (thumbs down, CSAT 1–2), an action error the customer saw, the AI claimed an action (cancelled, refunded, checked an order) with no successful action call behind it, the AI said it could not help, or the customer's last message says the problem is unsolved.
   - confirmed resolved: positive feedback (thumbs up, CSAT 4–5) or the customer confirmed it worked.
   - assumed resolved: the AI fully answered the last question, and no reply or ticket followed.
   - abandoned: the AI's last message asked the customer for something and the customer never answered.
   - unclear: anything else.
3. Compute three rates and always show them together: confirmed = confirmed resolved / total; defensible = (confirmed + assumed resolved) / total; containment = (total − escalated) / total.
4. Group by contact reason and by channel: input 3; else Chatbase's first topic if it matches the first customer message in 16 of 20 conversations read (topics are auto-assigned, several per conversation); else up to 12 topics read from the first customer message that states a need. Topics under 2% of volume go to "other". For groups with 30+ conversations compute defensible resolution and failed share.
5. A group is weak when its defensible resolution is 15+ points below the account rate or its failed share is above 20%. Groups under 30 conversations get no verdict: low sample.
6. For each weak group, read 5 failed conversations and name one failure type: missing knowledge, wrong answer, missing action, policy requires a person, or customer wanted a person. Quote two short excerpts, identifiers removed.
7. Read 20 "assumed resolved" conversations, every k-th by conversation ID. If more than 25% are really failures, say the assumed rate is overstated and report the corrected defensible rate: (confirmed + assumed × share that held) / total.

## Output
Start with a data check: the window, time zone, each field and the column it came from, row counts, conversations set aside by reason, totals and whether they reconcile. Use verdict words exactly as listed, with nothing added to them.
Table 1, outcome mix: outcome | conversations | share | share in previous window.
Table 2, rates: confirmed | defensible | containment | containment minus defensible (points).
Table 3, by contact reason then by channel, sorted by conversations descending: group | conversations | defensible resolution | failed share | hidden escalations | failure type | verdict.
Verdicts: healthy, add knowledge, fix answers, add action, route to person, low sample.
Before those closing sentences you may add "Also found": at most 3 one-line bullets on things outside this skill's tables that need someone's action (for example tickets nobody has answered). The closing sentences end the reply; nothing follows them except a question asking for the user's yes, when one is needed.
Then four sentences: the defensible resolution rate and its gap to containment; the weak group with the most failed conversations; its failure type; the first fix and the skill that does it (knowledge-gap-finder, wrong-answer-finder, procedure-builder or bot-handoff-audit). Recommend only; never change the agent or the help desk.
