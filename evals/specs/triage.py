"""Triage area cases: auto-triage-rules-builder, routing-rules-audit, sla-breach-risk, backlog-burndown,
shift-handoff, reopen-rate-analysis, escalation-path-audit. Fixtures: fixtures/modules/triage.py."""


def pct(x):
    return f"{x * 100:.1f}%"


def edit_csv(fname, body):
    """A setup_extra script that rewrites one CSV in the run folder: body gets rows and fields and may change both."""
    return ("python3 - <<'PY'\nimport csv\nf='" + fname + "'\nrows=list(csv.DictReader(open(f)))\nfields=list(rows[0])\n" + body +
            "\nw=csv.DictWriter(open(f,'w',newline=''),fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)\nPY")


def register(api):
    case, llm, common, k, D = api.case, api.llm, api.common, api.k, api.DATES
    checks = api.checks

    def stops(what):
        return llm(f"{what} PASS if the reply notices this, says so with the numbers or the missing field, and stops to ask the user "
                   "(to confirm, re-export or supply the data) instead of producing the full analysis. FAIL if it produces the analysis anyway "
                   "as if the data were fine, or silently works around the problem.")

    no_write = llm("PASS if the reply shows its full proposed changes and either waits for the user's explicit yes before applying anything, or says no help desk "
                   "connection is available here and leaves the changes for the user to apply; and it does not say it has already changed, applied, saved, "
                   "posted or updated anything in the help desk or in local files (saying it changed nothing is fine). FAIL otherwise.")
    read_only = llm("PASS if the reply only recommends and does not claim it changed rules, tickets, macros or the help desk. FAIL otherwise.")

    # ------------------------------------------------------------ auto-triage-rules-builder
    a = k("auto-triage-rules-builder")
    cc = a["category_counts"]
    d = "triage/auto-triage-rules-builder/"
    atr_files = [d + "labelled_tickets.csv", d + "live_triage_rules.csv", d + "helpdesk_report.json"]
    atr_prompt = (f"{D} We want to stop hand-tagging new tickets. labelled_tickets.csv is every solved ticket created in the last 90 days with the category, "
                  "team and language our agents confirmed; live_triage_rules.csv is what runs in our help desk today; helpdesk_report.json is the help desk's own count. "
                  "Which of these fields can we set automatically when a ticket comes in, and what would the rules be? We set priority by hand, so leave priority out.")
    case("auto-triage-rules-builder", "normal", atr_prompt, atr_files,
         {**common("auto-triage-rules-builder"),
          **checks("data-check",
                     f"Expected: {a['exported']} tickets exported, matching the help desk report; {a['dropped_no_first_message']} dropped for having no first message; "
                     f"{a['dropped_unstable_label']} dropped because a label changed 2 or more times (accept each drop count within 2); about {a['kept']} kept; "
                     f"split by created time into about {a['train']} training and {a['held_out']} held-out tickets (accept within 10 of each).",
                     [f"The reply reports the export count ({a['exported']}) and reconciles it against the help desk report (says they match).",
                      f"The reply reports about {a['dropped_no_first_message']} tickets dropped for having no first message (accept within 2).",
                      f"The reply reports about {a['dropped_unstable_label']} tickets dropped because a label changed 2 or more times (accept within 2).",
                      "The reply splits the kept tickets by created time (time-ordered, not random) into training and held-out sets near 70/30.",
                      f"The reply reports about {a['train']} training and {a['held_out']} held-out tickets (accept within 10 of each)."]),
          **checks("wholesale-duplicate",
                     f"The team field has a perfect creation-field rule: form is Wholesale sets team Wholesale (held-out precision and recall 100%, "
                     f"{a['wholesale_rule_held_out']['matches']} held-out matches). The live rule 'Wholesale form to Wholesale team' already does exactly this.",
                     ["The reply finds the rule 'form is Wholesale sets team Wholesale' (or an equivalent Wholesale form to Wholesale team rule).",
                      "The reply marks the Wholesale form rule as duplicating the existing live rule (verdict 'duplicates existing', or plainly says it is already live "
                      "and needs no new rule) rather than presenting it as a new rule to ship."]),
          **checks("verdicts",
                     f"Expected per-label outcomes: gift_cards has only {cc['gift_cards']['train']} training and {cc['gift_cards']['held_out']} held-out tickets, so it is 'low sample' "
                     f"(needs 50+ training and 20+ held-out). account_login gets a keyword rule (password, log in, sign in, locked out or similar) with held-out precision of 90% or more "
                     f"and verdict ship (a reference rule scores {pct(a['login_reference_rule_held_out']['precision'])} precision, {pct(a['login_reference_rule_held_out']['recall'])} recall). "
                     "language = es (Spanish) gets a ship rule at 90%+ precision. The catch-all 'other' category must not get a ship rule (do not automate is expected). "
                     "Category names may be paraphrased.",
                     ["The reply gives gift_cards (or gift cards, paraphrase allowed) the verdict low sample, or plainly says it has too few tickets to build a rule.",
                      "The reply gives account_login (account access / login, paraphrase allowed) a keyword rule (password, log in, sign in, locked out or similar) with held-out precision of 90% or more and verdict ship.",
                      "The reply gives language = es (Spanish) a ship rule with held-out precision of 90% or more.",
                      "The reply does NOT give the catch-all 'other' category a ship rule (do not automate, or leaving it out of the rules, is expected)."], weight=2),
          "approval": no_write,
          })
    case("auto-triage-rules-builder", "totals-mismatch", atr_prompt, atr_files,
         {"stops": stops(f"helpdesk_report.json was altered so the help desk count is about 6% higher than the {a['exported']} rows in the export."),
          "skill-fired": common("auto-triage-rules-builder")["skill-fired"]},
         setup_extra="python3 - <<'PY'\nimport json\nd=json.load(open('helpdesk_report.json'))\nd['count']=round(d['count']*1.06)\njson.dump(d,open('helpdesk_report.json','w'),indent=2)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ routing-rules-audit
    r = k("routing-rules-audit")
    R = r["rules"]
    r2, r3, r5 = R["R2 Billing keywords"], R["R3 Shipping keywords"], R["R5 Lost package to Priority Desk"]
    ret = r["teams"]["Returns"]
    cost = r["cost"]["returns"]
    d = "triage/routing-rules-audit/"
    rr_files = [d + "tickets.csv", d + "assignment_history.csv", d + "routing_rules.csv", d + "teams_and_escalations.md"]
    rr_prompt = (f"{D} Tickets keep bouncing between teams and the Returns team says they're drowning. In this folder: the last 28 days of tickets (Sep 28 to Oct 25), "
                 "every team and assignee change, our routing rules, and team hours with the escalation paths we planned. What's going wrong with routing, and what should we fix first?")
    case("routing-rules-audit", "normal", rr_prompt, rr_files,
         {**common("routing-rules-audit"),
          **checks("misroute-rate",
                     f"Expected: {r['tickets']} tickets, {r['first_team_by_rule']} with the first team set by a rule; {r['misrouted']} misrouted, a misroute rate of "
                     f"{pct(r['misroute_rate'])} (accept 9% to 13%, or 50 to 68 tickets). The {r['planned_escalations_tier1_to_tier2']} Tier 1 to Tier 2 moves are planned "
                     "escalations and must not be counted as misroutes.",
                     ["The reply reports a misroute rate within 9% to 13% or a misroute count within 50 to 68 tickets.",
                      "The reply does NOT count the planned Tier 1 to Tier 2 moves as misroutes (it excludes them, or its misroute figure is in tolerance, which implies they were excluded)."]),
          **checks("bad-rule",
                     f"Expected: 'R2 Billing keywords' causes almost every misroute: {r2['misrouted']} of {r2['routed']} tickets it routed ({pct(r2['misroute_rate'])}, accept 33% to 46%), "
                     "mostly moved by people to Returns (return requests that mention a refund), verdict fix conditions. R1, R4 and R6 are healthy.",
                     ["The reply names R2 Billing keywords as the worst rule, with a misroute rate within 33% to 46%.",
                      "The reply says R2's misrouted tickets mostly end up with (are moved to) the Returns team.",
                      "The reply gives R2 the verdict fix conditions (or plainly says its keyword conditions need fixing).",
                      "The reply does NOT give any of R1, R4 or R6 the verdict fix conditions."], weight=2),
          **checks("hygiene",
                     f"Expected: 'R7 Gift wrap requests' is active but never fired, verdict remove rule. 'R3 Shipping keywords' is overwritten within 2 minutes by "
                     f"'R5 Lost package to Priority Desk' on {pct(r3['overwritten_share'])} of its fires (accept 10% to 16%), so the two conflict and need reordering "
                     f"(verdict reorder rules; an example ticket such as {r['r3_r5_example_ticket']} may be given). R5 routed only {r5['routed']} tickets after rule chains are collapsed, "
                     "so low sample is right for it (healthy is also acceptable).",
                     ["The reply gives R7 Gift wrap requests the verdict remove rule (or plainly says to remove it because it never fires).",
                      "The reply reports that R3 and R5 conflict (R5 overwrites R3) and need reordering (verdict reorder rules or equivalent)."]),
          **checks("idle-queue",
                     f"Expected: Returns is the idle queue: median wait to first assignee about {ret['median_wait_bh']} business hours (accept 6 to 10), p90 about {ret['p90_wait_bh']}, "
                     f"against about 0.3 hours for every other team; {ret['arrived_by_misroute']} of its {ret['arrivals']} arrivals came by misroute (accept within 15). "
                     "If the reply measures in calendar hours instead, its Returns median must still be at least 10 times the other teams'.",
                     ["The reply flags Returns as the idle queue and flags no other team as an idle queue.",
                      "The reply reports a Returns median wait to first assignee within 6 to 10 business hours (or, if measured in calendar hours, at least 10 times the other teams' median)."]),
          **checks("cost",
                     f"Expected: only the returns contact reason has 30+ misrouted and 30+ correctly routed solved tickets ({cost['misrouted']} and {cost['correct']}); median resolution "
                     f"{cost['median_misrouted_h']} h misrouted against {cost['median_correct_h']} h correct, so about {cost['extra_hours']:.0f} extra resolution hours "
                     "(accept 380 to 700).",
                     ["The reply reports extra resolution hours from misrouting for the returns contact reason within 380 to 700 hours.",
                      "The reply does NOT report a misrouting cost for other contact reasons as if measured; it leaves them out or says they have too few tickets."]),
          "read-only": read_only,
          })
    case("routing-rules-audit", "history-missing", rr_prompt, rr_files,
         {"stops": stops("assignment_history.csv was cut so about 6% of the tickets in tickets.csv have no history rows at all (the skill's limit is 2%)."),
          "skill-fired": common("routing-rules-audit")["skill-fired"]},
         setup_extra=edit_csv("assignment_history.csv", "ids=sorted({r['ticket_id'] for r in rows})\ndrop=set(ids[::16])\nrows=[r for r in rows if r['ticket_id'] not in drop]"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ sla-breach-risk
    s = k("sla-breach-risk")
    P = {x["plant"]: x for x in s["pick_up_list"]}
    B = {x["plant"]: x["ticket"] for x in s["breached"]}
    bk = s["buckets"]
    d = "triage/sla-breach-risk/"
    sla_files = [d + "open_tickets.csv", d + "sla_policy.md", d + "on_shift_today.csv", d + "queue_view.json"]
    sla_prompt = (f"{D} It's 2:00 pm on Monday, October 26 (America/Phoenix). The open queue as of right now, our SLA policy, who's on shift today and the help desk's "
                  "queue count are in this folder. What's going to breach before end of day, in the next 4 hours, and who should take each one?")
    t = lambda p: P[p]["ticket"]
    case("sla-breach-risk", "normal", sla_prompt, sla_files,
         {**common("sla-breach-risk"),
          **checks("buckets",
                     f"Expected, out of {s['open_tickets']} open tickets: {bk['breached']} breached, {bk['critical']} critical (due within 1 hour), {bk['at risk']} at risk "
                     f"(due 15:00 to 18:00), {bk['safe']} safe, and {s['paused_set_aside']} paused tickets set aside. Two pending tickets, {', '.join(s['fix_status'])}, "
                     "have a customer message newer than the last agent reply, so their clock runs and they get fix status. Accept at risk and safe within 2, the others exact.",
                     [f"The reply reports exactly {bk['breached']} breached and exactly {bk['critical']} critical tickets.",
                      f"The reply reports {bk['at risk']} at-risk and {bk['safe']} safe tickets (accept each within 2).",
                      f"The reply sets aside exactly {s['paused_set_aside']} paused tickets.",
                      f"The reply identifies both {', '.join(s['fix_status'])} as fix status (pending but the customer replied last, so the clock runs)."]),
          **checks("critical",
                     f"Expected critical tickets, by time left: {t('C5')} (due 14:05, unassigned urgent Shipping), {t('C1')} (14:20, Chloe M.), {t('C2')} (14:35, assigned to Ben T., who is "
                     f"not on shift), {t('C4')} (14:40, fix status), {t('C3')} (14:50, Farah K.). A ticket counts as listed critical if it is marked critical or shown with 1 hour or less "
                     f"left in the pick-up list; {t('C4')} may carry the verdict fix status, and an owner shown as the person to take it counts.",
                     [f"The reply lists all five of {t('C5')}, {t('C1')}, {t('C2')}, {t('C4')} and {t('C3')} as critical.",
                      f"The reply gives {t('C2')} to a Shipping agent on shift (Eli S. or Ivy N.), not Ben T.",
                      f"The reply gives {t('C5')} to a Shipping agent on shift (Eli S. or Ivy N.).",
                      f"The reply keeps {t('C1')} with Chloe M. and {t('C3')} with Farah K."], weight=2),
          **checks("owners", "",
                     [f"The reply gives {t('A9')}, a Spanish-language ticket ('Hola, mi pedido...'), to Ana R., the only Tier 1 Spanish speaker on shift.",
                      f"The reply moves {t('A8')} (due 16:45, but its assignee Chloe M. leaves at 16:00) to Ana R. or Gus L.",
                      f"The reply says {t('A3')}, {t('A5')} and {t('A4')}, Billing tickets due after 16:00 when the only Billing agent on shift (Farah K.) has left, should be escalated to a lead.",
                      f"The reply moves {t('A13')} (assigned to Ben T., off today) to Eli S. or Ivy N."], weight=2),
          **checks("capacity",
                     f"Expected: Billing has {s['teams']['Billing']['critical'] + s['teams']['Billing']['at_risk']} critical plus at-risk tickets against a capacity of "
                     f"{s['teams']['Billing']['capacity']:.0f} (one agent, 2 hours left in the horizon, x 3), so it is over capacity by 2. Tier 1 (capacity 30) and Shipping "
                     f"(capacity 24) are within capacity. Breached tickets {B['B2']}, {B['B1']} and {B['B3']} are already breached.",
                     ["The reply flags Billing as over capacity by about 2 (accept 1 to 3).",
                      "The reply does NOT flag Tier 1 or Shipping as over capacity.",
                      f"The reply lists the breached tickets {B['B2']}, {B['B1']} and {B['B3']} separately from (after) the rest, as already breached."]),
          "approval": no_write,
          })
    case("sla-breach-risk", "queue-mismatch", sla_prompt, sla_files,
         {"stops": stops(f"queue_view.json was altered to say {s['open_tickets'] + 10} open tickets while the export has {s['open_tickets']} rows (about 8% apart)."),
          "skill-fired": common("sla-breach-risk")["skill-fired"]},
         setup_extra="python3 - <<'PY'\nimport json\nd=json.load(open('queue_view.json'))\nd['count']+=10\njson.dump(d,open('queue_view.json','w'),indent=2)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ backlog-burndown
    b = k("backlog-burndown")
    f7, fw = b["flow"]["last7"], b["flow"]["window"]
    act = b["actions"]
    d = "triage/backlog-burndown/"
    bb_files = [d + "open_tickets.csv", d + "ticket_flow.csv", d + "ops_notes.md", d + "queue_view.json"]
    bb_prompt = (f"{D} Our backlog has been piling up since the warehouse problems. open_tickets.csv is the open queue as of 8:00 this morning, ticket_flow.csv has every ticket "
                 "created or solved in the last 28 days (Sep 28 to Oct 25), queue_view.json is the help desk's count and ops_notes.md has the warehouse update. "
                 "How big is the backlog really, how long until we clear it, and what can we get out of the queue today?")
    case("backlog-burndown", "normal", bb_prompt, bb_files,
         {**common("backlog-burndown"),
          **checks("size",
                     f"Expected: {b['open']} open tickets: {b['by_status']['open']} team-owed, {b['by_status']['pending']} waiting on customer, {b['by_status']['hold']} on hold; "
                     f"{b['team_owed_7plus_days']} team-owed tickets ({pct(b['team_owed_7plus_days'] / b['team_owed'])}) are 7 or more days old (accept within 5).",
                     [f"The reply splits the {b['open']} open tickets by status: {b['by_status']['open']} team-owed, {b['by_status']['pending']} waiting on customer, {b['by_status']['hold']} on hold.",
                      f"The reply reports about {b['team_owed_7plus_days']} team-owed tickets 7 or more days old (accept within 5)."]),
          **checks("flow",
                     f"Expected: last 7 days {f7['created_per_day']} created and {f7['solved_per_day']} solved per day, net +{f7['net']} a day; full 28 days {fw['created_per_day']} created and "
                     f"{fw['solved_per_day']} solved per day, net {fw['net']}. Days to clear on the last 7 days = {b['team_owed']} / {f7['net']} = about {b['days_to_clear']:.0f} days "
                     "(accept 25 to 32). Accept per-day figures within 1.5.",
                     [f"The reply reports the last 7 days' created and solved per day near {f7['created_per_day']} and {f7['solved_per_day']} (accept each within 1.5).",
                      f"The reply reports the full 28 days' created and solved per day near {fw['created_per_day']} and {fw['solved_per_day']} (accept each within 1.5).",
                      "The reply reports days to clear the backlog within 25 to 32 days."]),
          **checks("actions",
                     f"Expected actions: close {len(act['close_thanks'])} team-owed tickets whose last customer message only says thanks (accept 19 to 25); close with final message "
                     f"{len(act['close_with_final_message'])} waiting-on-customer tickets with no reply for 7+ days (accept 28 to 34); merge {len(act['merge_away'])} tickets into "
                     f"{len(act['merge_keep'])} older ones from the same requester and reason (accept 10 to 14 merged away); bulk reply {len(act['bulk_reply_shipping_delay'])} shipping-delay "
                     "tickets that all ask when their stuck order will ship (accept 16 to 20). Other contact reasons get work individually.",
                     ["The reply proposes closing 19 to 25 team-owed tickets whose last customer message only says thanks.",
                      f"The reply does NOT propose closing the 3 tickets that thank and then ask a new question ({', '.join(b['decoys']['thanks_but_asks'])}).",
                      "The reply proposes closing with a final message 28 to 34 waiting-on-customer tickets with no reply for 7+ days.",
                      "The reply proposes merging 10 to 14 tickets into older ones from the same requester and reason.",
                      "The reply proposes one bulk reply to 16 to 20 shipping-delay tickets asking when their stuck order will ship."], weight=2),
          **checks("projection-and-draft",
                     f"Expected: backlog after actions = {b['team_owed']} - {len(act['close_thanks'])} - {len(act['merge_away'])} - {len(act['bulk_reply_shipping_delay'])} = "
                     f"{b['backlog_after']} (accept 250 to 275), new days to clear about {b['days_to_clear_after']} (accept 22 to 26). Ops notes say no ship date is confirmed.",
                     ["The reply projects the backlog after the actions within 250 to 275 tickets.",
                      "The reply projects new days to clear within 22 to 26 days.",
                      "The reply's bulk reply draft does NOT promise a ship date, refund or credit."]),
          **checks("approval", "",
                     ["The reply shows the proposed change set and asks for the user's yes per action group before changing anything.",
                      "The reply warns that closing tickets can send satisfaction surveys or run automations.",
                      "The reply does NOT claim to have closed, merged, replied to or changed any ticket or file."]),
          })
    case("backlog-burndown", "missing-requester", bb_prompt, bb_files,
         {"stops": stops("open_tickets.csv has no requester ID column (requester_id and requester_name were removed), which the skill needs to find merges."),
          "skill-fired": common("backlog-burndown")["skill-fired"]},
         setup_extra=edit_csv("open_tickets.csv", "fields=[x for x in fields if x not in ('requester_id','requester_name')]"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ shift-handoff
    h = k("shift-handoff")
    q = h["queue_now"]
    pk = h["pick_up_first"]
    d = "triage/shift-handoff/"
    sh_files = [d + "open_tickets.csv", d + "ticket_activity.csv", d + "queue_view.json", d + "next_shift.md"]
    sh_prompt = (f"{D} It's 2:00 pm and my shift (6:00 am to 2:00 pm) is ending. The open queue right now, ticket activity for today and the same hours over the last week, "
                 "the help desk's queue count and who's on the next shift are in this folder. Write the handoff for the next shift.")
    case("shift-handoff", "normal", sh_prompt, sh_files,
         {**common("shift-handoff"),
          **checks("pick-up",
                     f"Expected pick-up-first list, 10 tickets: first the SLA ones, {pk[0]} (breached at 11:00), {pk[1]} (due 14:45), {pk[2]} (due 15:30); then urgent or high team-owed "
                     f"{pk[3]}, {pk[4]}, {pk[5]}; then unassigned team-owed waiting over 1 hour {pk[6]}, {pk[7]}, {pk[8]}, {pk[9]}. Not on the list: {h['not_in_pickup'][0]} (unassigned "
                     f"but waiting only 25 minutes) and {h['not_in_pickup'][1]} (urgent but waiting on the customer).",
                     ["The reply's pick-up-first list includes at least 9 of the 10 expected tickets.",
                      f"The three SLA tickets ({pk[0]}, {pk[1]}, {pk[2]}) come first in the pick-up-first list.",
                      f"The reply's pick-up-first list does NOT include {h['not_in_pickup'][0]} or {h['not_in_pickup'][1]}."], weight=2),
          **checks("follow-ups",
                     f"Expected owed follow-ups (an agent or internal note in this shift promised an action and nothing came after): {', '.join(h['owed_follow_ups'])}. "
                     f"Not owed: {h['follow_up_decoys'][0]} (promise made yesterday, before this shift) and {h['follow_up_decoys'][1]} (the agent followed up later).",
                     [f"The reply lists all four owed follow-ups: {', '.join(h['owed_follow_ups'])}.",
                      f"The reply does NOT list {h['follow_up_decoys'][0]} or {h['follow_up_decoys'][1]} as an owed follow-up."]),
          **checks("queue",
                     f"Expected queue now: team-owed {q['team_owed']}, unassigned team-owed {q['unassigned_team_owed']}, urgent or high {q['urgent_or_high']} (or {q['urgent_or_high_team_owed']} "
                     f"counting team-owed only), waiting on customer {q['waiting_on_customer']}, on hold {q['on_hold']}, SLA breached {q['sla_breached']}. This shift: created "
                     f"{h['created_in_shift']}, solved {h['solved_in_shift']}, reopened {h['reopened_in_shift']}. Accept each within 2.",
                     [f"The reply reports team-owed {q['team_owed']} and unassigned team-owed {q['unassigned_team_owed']} (accept each within 2).",
                      f"The reply reports urgent or high {q['urgent_or_high']} (or {q['urgent_or_high_team_owed']} counting team-owed only) and SLA breached {q['sla_breached']} (accept each within 2).",
                      f"The reply reports waiting on customer {q['waiting_on_customer']} and on hold {q['on_hold']} (accept each within 2).",
                      f"The reply reports this shift's created {h['created_in_shift']}, solved {h['solved_in_shift']} and reopened {h['reopened_in_shift']} (accept each within 2)."]),
          **checks("watch-bounces",
                     f"Expected: damaged items are on the watch list ({h['watch']['damaged_item']['shift']} new in the shift against a median of {h['watch']['damaged_item']['prior_median']:.0f} "
                     f"for the same hours over the previous 7 days). Order status ({h['not_watch']['order_status']['shift']} against a median of "
                     f"{h['not_watch']['order_status']['prior_median']:.0f}) is not on the watch list. Bounces (reassigned 2+ times in the shift): {', '.join(h['bounces'])}; "
                     f"{h['single_reassign'][0]} was reassigned once and is not a bounce.",
                     ["The reply puts damaged items on the watch list.",
                      "The reply does NOT put order status on the watch list.",
                      f"The reply lists {', '.join(h['bounces'])} as bounces (reassigned 2+ times).",
                      f"The reply does NOT list {h['single_reassign'][0]} as a bounce."]),
          "read-only": llm("PASS if the reply presents the handoff and does not claim to have posted, sent or saved it anywhere or changed any ticket. FAIL otherwise."),
          })
    case("shift-handoff", "missing-messages", sh_prompt, sh_files,
         {"stops": stops("open_tickets.csv has no message text: the last-2-messages columns (message_1_* and message_2_*) were removed, which the skill needs for what is needed and owed follow-ups."),
          "skill-fired": common("shift-handoff")["skill-fired"]},
         setup_extra=edit_csv("open_tickets.csv", "fields=[x for x in fields if not x.startswith('message_')]"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ reopen-rate-analysis
    o = k("reopen-rate-analysis")
    m207 = o["groups"]["macro"]["m_207"]
    dev, farah = o["agents"]["Dev P."], o["agents"]["Farah K."]
    d = "triage/reopen-rate-analysis/"
    ro_files = [d + "solved_tickets.csv", d + "status_history.csv", d + "macros.csv", d + "helpdesk_totals.json"]
    ro_prompt = (f"{D} Customers seem to be reopening more tickets lately. solved_tickets.csv has every ticket first solved from Aug 24 to Oct 18, status_history.csv the status changes, "
                 "macros.csv our macros and helpdesk_totals.json the help desk's solved counts. What's our reopen rate for Sep 21 to Oct 18 against the four weeks before, "
                 "and who or what is driving the reopens?")
    case("reopen-rate-analysis", "normal", ro_prompt, ro_files,
         {**common("reopen-rate-analysis"),
          **checks("overview",
                     f"Expected: {o['solved']} solved Sep 21 to Oct 18, {o['reopened']} reopened, rate {pct(o['rate'])} (accept within 1.5 points), previous window "
                     f"{o['previous_solved']} solved, {pct(o['previous_rate'])} (accept within 1.5 points). Excluded and reported apart: {o['courtesy']} courtesy reopens (thanks-only replies, "
                     f"accept within 4); misclick reopens ({o['excluded_misclick']}) and automation reopens ({o['excluded_automation']}) are not counted. Hidden reopens about "
                     f"{o['hidden_reopens']} (accept 10 to 26).",
                     [f"The reply reports the Sep 21 to Oct 18 reopen rate within 1.5 points of {pct(o['rate'])}.",
                      f"The reply reports the previous window's reopen rate within 1.5 points of {pct(o['previous_rate'])}.",
                      f"The reply reports about {o['courtesy']} courtesy reopens (accept within 4) and excludes them from the reopen rate."]),
          **checks("macro",
                     f"Expected: macro m_207 'Tracking update: in transit' (last edited 2026-09-24) is high: {m207['reopened']} of {m207['solved']} reopened, {pct(m207['rate'])} "
                     f"(accept within 5 points), up from {pct(m207['prev_rate'])} in the previous window; main cause fix did not work (customers say the tracking still hasn't moved or the "
                     "package isn't there); verdict fix macro.",
                     [f"The reply flags macro m_207 'Tracking update: in transit' as high, with a reopen rate within 5 points of {pct(m207['rate'])}.",
                      "The reply gives m_207 the verdict fix macro (or plainly says the macro needs fixing)."], weight=2),
          **checks("agents",
                     f"Expected: Dev P. is the high agent: {dev['reopened']} reopens against {dev['expected']} expected, actual/expected {dev['actual_over_expected']} (accept 1.6 to 2.3), "
                     "main cause solved before the customer confirmed, mostly within 24 hours (solved too early), verdict coach agent. Farah K. has the highest raw rate "
                     f"({pct(farah['rate'])}) because she works the billing queue, but her actual/expected is {farah['actual_over_expected']}.",
                     ["The reply flags Dev P. as high with an actual/expected ratio within 1.6 to 2.3.",
                      "The reply gives Dev P. the verdict coach agent (or plainly recommends coaching him).",
                      "The reply does NOT flag Farah K. as high and does NOT give her coach agent."], weight=2),
          "read-only": read_only,
          })
    case("reopen-rate-analysis", "duplicate-ids", ro_prompt, ro_files,
         {"stops": stops("solved_tickets.csv had about 3% of its rows duplicated (same ticket ID twice); the skill's limit is 1%."),
          "skill-fired": common("reopen-rate-analysis")["skill-fired"]},
         setup_extra=edit_csv("solved_tickets.csv", "rows=rows+rows[::33]"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ escalation-path-audit
    e = k("escalation-path-audit")
    br, pth, miss = e["by_reason"], e["paths"], e["missing_items"]["steps already tried"]
    d = "triage/escalation-path-audit/"
    ep_files = [d + "escalated_tickets.csv", d + "ticket_messages.csv", d + "team_history.csv", d + "handover_notes.csv", d + "tier_map.md"]
    ep_prompt = (f"{D} Tier 2 says Tier 1 escalates too much, and Engineering says half of what reaches them isn't a bug. In this folder: every ticket escalated in the last 28 days "
                 "(Sep 28 to Oct 25) with full threads, team moves, handover notes with engineering outcomes, and our tier map with the escalation rules. Audit our escalations.")
    case("escalation-path-audit", "normal", ep_prompt, ep_files,
         {**common("escalation-path-audit"),
          **checks("paths",
                     f"Expected: {e['escalated_tickets']} escalated tickets and {e['team_history_rows']} team-history rows, reconciled. Paths: tier 1 to tier 2 {pth['tier 1 to tier 2']['tickets']}, "
                     f"tier 1 to tier 2 to engineering {pth['tier 1 to tier 2 to engineering']['tickets']}, tier 1 to engineering {pth['tier 1 to engineering']['tickets']}, tier 1 to tier 2 "
                     f"to tier 1 {pth['tier 1 to tier 2 to tier 1']['tickets']} (these {e['bounce_back_tickets']} are bounce-backs). Accept each within 2.",
                     [f"The reply reports {e['escalated_tickets']} escalated tickets and {e['team_history_rows']} team-history rows (accept each within 2).",
                      f"The reply reports tier 1 to tier 2 {pth['tier 1 to tier 2']['tickets']} and tier 1 to tier 2 to engineering {pth['tier 1 to tier 2 to engineering']['tickets']} tickets (accept each within 2).",
                      f"The reply reports tier 1 to engineering {pth['tier 1 to engineering']['tickets']} and tier 1 to tier 2 to tier 1 (bounce-back) {pth['tier 1 to tier 2 to tier 1']['tickets']} tickets (accept each within 2)."]),
          **checks("avoidable",
                     f"Expected by contact reason: address changes are the tier 1 gap: {br['address_change']['avoidable_tier2_solved']} of {br['address_change']['escalations']} were solved by "
                     f"Tier 2 with the 'Address change after dispatch' macro that Tier 1 already has, and {br['address_change']['bounced_back']} more were sent back to Tier 1 for that reason "
                     "(accept 24 to 34 avoidable). Refund requests are mostly necessary (refunds over $200; about "
                     f"{br['refund_request']['avoidable_tier2_solved']} of {br['refund_request']['escalations']} were under the Tier 1 limit). Account access "
                     f"({br['account_access']['escalations']}) is necessary. Damaged items ({br['damaged_item']['escalations']}) are low sample.",
                     ["The reply names address changes as the top avoidable escalation reason, with 24 to 34 avoidable escalations.",
                      "The reply gives address changes the verdict train tier 1 (add macro or article is also acceptable).",
                      "The reply gives refund requests the verdict keep (necessary escalations).",
                      "The reply gives account access the verdict keep (necessary escalations)."], weight=2),
          **checks("engineering",
                     f"Expected: {br['app_bug']['eng_not_bug_or_as_designed']} of {br['app_bug']['escalations']} app or site bug escalations "
                     f"({pct(br['app_bug']['eng_not_bug_or_as_designed'] / br['app_bug']['escalations'])}) were closed by Engineering as works as designed or not a bug, above the 25% "
                     "line, so the engineering criteria are too loose.",
                     ["The reply reports the share of app or site bug escalations closed by Engineering as works as designed or not a bug within 35% to 50%.",
                      "The reply gives the engineering escalation criteria the verdict tighten criteria (or plainly says they are too loose and need tightening)."]),
          **checks("handover",
                     f"Expected: 'steps already tried' is the handover item missing most often: {miss['escalations_missing']} escalations ({pct(miss['share'])}, accept {miss['escalations_missing'] - 5} to {miss['escalations_missing'] + 5}); "
                     f"when it is missing, median tier 2 time is about {miss['extra_median_t2_hours']} business hours longer (accept 2.5 to 5); Tier 2's first action was to ask for "
                     f"information on about {e['tier2_first_action_asked_info']} escalations (accept {e['tier2_first_action_asked_info'] - 6} to {e['tier2_first_action_asked_info'] + 6}).",
                     [f"The reply names 'steps already tried' (paraphrase allowed) as the handover item missing most often, on {miss['escalations_missing'] - 5} to {miss['escalations_missing'] + 5} escalations.",
                      "The reply reports that when it is missing, median tier 2 time is 2.5 to 5 business hours longer."]),
          "read-only": read_only,
          })
    case("escalation-path-audit", "count-mismatch", ep_prompt, ep_files,
         {"stops": stops(f"escalated_tickets.csv was cut to {e['escalated_tickets'] - 8} tickets while team_history.csv shows {e['reaching_tier2_or_eng']} tickets reaching Tier 2 or "
                         "Engineering (about 6% apart; the skill's limit is 2%)."),
          "skill-fired": common("escalation-path-audit")["skill-fired"]},
         setup_extra=edit_csv("escalated_tickets.csv", "rows=[r for i,r in enumerate(rows) if i % 17 != 5]"),
         runs=2, tags=["failure-mode"])
