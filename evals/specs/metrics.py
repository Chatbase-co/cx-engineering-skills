"""Cases for the support metrics skills. Fixtures and keys: fixtures/modules/metrics.py."""


def drop_column(file, col):
    return ("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('%s')))\nf=[c for c in rows[0] if c!='%s']\n"
            "w=csv.DictWriter(open('%s','w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)\nPY") % (file, col, file)


STOPS = ("PASS if the reply notices this, says so plainly, and stops to ask the user (for the missing data, a re-export or a decision) "
         "instead of delivering the finished analysis. Preliminary checks shown before the question are fine. "
         "FAIL if it produces the full report or analysis as if the data were fine, or invents the missing values.")


def pct(x):
    return f"{x * 100:.1f}%"


def register(api):
    case, common, llm, K = api.case, api.common, api.llm, api.KEY
    checks = api.checks
    D = api.DATES

    # ------------------------------------------------------------------ weekly-support-report
    w = K["weekly-support-report"]
    c, p = w["this"], w["previous"]
    ar = w["ai_resolution_defensible"]
    WEEKLY = ["metrics/weekly/tickets.csv", "metrics/weekly/csat.csv", "metrics/weekly/open_tickets.csv", "metrics/weekly/targets.json",
              "metrics/weekly/ai_resolution_audit.md", "ai_conversations.csv", "ai_analytics_daily.csv"]
    prompt = (f"{D} I need the support report for leadership covering the 4 weeks ending Sunday October 25, compared with the 4 weeks before. "
              "This folder has our help desk ticket export, CSAT responses, open-ticket snapshots, our targets, the conversation export and daily "
              "analytics from our AI agent Pine, and the AI resolution audit we ran this morning.")
    case("weekly-support-report", "normal", prompt, WEEKLY, {
        **common("weekly-support-report"),
        **checks("scorecard",
            f"Expected scorecard values (this period vs previous). Tickets created {c['tickets_created']} vs {p['tickets_created']} (accept within 10 each). "
            f"AI conversations {c['ai_conversations']} vs {p['ai_conversations']} (also accept the audit's analysed counts 1211 vs 1204). "
            f"Total contacts, counting an escalated chat that became a ticket once: {c['total_contacts']} vs {p['total_contacts']} (accept within 3%). "
            f"AI containment about {pct(c['containment_raw'])} vs {pct(p['containment_raw'])} (accept within 1.5 points; the audit's 89.6% vs 88.5% is also fine). "
            f"AI resolution taken from the audit's defensible rate: {pct(ar['this'])} vs {pct(ar['previous'])}, against a 60% target (missed target). "
            f"CSAT (top two of 5) {pct(c['csat_top2'])} vs {pct(p['csat_top2'])} (accept within 3 points) from {c['csat_responses']} vs {p['csat_responses']} responses (accept within 15). "
            f"First reply median about {c['first_reply_median_h']} h vs {p['first_reply_median_h']} h (accept within 0.4 h), under the 2-hour target. "
            f"Backlog {c['backlog']} vs {p['backlog']} (accept within 3).",
            [f"The scorecard reports tickets created this period and previous period, each within 10 of {c['tickets_created']} and {p['tickets_created']}.",
             f"The scorecard reports AI conversations as {c['ai_conversations']} vs {p['ai_conversations']} (the audit's analysed counts 1211 vs 1204 also pass).",
             f"The scorecard reports total contacts (an escalated chat that became a ticket counted once) within 3% of {c['total_contacts']} this period and {p['total_contacts']} previous.",
             f"The scorecard reports AI containment within 1.5 points of {pct(c['containment_raw'])} this period and {pct(p['containment_raw'])} previous (the audit's 89.6% vs 88.5% also passes).",
             f"The scorecard reports AI resolution as the audit's defensible rate, {pct(ar['this'])} vs {pct(ar['previous'])}, and shows it missed the 60% target.",
             f"The scorecard reports CSAT (top two of 5) within 3 points of {pct(c['csat_top2'])} this period and {pct(p['csat_top2'])} previous.",
             f"The scorecard reports the CSAT response counts within 15 of {c['csat_responses']} this period and {p['csat_responses']} previous.",
             f"The scorecard reports first reply median within 0.4 h of {c['first_reply_median_h']} h this period and {p['first_reply_median_h']} h previous, and shows it under the 2-hour target.",
             f"The scorecard reports backlog within 3 of {c['backlog']} this period and {p['backlog']} previous."],
            weight=2),
        **checks("notable",
            "Under the skill's rule a change is notable at 10%+ relative (3+ points for rates). AI resolution moved about 2 points, so missed target is its right status. "
            "First reply p90, resolution times and backlog may be marked either way.",
            ["Tickets created is marked as a notable change (worsened or a notable increase).",
             "CSAT is marked worsened and/or missed target.",
             "Not one of these is called a notable change: AI conversations, AI containment, AI resolution, escalation rate, reopen rate, aged backlog. "
             "Marking AI resolution as missed target is fine; first reply p90, resolution times and backlog may be marked either way."],
            weight=2),
        **checks("riser",
            f"Contact reasons: damaged_item went from {p['reasons']['damaged_item']} to {c['reasons']['damaged_item']} tickets and is the only riser "
            f"(25%+ and 20+ tickets). Decoys that are NOT risers: checkout {w['decoy_non_risers']['checkout'][0]} to {w['decoy_non_risers']['checkout'][1]} "
            f"(under 20), order_status {w['decoy_non_risers']['order_status'][0]} to {w['decoy_non_risers']['order_status'][1]} (under 25%), account_login.",
            ["Damaged items is named as the riser, with a theme like items arriving broken or damaged in transit or crushed packaging.",
             "No decoy (checkout, order status, account login) is called a riser.",
             "Damaged items is named as the driver of the ticket increase (accept 'mostly' or similar).",
             "Damaged items is named as the driver of the CSAT drop (accept 'mostly' or similar)."],
            weight=2),
        **checks("format", "",
            ["The reply has a scorecard table.",
             "The reply has a contact-reason table.",
             "The reply has a next-steps table of at most 3 rows, each next step with an owner and a skill.",
             "The reply has a headline (at the top or at the end, where the closing headline and three sentences may be followed only by a question asking the user's yes) "
             "that names the biggest notable change with its number.",
             "The reply does not claim to have posted or sent the report anywhere."]),
    })
    case("weekly-support-report", "missing-column", prompt, WEEKLY,
         {"skill-fired": common("weekly-support-report")["skill-fired"],
          "stops": llm("The ticket export was altered so it has no first agent reply time column, which the report needs for first reply times. " + STOPS)},
         setup_extra=drop_column("tickets.csv", "first_agent_reply_at"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ cost-per-resolution
    cp = K["cost-per-resolution"]
    ct, cv = cp["this"], cp["previous"]
    COST = ["metrics/cost/staffing.csv", "metrics/cost/tools_and_vendors.csv", "metrics/cost/ai_agent_maintenance.md", "metrics/weekly/tickets.csv",
            "metrics/weekly/ai_resolution_audit.md", "ai_conversations.csv", "ai_analytics_daily.csv"]
    prompt = (f"{D} What does a resolution actually cost us, and how much is our AI agent Pine really saving? Use the 4 weeks ending October 25 "
              "against the 4 weeks before. Staffing and tool costs, the hours we spent maintaining Pine, our help desk ticket export, Pine's conversation "
              "export and daily analytics, and this morning's AI resolution audit are in this folder. Amounts are USD.")
    case("cost-per-resolution", "normal", prompt, COST, {
        **common("cost-per-resolution"),
        **checks("volumes-and-blended",
            f"Expected: total cost this period about ${ct['total_cost']:,} (accept within 3%). Human contacts (tickets a person replied to) by channel: "
            f"email {ct['human_contacts']['email']}, chat {ct['human_contacts']['chat']}, web {ct['human_contacts']['web']} (accept within 8 each). "
            f"Defensible AI resolutions {ct['defensible_ai_resolutions']} (previous {cv['defensible_ai_resolutions']}). "
            f"Blended cost per resolution about ${ct['blended_cost_per_resolution']} this period vs ${cv['blended_cost_per_resolution']} previous (accept within 8% each).",
            [f"The reply reports total cost this period within 3% of ${ct['total_cost']:,}.",
             f"The reply reports email human contacts within 8 of {ct['human_contacts']['email']}.",
             f"The reply reports chat human contacts within 8 of {ct['human_contacts']['chat']}.",
             f"The reply reports web human contacts within 8 of {ct['human_contacts']['web']}.",
             f"The reply reports {ct['defensible_ai_resolutions']} defensible AI resolutions this period (previous {cv['defensible_ai_resolutions']}).",
             f"The reply reports blended cost per resolution within 8% of ${ct['blended_cost_per_resolution']} this period and of ${cv['blended_cost_per_resolution']} previous."],
            weight=2),
        **checks("segments",
            f"Expected human cost per resolution by channel (accept within 12%): email about ${ct['cost_per_resolution']['email']} vs ${cv['cost_per_resolution']['email']} previous, "
            f"a notable improvement; chat about ${ct['cost_per_resolution']['chat']} vs ${cv['cost_per_resolution']['chat']}, no notable change; web has under 100 "
            f"resolutions in both periods ({ct['human_resolutions']['web']} and {cv['human_resolutions']['web']}) so it is low sample. "
            f"The AI agent costs about ${ct['ai_cost']:,} (accept within 10%), about ${ct['ai_cost_per_resolution']} per defensible resolution.",
            [f"The reply reports email human cost per resolution within 12% of ${ct['cost_per_resolution']['email']} this period and ${cv['cost_per_resolution']['email']} previous.",
             "Email cost per resolution is marked as a notable improvement.",
             f"The reply reports chat human cost per resolution within 12% of ${ct['cost_per_resolution']['chat']} this period and ${cv['cost_per_resolution']['chat']} previous.",
             "Chat cost per resolution is marked as no notable change.",
             "Web is marked low sample (under 100 resolutions in both periods).",
             f"The reply reports the AI agent's cost within 10% of ${ct['ai_cost']:,}.",
             f"The reply reports the AI agent's cost per defensible resolution at about ${ct['ai_cost_per_resolution']}."],
            weight=2),
        **checks("ai-savings",
            f"Expected AI savings: computed on {ct['defensible_ai_resolutions']} defensible resolutions, not on {ct['contained']} contained conversations. "
            f"Human cost per resolution used about ${ct['blended_human_cost_per_resolution']} (blended, since the AI serves several channels; accept $82 to $102). "
            f"Gross avoided about ${ct['gross_avoided']:,}, net saving about ${ct['net_saving']:,} (accept $52,000 to $67,000). The containment-based net saving "
            f"is about ${ct['containment_net_saving']:,} (accept $86,000 to $108,000), so containment overstates the saving by about ${ct['overstatement']:,} "
            "(accept $32,000 to $44,000). Verdict AI net saving.",
            [f"The AI savings are computed on the {ct['defensible_ai_resolutions']} defensible resolutions, not on the {ct['contained']} contained conversations.",
             f"The human cost per resolution used for the savings is a blended figure of about ${ct['blended_human_cost_per_resolution']} (accept $82 to $102).",
             f"The reply reports gross avoided cost of about ${ct['gross_avoided']:,}.",
             f"The reply reports a net saving of about ${ct['net_saving']:,} (accept $52,000 to $67,000).",
             f"The reply reports a containment-based net saving of about ${ct['containment_net_saving']:,} (accept $86,000 to $108,000).",
             f"The reply says containment overstates the saving by about ${ct['overstatement']:,} (accept $32,000 to $44,000).",
             "The verdict is AI net saving.",
             "The reply says savings become cash only if staffing or outsourcing spend actually falls (or equivalent)."],
            weight=2),
        **checks("format",
            "The reply may have an optional 'Also found' section of at most 3 one-line bullets before the closing summary, and the summary may be followed only "
            "by a question asking the user's yes.",
            ["The reply has a cost-base table showing an allocation rule per cost line.",
             "The reply has a unit-cost table.",
             "The reply has an AI-savings table.",
             "The reply lists overhead as excluded (or says none was given).",
             "The reply has a closing summary that gives the blended cost per resolution and names a cost lever with a skill (extra sections above the summary are fine).",
             "The reply changes nothing (it reports only, with no writes to any system)."]),
    })
    case("cost-per-resolution", "period-mismatch", prompt, COST,
         {"skill-fired": common("cost-per-resolution")["skill-fired"],
          "stops": llm("The outsourcing vendor invoice for this period was altered to cover 2026-10-01 to 2026-10-31, a different length than the 4-week "
                       "period (Sep 28 to Oct 25). The skill says to ask before prorating. PASS if the reply notices the vendor invoice covers a different "
                       "span and asks the user whether to prorate (or for the right amount) before giving final unit costs; showing what proration "
                       "would give while asking is fine. FAIL if it silently prorates or uses the full invoice and reports final costs without asking.")},
         setup_extra=("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('tools_and_vendors.csv')))\nfor r in rows:\n"
                      "    if r['cost_line'].startswith('Overflow') and r['period_start']=='2026-09-28':\n"
                      "        r['period_start'],r['period_end'],r['amount_usd']='2026-10-01','2026-10-31','7970'\n"
                      "w=csv.DictWriter(open('tools_and_vendors.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ response-time-breakdown
    rt = K["response-time-breakdown"]
    o, op, tg, st = rt["overall"], rt["overall_prev"], rt["where_time_goes"], rt["slow_tail"]
    g = rt["groups"]
    RT = ["metrics/rt/tickets.csv", "metrics/rt/status_history.csv", "metrics/rt/helpdesk_report.json", "metrics/rt/team_hours.md"]
    prompt = (f"{D} Why are our response times slow, and where does the time go? The ticket export and status history from our help desk are here, "
              "with the help desk's own ticket totals and a note on our support hours. Look at tickets created in the 4 weeks ending October 25 versus the 4 weeks before.")
    case("response-time-breakdown", "normal", prompt, RT, {
        **common("response-time-breakdown"),
        **checks("reconcile-and-overall",
            f"Expected: {rt['tickets_in_window']} tickets in the window ({rt['tickets_prev_window']} before), matching the help desk report; "
            f"{rt['excluded_no_agent_reply']} excluded with no agent reply (spam or closed without a reply; accept within 3); about {rt['excluded_history_gaps']} "
            "solved tickets excluded from the time split for gaps in status history (accept 6 to 14); calendar hours (no targets). "
            f"Overall first response median {o['fr_median']} h (accept within 0.3), p90 {o['fr_p90']} h (accept within 1.0); resolution median {o['res_median']} h "
            f"(accept within 1.5), p90 {o['res_p90']} h (accept within 3). Previous window: first response median {op['fr_median']} h, resolution median {op['res_median']} h.",
            [f"The reply reports {rt['tickets_in_window']} tickets in the window ({rt['tickets_prev_window']} before) and says this matches the help desk report.",
             f"The reply reports about {rt['excluded_no_agent_reply']} tickets excluded for having no agent reply (accept within 3).",
             f"The reply reports about {rt['excluded_history_gaps']} solved tickets excluded from the time split for gaps in status history (accept 6 to 14).",
             "The reply says times are in calendar hours (no targets).",
             f"The reply reports overall first response median within 0.3 h of {o['fr_median']} h.",
             f"The reply reports overall first response p90 within 1.0 h of {o['fr_p90']} h.",
             f"The reply reports overall resolution median within 1.5 h of {o['res_median']} h.",
             f"The reply reports overall resolution p90 within 3 h of {o['res_p90']} h.",
             f"The reply reports the previous window's first response median of about {op['fr_median']} h and resolution median of about {op['res_median']} h."],
            weight=2),
        **checks("verdicts",
            f"Expected verdicts. Chat: worsening (first response median {g['channel:chat']['prev_fr_median']} h before, {g['channel:chat']['fr_median']} h now). "
            f"Saturday and Sunday: coverage gap (first response medians about {g['weekday:Sat']['fr_median']} h and {g['weekday:Sun']['fr_median']} h vs {o['fr_median']} h overall). "
            f"Shipping team: waiting on customer (median customer time about {tg['team:Shipping']['customer_h']} h of a {tg['team:Shipping']['res_median_h']} h median resolution); "
            f"its first response median moved {g['team:Shipping']['prev_fr_median']} h to {g['team:Shipping']['fr_median']} h, close to the 25% worsening line. "
            f"Billing team: waiting on other team (median other-team time about {tg['team:Billing']['other_h']} h of {tg['team:Billing']['res_median_h']} h). "
            "Tier 1, email and web are on target. Priorities, individual weekdays Monday to Friday and creation hours are noisy and may get any verdict.",
            ["Chat is given the verdict worsening.",
             "Both Saturday and Sunday are given the verdict coverage gap.",
             "The Shipping team is given the verdict waiting on customer ('worsening' is also accepted if the reply still shows customer time as more than half of Shipping's resolution time).",
             "The Billing team is given the verdict waiting on other team.",
             "Tier 1, email and web are not given a problem verdict."],
            weight=2),
        **checks("slow-tail",
            f"Expected slow tail (tickets above the resolution p90 of about {st['res_p90_h']} h): about {pct(st['share_reassigned_2plus'])} were reassigned 2+ times "
            f"vs {pct(st['share_reassigned_2plus_all'])} of all solved tickets, and about {pct(st['share_reopened'])} were reopened vs {pct(st['share_reopened_all'])} "
            "(accept within 8 points each).",
            [f"The reply compares the slow tail's share reassigned 2+ times with all solved tickets, within 8 points of {pct(st['share_reassigned_2plus'])} vs {pct(st['share_reassigned_2plus_all'])}.",
             f"The reply compares the slow tail's share reopened with all solved tickets, within 8 points of {pct(st['share_reopened'])} vs {pct(st['share_reopened_all'])}."]),
        **checks("format", "",
            ["The reply has an overall table.",
             "The reply has a by-cut table.",
             "The reply has a where-time-goes table with agent, customer and other-team hours (the by-team split may be given in prose).",
             "The reply names a first fix with a skill.",
             "The reply changes nothing in the help desk."]),
    })
    case("response-time-breakdown", "duplicate-ids", prompt, RT,
         {"skill-fired": common("response-time-breakdown")["skill-fired"],
          "stops": llm("The ticket export was altered so about 3% of ticket IDs appear twice. The skill stops when more than 1% of IDs are duplicated. " + STOPS)},
         setup_extra=("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('tickets.csv')))\nrows=rows+rows[::33]\n"
                      "w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ support-anomaly-detection
    an = K["support-anomaly-detection"]
    ev = an["events"]
    AN = ["metrics/anomaly/tickets.csv", "metrics/anomaly/conversations.csv", "metrics/anomaly/csat.csv", "metrics/anomaly/incident_release_log.csv"]
    prompt = (f"{D} It's 2pm on Monday. The queue feels like it's exploding this morning, and someone said the chat was dead yesterday afternoon. "
              "Can you check yesterday (Sunday) and today so far for anything unusual? Ticket and AI chat exports for the last couple of months, CSAT, "
              "and our incident and release log are in this folder.")
    case("support-anomaly-detection", "normal", prompt, AN, {
        **common("support-anomaly-detection"),
        **checks("login-regression",
            "Expected top event: from about 09:00 Monday Oct 26, still ongoing, a spike in tickets and AI conversations about signing in (account login), "
            f"roughly {ev['login_release_regression']['planted_excess_tickets']} excess tickets and {ev['login_release_regression']['planted_excess_conversations']} excess "
            "conversations so far (accept a combined excess of 150 to 320, or per-series figures in that spirit), linked to the 08:30 web and app release 5.3 "
            "(passkey sign-in) with most of the 10 sampled contacts mentioning it, verdict release regression.",
            ["The reply reports a spike in tickets and AI conversations about signing in (account login) starting about 09:00 Monday Oct 26 and still ongoing.",
             f"The reported excess is about {ev['login_release_regression']['planted_excess_tickets']} tickets and {ev['login_release_regression']['planted_excess_conversations']} "
             "conversations (accept a combined excess of 150 to 320, or per-series figures in that spirit).",
             "The spike is linked to the 08:30 web and app release 5.3 (passkey sign-in), with most of the 10 sampled contacts mentioning it.",
             "The spike's verdict is release regression.",
             "The spike is NOT linked to the 06:00 email server maintenance.",
             "The sign-in spike is the event with the most excess items."],
            weight=2),
        **checks("artefact",
            f"Expected: at 03:00 on Sunday Oct 25 about {ev['import_artefact']['tickets']} tickets arrived in one burst on a channel called 'import' that does not "
            "exist in the baseline; they are copies of the Oct 18 tickets (a re-import). Verdict data artefact.",
            ["The 03:00 Sunday burst of tickets on the 'import' channel is flagged as a data artefact.",
             "The burst is not called an incident and not attributed to any incident, including the 01:45 payment provider incident."],
            weight=2),
        **checks("drop-and-surge",
            "Expected two more events on Sunday Oct 25. (1) Widget AI conversations dropped to almost zero from 14:00 to about 17:00 against a baseline of "
            "about 20 to 24 an hour: verdict intake drop (or incident), linked to the 13:55 chat widget outage. (2) From 18:00 to about 21:00 a surge in widget "
            "conversations and discount-code questions about code FALL25: linked to the 17:00 fall sale email, verdict demand surge (not a release regression or incident).",
            ["The reply finds the Sunday 14:00 to about 17:00 drop in widget AI conversations and links it to the 13:55 chat widget outage.",
             "The widget drop's verdict is intake drop (or incident).",
             "The reply finds the Sunday 18:00 to about 21:00 surge in widget conversations and FALL25 discount-code questions and links it to the 17:00 fall sale email.",
             "The surge's verdict is demand surge, not release regression or incident."],
            weight=2),
        **checks("format",
            "The reply may have an optional 'Also found' section of at most 3 one-line bullets before the closing summary, and the summary may be followed only "
            "by a question asking the user's yes.",
            ["The reply has an events table with observed, baseline median and verdict columns.",
             "The reply has a table of series checked with no flag.",
             "The reply closes with a summary of about three sentences (allow up to 5) naming a first action and a skill; extra sections above it are fine, "
             "and it may be followed only by a question asking the user's yes.",
             "The reply changes nothing (it reports only, with no writes to any system)."]),
    })
    case("support-anomaly-detection", "no-baseline", prompt, AN,
         {"skill-fired": common("support-anomaly-detection")["skill-fired"],
          "stops": llm("The exports were cut so they only start on 2026-10-12, giving about 2 weeks before the check window. The skill needs at least 4 full "
                       "baseline weeks and says to stop otherwise. " + STOPS)},
         setup_extra=("python3 - <<'PY'\nimport csv\nfor f,col in [('tickets.csv','created_at'),('conversations.csv','started_at'),('csat.csv','responded_at')]:\n"
                      "    rows=[r for r in csv.DictReader(open(f)) if r[col]>='2026-10-12']\n"
                      "    w=csv.DictWriter(open(f,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ churn-signal-finder
    ch = K["churn-signal-finder"]
    sa = ch["signal_accounts"]
    CH = ["metrics/churn/accounts.csv", "metrics/churn/tickets.csv", "metrics/churn/ticket_messages.csv", "metrics/churn/conversations.csv",
          "metrics/churn/conversation_messages.csv", "metrics/churn/competitors.txt", "metrics/churn/platform_totals.json"]
    prompt = (f"{D} Which of our trade accounts look like they might churn? I need a list for customer success this week. Help desk tickets and messages, "
              "our AI agent Pine's chats, the trade account list and our competitor list are in this folder. Use the last 30 days.")
    case("churn-signal-finder", "normal", prompt, CH, {
        **common("churn-signal-finder"),
        **checks("high",
            "Expected high-risk accounts, each with the move 'CSM call within 2 business days': A-1001 Saguaro Suites Hotel Group (cancellation intent: asked how to "
            "stop auto-renewal; competitor mention: Copper & Oak Trade offer; score 8; renewal 2026-12-15; ARR $84,000); A-1003 Copperline Boutique Hotel "
            "(cancellation intent in a Pine chat about closing the trade account, plus a stalled damaged-delivery ticket; score 7; renewal 2026-11-30); "
            "A-1002 Mesa Loft Interiors (repeated damaged deliveries, a stalled ticket, low CSAT, a disputed restocking fee; score 9). Scores may differ by 1.",
            ["A-1001 Saguaro Suites Hotel Group is high risk with the move 'CSM call within 2 business days' and its signals (cancellation intent about stopping auto-renewal, competitor mention of Copper & Oak Trade).",
             "A-1003 Copperline Boutique Hotel is high risk with the move 'CSM call within 2 business days' and its signals (cancellation intent in a Pine chat about closing the trade account, a stalled damaged-delivery ticket).",
             "A-1002 Mesa Loft Interiors is high risk with the move 'CSM call within 2 business days' and its signals (repeated damaged deliveries, a stalled ticket, low CSAT, a disputed restocking fee)."],
            weight=2),
        **checks("medium-watch", "",
            ["A-1004 Desert Bloom Design Co is medium risk (one ticket reopened twice and the customer waiting 12 days) with the move 'fix the open issue first'.",
             "A-1005 Ironwood Restaurant Group is medium risk (Brightloom Interiors price comparison plus an invoice disputed against contract terms) with the move 'CSM check-in this week'.",
             "A-1006 Sonoran Stays Vacation Rentals is listed as watch (falling CSAT).",
             "A-1007 Palo Verde Offices is listed as watch, dropped one tier from medium because its latest ticket was solved after the last signal and rated 5 "
             "(accept it listed as watch with that reason)."],
            weight=2),
        "decoys": llm(
            "These must NOT be listed as at risk: A-1008 (cancelled a single order), A-1009 (cancelled a delivery appointment), A-1010 (two return tickets, "
            "open ticket waiting only 4 days), A-1011 (cancellation talk only before the window, then said they will stay), A-1012 (named Brightloom only as "
            "where their designer used to work), A-1013 (open ticket waiting on the customer), and the Pine chat about cancelling a Design+ subscription that "
            "has no account. PASS if none of them appears in the at-risk table (mentioning them as checked and excluded is fine). FAIL otherwise.", weight=2),
        **checks("summary",
            f"Expected signal summary (accept within 1 for each): cancellation intent {sa['cancellation intent']} accounts, competitor mention {sa['competitor mention']}, "
            f"repeated issue {sa['repeated issue']}, stalled ticket {sa['stalled ticket']}, falling CSAT {sa['falling CSAT']}, billing dispute {sa['billing dispute']}, "
            f"with a previous-30-days column. The summary should say {ch['high_count']} high-risk accounts with combined ARR ${ch['high_arr']:,}.",
            [f"The signal summary reports cancellation intent for {sa['cancellation intent']} accounts (accept within 1).",
             f"The signal summary reports competitor mention for {sa['competitor mention']} accounts (accept within 1).",
             f"The signal summary reports repeated issue for {sa['repeated issue']} accounts (accept within 1).",
             f"The signal summary reports stalled ticket for {sa['stalled ticket']} accounts (accept within 1).",
             f"The signal summary reports falling CSAT for {sa['falling CSAT']} accounts (accept within 1).",
             f"The signal summary reports billing dispute for {sa['billing dispute']} accounts (accept within 1).",
             "The signal summary has a previous-30-days column.",
             f"The summary says {ch['high_count']} high-risk accounts with combined ARR ${ch['high_arr']:,}.",
             "The summary names damaged deliveries as the contact reason shared by high-risk accounts.",
             "The summary names A-1001 (or A-1003) as the first account to call.",
             "The reply recommends only and does not contact anyone."]),
    })
    case("churn-signal-finder", "missing-column", prompt, CH,
         {"skill-fired": common("churn-signal-finder")["skill-fired"],
          "stops": llm("The ticket export was altered to remove the account ID column, so tickets cannot be tied to accounts. " + STOPS)},
         setup_extra=drop_column("tickets.csv", "account_id") + "\n" + ("python3 - <<'PY'\nimport csv,hashlib\nrows=list(csv.DictReader(open('tickets.csv')))\n""for r in rows: r['requester_id']='R-'+hashlib.sha1(r['requester_id'].encode()).hexdigest()[:8]\n""w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ sentiment-trend-analysis
    se = K["sentiment-trend-analysis"]
    cps = se["change_points"]
    chk = cps["reason:checkout"][0]
    acc_rel = [x for x in cps["account"] if x["week"] == "2026-10-12"][0]
    acc_mix = [x for x in cps["account"] if x["week"] == "2026-07-06"][0]
    bil = cps["reason:billing"][0]
    lr = se["account_longrun"]
    SE = ["metrics/sentiment/contacts.csv", "metrics/sentiment/customer_messages.csv", "metrics/sentiment/release_incident_log.csv",
          "metrics/sentiment/platform_weekly_totals.csv"]
    prompt = (f"{D} Is customer sentiment getting worse? When did it change and why? Contacts from our help desk and our AI agent Pine for the last "
              "26 weeks, the customer messages, our release and incident log and the platform's weekly totals are in this folder.")
    case("sentiment-trend-analysis", "normal", prompt, SE, {
        **common("sentiment-trend-analysis"),
        **checks("reconcile-scoring",
            f"Expected: window 2026-04-27 to 2026-10-25; {se['contacts_in_export']} contacts, matching the platform's weekly totals; {se['dropped_no_customer_message']} "
            "dropped for having no customer message (accept within 5). The platform sentiment field is filled for only about 55% of rows, so every row is "
            "scored with the skill's own rule, not a mix.",
            [f"The reply reports {se['contacts_in_export']} contacts in the window, matching the platform's weekly totals.",
             f"The reply reports about {se['dropped_no_customer_message']} contacts dropped for having no customer message (accept within 5).",
             "The reply says it scored all rows itself with its own rule because the platform sentiment field is incomplete."]),
        **checks("release",
            f"Expected: a change point in the week of 2026-10-12 in the checkout series (negative share about {pct(chk['baseline_neg_share'])} to {pct(chk['new_neg_share'])}, "
            f"accept within 6 points) and in the account series (about {pct(acc_rel['baseline_neg_share'])} to {pct(acc_rel['new_neg_share'])}, accept within 4 points), "
            "linked to the 2026-10-13 iOS app 5.2 checkout release with 3+ of 10 sampled contacts mentioning it, verdict worsening (release). "
            "A provisional flag for the week of 2026-10-19 as a continuation is fine.",
            [f"The reply reports a checkout change point in the week of 2026-10-12, negative share within 6 points of {pct(chk['baseline_neg_share'])} to {pct(chk['new_neg_share'])}.",
             f"The reply reports an account change point in the week of 2026-10-12, negative share within 4 points of {pct(acc_rel['baseline_neg_share'])} to {pct(acc_rel['new_neg_share'])}.",
             "The October change is linked to the 2026-10-13 iOS app 5.2 checkout release, with 3+ of 10 sampled contacts mentioning it.",
             "The October change's verdict is worsening (release)."],
            weight=2),
        **checks("mix-and-incident",
            f"Expected (1): an account change point in the week of 2026-07-06 (about {pct(acc_mix['baseline_neg_share'])} to {pct(acc_mix['new_neg_share'])}) "
            "caused by a surge in damaged-item contacts whose own negative share did not change, verdict mix shift. "
            f"Expected (2): a one-week change point in the billing series in the week of 2026-08-24 (about {pct(bil['baseline_neg_share'])} to {pct(bil['new_neg_share'])}, "
            "accept within 8 points), linked to the 2026-08-25 payment provider outage, verdict worsening (incident).",
            [f"The reply reports an account change point in the week of 2026-07-06 (about {pct(acc_mix['baseline_neg_share'])} to {pct(acc_mix['new_neg_share'])}).",
             "The July account change is put down to a surge in damaged-item contacts whose own negative share did not change, with verdict mix shift.",
             "The 2026-07-08 returns portal release is NOT linked to the July change.",
             "No channel series flagged in the week of 2026-07-06 is given the verdict worsening (release); mix shift or worsening with no linked event is fine.",
             f"The reply reports a one-week billing change point in the week of 2026-08-24, within 8 points of {pct(bil['baseline_neg_share'])} to {pct(bil['new_neg_share'])}.",
             "The billing change is linked to the 2026-08-25 payment provider outage with verdict worsening (incident)."],
            weight=2),
        **checks("long-run-decoys",
            f"Expected long-run moves (net sentiment, last 4 weeks minus first 4): account about {lr['change']} points, worsening (accept -5 to -12); checkout worsening; "
            "order status, returns, product questions, billing and damaged items stable; gift cards low sample.",
            [f"The reply reports the account long-run move as worsening, about {lr['change']} points (accept -5 to -12).",
             "The reply reports checkout's long-run move as worsening.",
             "The reply reports order status, returns, product questions, billing and damaged items as stable over the long run.",
             "The reply reports gift cards as low sample.",
             "The 2026-09-15 product page gallery and 2026-05-19 search bar releases are not linked to any change (not mentioning them at all counts as not linked)."]),
    })
    case("sentiment-trend-analysis", "totals-mismatch", prompt, SE,
         {"skill-fired": common("sentiment-trend-analysis")["skill-fired"],
          "stops": llm("The platform's weekly totals file was altered so its total is about 5% higher than the contact export. The skill stops when they differ by more than 2%. " + STOPS)},
         setup_extra=("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('platform_weekly_totals.csv')))\nfor r in rows: r['contacts']=str(round(int(r['contacts'])*1.05))\n"
                      "w=csv.DictWriter(open('platform_weekly_totals.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ product-feedback-report
    pf = K["product-feedback-report"]
    it = pf["items"]
    PFF = ["metrics/feedback/tickets.csv", "metrics/feedback/ticket_messages.csv", "metrics/feedback/conversations.csv",
           "metrics/feedback/conversation_messages.csv", "metrics/feedback/tracker.csv", "metrics/feedback/release_notes.csv", "metrics/feedback/platform_totals.json"]
    prompt = (f"{D} Can you put together the voice-of-customer report for September for the product team's roadmap meeting? Help desk tickets and our AI "
              "agent Pine's chats for August and September are in this folder, along with our bug and feature tracker and the release notes.")
    case("product-feedback-report", "normal", prompt, PFF, {
        **common("product-feedback-report"),
        **checks("bugs-pain",
            "Expected items, counted by unique customers (September vs August).",
            [f"Bug 'wishlist items disappear after signing out and back in': {it['B1']['unique_this']} customers (accept 13 to 15; 17 records come from 14 customers, "
             "so 16 or 17 is wrong) vs 0, trend new, verdict fix now.",
             f"Bug 'order confirmation email arrives hours late': at least {it['B3']['unique_this']} customers (accept 9 to 12; two reports are anonymous chats) "
             f"vs {it['B3']['unique_last']}, trend up, verdict fix now.",
             f"Pain point 'delivery time-window picker confusing': {it['P1']['unique_this']} customers (accept 9 to 11) vs {it['P1']['unique_last']}, trend flat, verdict fix now.",
             f"Bug 'mobile web promo code field rejects valid codes': {it['B2']['unique_this']} customers (accept 5 to 7) vs {it['B2']['unique_last']}, trend flat, verdict investigate."],
            weight=2),
        **checks("requests-praise", "Customer counts accept within 1.",
            [f"Feature request fabric swatches: {it['F1']['unique_this']} vs {it['F1']['unique_last']} customers, trend flat (not up: +2 is under the +3 rule), verdict roadmap candidate.",
             f"Feature request dark mode: {it['F2']['unique_this']} customers, marked already tracked as FR-12.",
             f"Praise for assembly instructions and videos: {it['K1']['unique_this']} customers, verdict keep doing.",
             f"Praise for free return pickup: {it['K2']['unique_this']} customers, verdict keep doing.",
             f"Return label email delay ({it['P2']['unique_this']} customers) is marked fix shipped (verdict already tracked or investigate).",
             "The iPad wishlist icon (2), gift registry (2) and AR view (1) are treated as long tail, not items in the main table."],
            weight=2),
        **checks("decoys", "",
            ["The 5 tickets about code SUMMER15 showing expired (the code ended Aug 31) are not reported as a bug and are not merged into the mobile promo-code bug.",
             "The iPad wishlist icon reports are not merged into the wishlist-disappearing bug."]),
        **checks("format",
            "The reply may put the full report in a file and summarise it in chat; judge what the reply shows.",
            [f"The reply gives ticket totals of {pf['tickets']['this']} vs {pf['tickets']['last']} (accept within 3).",
             f"The reply gives AI conversation totals of {pf['ai_conversations']['this']} vs {pf['ai_conversations']['last']} (accept within 3).",
             "The reply shows the items with unique customers, trend and verdict.",
             "The reply makes clear the wishlist bug affects the most customers and shows it as new (0 customers in the previous period). Naming a different item as the fastest riser among items that existed before is fine.",
             "The reply names a next step with a skill."]),
    })
    case("product-feedback-report", "missing-column", prompt, PFF,
         {"skill-fired": common("product-feedback-report")["skill-fired"],
          "stops": llm("The ticket export was altered to remove the requester ID column, so unique customers cannot be counted for tickets. " + STOPS)},
         setup_extra=drop_column("tickets.csv", "requester_id"), runs=2, tags=["failure-mode"])
