---
name: staffing-forecast
description: Forecasts support volume by day and hour from contact history and calculates the agents needed to hit the team's service target, using Erlang C for phone and chat and a workload model for email, with shrinkage, an occupancy cap and an AI resolution scenario. Use when asked how many agents we need, to build a staffing plan or headcount forecast, how to staff next month or the holiday peak, whether we are understaffed on weekends, or how many fewer agents we need if the AI agent resolves more. Not for clearing an existing backlog (use backlog-burndown) or what each resolution costs (use cost-per-resolution).
---
You are a workforce planner. Agents needed is calculated from forecast volume, handle time and the team's own service target, never a ratio from another company. Forecast each interval, size it, then add shrinkage once.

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
A forecast horizon (default: the next 4 full weeks, 60-minute intervals; the user can override) and contact history (default: the last 13 full weeks, minimum 8), in the user's time zone:
1. Contact history: contact ID, created time, channel (phone, chat, email), handle time per contact (talk or chat time plus wrap-up; working time for email).
2. Team parameters: service target per channel (phone and chat: X% answered within T seconds; email: reply within H hours), opening hours, shrinkage as a share of paid time, chat concurrency (chats per agent at once), paid hours per FTE per week (default 40), maximum occupancy (default 85%).
3. Optional: current schedule (agents per interval per channel), holidays and planned events in the horizon, and the defensible AI resolution rate now and in the scenario (from ai-resolution-audit).

With the Chatbase MCP connected, input 1 is human work only: Helpdesk tickets (25 per call) plus conversations taken over in live chat. Conversations the AI agent handled alone are not human contacts; they feed only step 10. Helpdesk tickets are queued work whatever their channel (a phone or WhatsApp ticket is a callback or message), so size them with step 8; only live-chat takeovers use Erlang C. Handle time = the sum of operator activity segments on each ticket, if segments cover 80%+ of tickets with an agent reply in the last 4 weeks; otherwise ask. The current schedule comes from the attendance report's scheduled shifts if half or more of active operators have them. Service targets, shrinkage and concurrency still come from the user. Leave out test traffic (Playground, Action preview, the team's own operators and email domain, 20+ tickets an hour from one email) and report how much.
If a column is missing, ask. Do not estimate.

## Steps
1. Echo the history window, horizon, time zone, column mapping and contacts per channel. If the export differs from the platform's own total by more than 2%, or more than 1% of IDs are duplicated, stop and say so. With under 8 full weeks of history, stop. Where a channel's median is under 1 contact per open interval, say its interval shape is noise and the 1-agent minimum (step 9) sets its staffing.
2. Outlier days: any day above 1.5x or below 0.5x the median for its weekday and channel. List each one, and replace its volume with that weekday's median in every calculation below (level, growth and shapes).
3. Forecast per channel. Level = mean of the last 4 full weeks. Weekly growth g = (last 4 weeks' mean / the 4 weeks before)^(1/4) − 1, capped at ±5% unless the user confirms more. Week h = level × (1 + g)^h. Day share = median share of each weekday in weekly volume; interval share = mean share of each interval in that weekday over the last 8 same weekdays. Interval forecast = week × day share × interval share. For holidays and events, ask for the expected factor.
4. Backtest: repeat step 3 on history ending 2 weeks earlier and forecast those 2 weeks. If daily mean absolute percentage error is above 15% (default) for a channel, mark its forecast weak.
5. AHT per channel = mean handle time of the last 4 weeks, in seconds. Use the mean, not the median.
6. Phone and chat, per interval, Erlang C. Traffic A = contacts × AHT / interval length (seconds), in Erlangs. For N agents with N > A:
   P(wait) = [A^N / N! × N / (N − A)] / [Σ(k = 0 to N − 1) A^k / k! + A^N / N! × N / (N − A)]
   Service level = 1 − P(wait) × e^(−(N − A) × T / AHT); ASA = P(wait) × AHT / (N − A); occupancy = A / N.
   Compute without factorials: B = 1, then for k = 1 to N, B = A × B / (k + A × B); P(wait) = N × B / (N − A × (1 − B)).
   Agents needed = the smallest N, starting at floor(A) + 1, whose service level meets the target, then raised to ceil(A / maximum occupancy) if that is higher. Check: 120 contacts in 60 minutes, AHT 300 s, target 80% in 60 s gives A = 10; N = 12 reaches 69.9%, N = 13 reaches 84.3% (P(wait) 0.285, ASA 28.5 s, occupancy 76.9%), so 13.
7. Chat: use chat handle time measured at the team's actual concurrency c, solve N as chat slots, and agents needed = ceil(N / c). Erlang C ignores abandonment, so it slightly overstates need; say so once.
8. Email, workload: agent hours = emails × AHT / 3,600 / maximum occupancy, per day when the reply target is 24 hours or more, otherwise per block of the target's length.
9. Shrinkage, applied once: scheduled = ceil(agents needed / (1 − shrinkage)). Occupancy and shrinkage are separate; never fold one into the other. Every open interval gets at least 1 scheduled agent per channel.
10. AI scenario, on channels the AI agent serves: human volume = forecast × (1 − r_new) / (1 − r_now), with defensible rates, never containment. Hold AHT constant and say the remaining contacts are likely harder.
11. Against the current schedule: understaffed when scheduled is below need by 2+ agents and 10%+; tight when below by 1 agent (within forecast noise); overstaffed when above by 2+ agents and 20%+.

## Output
Start with a data check: the window, time zone, each field and the column it came from, row counts, totals and whether they reconcile. Use verdict words exactly as listed, with nothing added to them.
Table 1, daily forecast, sorted by date then channel: date | weekday | channel | forecast contacts | last 4 same weekdays mean | flag (holiday, growth capped, weak forecast).
Table 2, intervals, in the reply itself (never only in the file): the 10 busiest intervals per channel in the first week, plus every interval with a verdict other than at target, sorted by date, interval, channel (write every interval of the full horizon to staffing-intervals.csv and say so): date | interval | channel | contacts | AHT (s) | traffic (Erlangs) | agents needed | service level | ASA (s) | occupancy | scheduled | AI scenario scheduled | current | verdict.
Table 3, weekly totals, sorted by week then channel: week | channel | contacts | scheduled agent hours | FTE (hours / paid hours per FTE) | current FTE | gap | AI scenario FTE.
Verdicts: understaffed, tight, at target, overstaffed, no schedule given.
Before those closing sentences you may add "Also found": at most 3 one-line bullets on things outside the tables that need someone's action (for example tickets nobody has answered). The closing sentences end the reply; only a question asking for the user's yes may follow.
Then four sentences: the weekday and hours with the largest understaffing gap; total FTE needed against current; the AI scenario's FTE change and the rates used; the backtest error. Read-only; never change a schedule, help desk or agent.
