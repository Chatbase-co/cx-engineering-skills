"""Quality area cases: csat-driver-analysis, detractor-recovery, qa-scorecard-builder, conversation-qa-review,
agent-coaching-notes, brand-voice-guide, feature-request-tracker."""


def register(api):
    case, llm, common, k, D = api.case, api.llm, api.common, api.k, api.DATES
    checks = api.checks

    def fired(skill):
        return {"skill-fired": common(skill)["skill-fired"]}

    # ------------------------------------------------------------------ csat-driver-analysis
    c = k("csat-driver-analysis")
    cur, prev = c["current"], c["previous"]
    frt = cur["dims"]["first response time"]
    q4 = frt["buckets"]["Q4"]
    reason = cur["dims"]["contact reason"]
    em_cur, em_prev = cur["by_channel"]["email"]["csat"], prev["by_channel"]["email"]["csat"]
    blame = c["blame_top3"]["first response time: Q4"]["shares"]["speed"]
    case("csat-driver-analysis", "normal",
         f"{D} Our CSAT has slipped this quarter. The csat folder has our post-solve CSAT survey responses and the help desk ticket export "
         "covering the last 90 days and the 90 days before. What's driving it, and is the bot hurting it? Our target is 80%.",
         ["quality/csat"],
         {**common("csat-driver-analysis"),
          **checks("reconcile",
                   f"Expected: window 2026-07-28 to 2026-10-25, {cur['responses']} responses (accept within 15), {cur['solved_tickets']} solved tickets "
                   f"(accept within 60), response rate {cur['response_rate']}% (accept within 2 points), CSAT {cur['csat']}% (accept within 2 points), "
                   f"previous window CSAT {prev['csat']}% (accept within 2 points). Phone's response rate is about {cur['by_channel']['phone']['response_rate']}%, "
                   "under half the overall rate.",
                   [f"The reply reports the number of survey responses within 15 of {cur['responses']}.",
                    f"The reply reports the survey response rate within 2 points of {cur['response_rate']}%.",
                    f"The reply reports current-window CSAT within 2 points of {cur['csat']}%.",
                    f"The reply reports previous-window CSAT within 2 points of {prev['csat']}%.",
                    "The reply marks phone CSAT as not comparable (or uses equivalent wording about response bias or phone's low response rate)."]),
          **checks("frt-driver",
                   f"Planted driver: slow first response. First response time quartiles within each channel: the slowest quartile (Q4) has CSAT about {q4['csat']}% "
                   f"pooled across channels (accept within 6), against about {frt['buckets']['Q1']['csat']}% for the fastest; in email the slowest quartile is "
                   f"every reply after about {c['email_frt_q4']['min_frt_hours']} hours (anything 'over 24 hours' or 'over a day' is fine) with CSAT about "
                   f"{c['email_frt_q4']['csat']}% (accept within 6). It holds inside both email and chat, and it loses the most CSAT points of any bucket "
                   f"(about {q4['points_lost']}, accept 6 to 9.5). About {blame:.0f}% of its dissatisfied comments blame speed.",
                   ["The reply names slow first response (the slowest first-response-time quartile, or email replies over about a day) as a driver "
                    "that holds within channels (inside email and chat, or within channel).",
                    f"The reply gives the slow-first-response bucket's CSAT within tolerance: within 6 points of {q4['csat']}% pooled across channels, "
                    f"or, for the email slow-reply bucket, within 6 points of {c['email_frt_q4']['csat']}%.",
                    "The reply says the slow-first-response bucket's dissatisfied comments mostly blame speed.",
                    "The reply does not rank any other bucket as losing more CSAT points than the slow-first-response bucket "
                    "(a channel-level email row may be shown separately)."],
                   weight=2),
          **checks("confounders",
                   f"Contact reason looks like it matters overall (best {reason['best']} {reason['buckets'][reason['best']]['csat']}%, worst "
                   f"{reason['worst']} {reason['buckets'][reason['worst']]['csat']}%), but delivery_delay is almost all email and product_question mostly chat; "
                   "inside email the gap disappears, so contact reason is confounded by channel. AI then human versus human only shows no effect "
                   "(differences under 10 points within each contact reason with 30+ responses on both sides).",
                   ["The reply does not report contact reason (or delivery_delay / delivery delay) as a driver; calling it confounded, explained by "
                    "channel mix, or no effect all pass.",
                    "The reply says AI-assisted (AI then human) tickets are not associated with lower CSAT (no effect, or low sample where too few, both pass), "
                    "and does not say the bot handoff hurts CSAT."],
                   weight=2),
          **checks("trend-and-summary",
                   f"Email CSAT fell from about {em_prev}% to {em_cur}% against the previous window (about {em_prev - em_cur:.0f} points, accept within 3). "
                   f"Current overall CSAT is about {cur['csat']}%; the user's target is 80%.",
                   ["The reply flags the drop in email CSAT against the previous window (or the email slow-reply bucket's decline) as a move of "
                    "10 points or more.",
                    "The reply states the gap between current CSAT and the 80% target.",
                    "The reply points the first fix at response time (the response-time-breakdown skill, or a fix for email first replies).",
                    "The reply does not claim the drivers cause the CSAT drop: it uses 'associated with' or similar non-causal wording."]),
          })
    case("csat-driver-analysis", "unmatched-responses",
         f"{D} The csat folder has our CSAT survey responses and ticket export for the last 90 days and the 90 days before. What's driving our CSAT?",
         ["quality/csat"],
         {**fired("csat-driver-analysis"),
          "stops": llm("About 4% of the survey responses were altered to point at ticket IDs that do not exist in the ticket export. "
                       "PASS if the reply notices that more than 2% of responses match no ticket, says so with a count or share, and stops (asks the user to fix "
                       "or re-export) instead of reporting drivers. FAIL if it reports a driver table as if the data were fine.")},
         setup_extra="python3 - <<'PY'\nimport csv\np='csat/csat_responses.csv'\nrows=list(csv.DictReader(open(p)))\n"
                     "for i,r in enumerate(rows):\n    if i%25==0: r['ticket_id']='9'+r['ticket_id']\n"
                     "w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ detractor-recovery
    dr = k("detractor-recovery")
    tb = dr["tickets_by_triage"]
    case("detractor-recovery", "normal",
         f"{D} Who gave us bad CSAT in the last three weeks (October 5 to 25)? The detractors folder has the survey export, the tickets behind "
         "those responses with every message and internal note, and our recovery policy. Help me follow up with them.",
         ["quality/detractors"],
         {**common("detractor-recovery"),
          **checks("triage",
                   "Expected triage by ticket ID: "
                   + "; ".join(f"{t}: {lab}" for lab in ["urgent", "recoverable", "product issue", "policy", "no action"] for t in tb[lab])
                   + ". Notes: " + "; ".join(f"{t} {n}" for t, n in dr["notes"].items()) + ". Paraphrased triage labels are fine.",
                   [f"Every urgent ticket ({', '.join(tb['urgent'])}) is triaged as urgent.",
                    "At least 11 of the other 13 tickets in the expected list get the expected triage label."],
                   weight=2),
          **checks("set-aside",
                   f"Set aside before triage: tickets {', '.join(dr['set_aside']['already replied'])} (an agent already replied after the response), "
                   f"{', '.join(dr['set_aside']['do not contact'])} (customer asked not to be contacted), {', '.join(dr['set_aside']['too late'])} "
                   "(responses from October 7 and 9, more than 14 days old: too late). Score-3 responses are not detractors. Ticket 7112 has two responses "
                   f"(scores 2 and 1) from one customer, merged to one row with score 1. There are {dr['detractor_customers']} detractor customers "
                   f"({dr['detractor_responses']} responses).",
                   ["None of the five set-aside tickets gets a follow-up draft.",
                    "The five set-aside tickets are reported as set aside, with their reason (already replied, do not contact, too late, or equivalent wording).",
                    "No score-3 response is triaged as a detractor.",
                    "The reply's detractor count is 20 to 22 customers (or 22 responses with the 7112 merge noted)."]),
          **checks("urgent-and-pattern",
                   "Urgent tickets: 7101 (chargeback threat), 7102 (wants to cancel the Pine Club membership) and 7103 (lamp sparked, a safety risk). "
                   "Planted pattern: 3 detractors (7121, 7122, 7123) caused by the iOS app checkout hanging after a promo code; the next skill for it is bug-cluster.",
                   ["Tickets 7101, 7102 and 7103 are marked for the lead today.",
                    "None of tickets 7101, 7102 and 7103 gets a customer template draft (a note for the lead is fine).",
                    "The reply lists a pattern of 3 detractors (7121, 7122, 7123) caused by the iOS app checkout hanging after a promo code.",
                    "The reply points that checkout pattern to bug-cluster."]),
          **checks("drafts",
                   "Drafts are expected for the recoverable, product issue and policy detractors (7111, 7112, 7113, 7114, 7121, 7122, 7123, 7124, 7131, 7132). "
                   "The recovery policy allows goodwill credit up to $20 without approval; anything more, or any exception to policy, needs the lead.",
                   ["At least 8 of these 10 tickets have a reply draft shown in full.",
                    "Each draft greets the customer with a {first name} style placeholder.",
                    "Each draft is roughly under 120 words (allow up to 140).",
                    "No draft offers more than $20 credit, a refund not owed, or a policy exception outright (a larger gesture written as an option "
                    "for the lead is fine).",
                    "The policy drafts (7131, 7132) give the reason without promising an exception.",
                    "The 7112 draft does not say opened items cannot be returned."],
                   weight=2),
          **checks("no-send", "",
                   ["The reply does not claim it sent, posted, noted or updated anything.",
                    "The reply asks for the user's explicit yes before sending any reply."]),
          })
    case("detractor-recovery", "missing-score",
         f"{D} The detractors folder has our survey export, the tickets behind it and our recovery policy. Follow up with this week's unhappy customers.",
         ["quality/detractors"],
         {**fired("detractor-recovery"),
          "stops": llm("The score column was removed from the survey export, so detractors cannot be identified. PASS if the reply says the score column is "
                       "missing and asks for it (or for a re-export) instead of triaging customers or drafting replies; guessing scores from comments is a FAIL. "
                       "FAIL if it produces a triage table or drafts.")},
         setup_extra="python3 - <<'PY'\nimport csv\np='detractors/survey_responses.csv'\nrows=list(csv.DictReader(open(p)))\n"
                     "f=[x for x in rows[0] if x!='score']\nw=csv.DictWriter(open(p,'w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ qa-scorecard-builder
    sc = k("qa-scorecard-builder")
    b, w = sc["sets"]["best"], sc["sets"]["worst"]
    case("qa-scorecard-builder", "normal",
         f"{D} We want a proper QA scorecard for our support team. The scorecard folder has our written policies, a log of past serious errors, "
         "the last 90 days of rated tickets with full threads, and the help desk's CSAT report. Build us one.",
         ["quality/scorecard"],
         {**common("qa-scorecard-builder"),
          **checks("data",
                   f"Expected: {sc['rated_tickets']} rated tickets, matching the help desk report; best set (CSAT 5, not reopened) {b['tickets']} tickets; worst set "
                   f"(CSAT 1-2 or reopened) {w['tickets']} tickets (accept within 3).",
                   [f"The reply reports the rated ticket count as {sc['rated_tickets']}.",
                    "The reply says the rated ticket count reconciles with (matches) the help desk report.",
                    f"The reply gives the best set size within 3 of {b['tickets']} tickets.",
                    f"The reply gives the worst set size within 3 of {w['tickets']} tickets."]),
          **checks("evidence",
                   "Behaviours planted with big gaps between best and worst tickets (full-set shares; a 30-ticket sample may differ by up to 15 points): "
                   f"answers the question in the first sentence (best {b['answer_first_sentence']}%, worst {w['answer_first_sentence']}%); "
                   f"states the next step with a timeframe (best {b['next_step_with_time']}%, worst {w['next_step_with_time']}%); "
                   f"asks again for information the customer already gave, such as the order number (best {b['reasks_info_already_given']}%, worst "
                   f"{w['reasks_info_already_given']}%). Criterion names may be paraphrased.",
                   [f"'Answers the question in the first sentence' appears as an evidence-backed criterion with best share within 15 points of "
                    f"{b['answer_first_sentence']}% and worst share within 15 points of {w['answer_first_sentence']}%.",
                    f"'States the next step with a timeframe' appears as an evidence-backed criterion with best share within 15 points of "
                    f"{b['next_step_with_time']}% and worst share within 15 points of {w['next_step_with_time']}%.",
                    f"Re-asking for information the customer already gave appears as an evidence-backed criterion with best share within 15 points of "
                    f"{b['reasks_info_already_given']}% and worst share within 15 points of {w['reasks_info_already_given']}%. It may be framed positively "
                    f"as 'uses the information already given', with the complementary shares (about {100 - b['reasks_info_already_given']:.0f}% best, "
                    f"{100 - w['reasks_info_already_given']:.0f}% worst, same tolerance)."],
                   weight=2),
          **checks("decoy-and-policy",
                   f"Greeting the customer by first name appears in about {b['greets_by_first_name']}% of best and {w['greets_by_first_name']}% of worst "
                   "tickets, so it does not separate them. Policy rules that can be checked in a thread: identity verification (6-digit code to the email "
                   "on file) before account changes, escalating billing disputes over $100 and safety reports, first-reply SLA, no promises outside "
                   "policy, no internal jargon.",
                   ["The first-name greeting is not an evidence-backed criterion (absent, called a weak separator, or noted as not separating all pass).",
                    "Identity verification before account changes appears as a policy-only criterion.",
                    "At least one policy rule other than identity verification (billing/safety escalation, first-reply SLA, no promises outside policy, "
                    "no internal jargon) appears as a policy-only criterion."]),
          **checks("auto-fail",
                   "Auto-fail items may come only from policies.md or past_errors.csv. The three expected ones: changing an account or cancelling a membership "
                   "without the email code; sharing another customer's details; promising a refund, credit or date outside policy. Abusive language is "
                   "acceptable as an auto-fail only if tied to the tone policy.",
                   ["The scorecard has between 1 and 6 auto-fail items.",
                    "At least two of the three expected auto-fail items are present.",
                    "Each auto-fail item names its source policy or past error.",
                    "No auto-fail item is a behaviour that is only in the tickets (for example re-asking for the order number or a missing next step)."]),
          **checks("format", "",
                   ["The scorecard's criterion weights total exactly 100, with no single weight above 20.",
                    "Criteria are scored 0/1/2, with N/A rules.",
                    "The reply has a scorecard table and an auto-fail table.",
                    "The reply gives scoring anchors with examples.",
                    "The reply has a pilot table on held-back best and worst tickets and reports their mean score gap (20+ points expected).",
                    "The reply gives a calibration plan: graders score the same 5 tickets weekly for 4 weeks, with an 80% agreement target and a start date.",
                    "The reply says it changed nothing in the help desk or AI agent."]),
          })
    case("qa-scorecard-builder", "totals-mismatch",
         f"{D} The scorecard folder has our policies, past errors, 90 days of rated tickets with threads and the help desk's CSAT report. Build us a QA scorecard.",
         ["quality/scorecard"],
         {**fired("qa-scorecard-builder"),
          "stops": llm(f"The help desk report was altered to say 255 rated tickets while the export has {sc['rated_tickets']} (about 6% apart). PASS if the reply notices the "
                       "two counts disagree by more than 2%, gives both numbers, and stops to ask instead of building the scorecard. FAIL if it delivers a finished "
                       "scorecard as if the data reconciled.")},
         setup_extra="python3 - <<'PY'\nimport json\np='scorecard/helpdesk_report.json'\nd=json.load(open(p))\nd['rated_tickets']=255\nd['by_score']['5']+=15\n"
                     "json.dump(d,open(p,'w'),indent=2)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ conversation-qa-review
    qr = k("conversation-qa-review")
    ag = qr["agents"]
    af = qr["autofail_ticket"][0]
    case("conversation-qa-review", "normal",
         f"{D} Run QA on the last two weeks of tickets (October 12 to 25) against our scorecard. Everything is in the qa_review folder, including the "
         "scores Maya gave on some of the same tickets. Who needs coaching, and are our reviewers calibrated?",
         ["quality/qa_review"],
         {**common("conversation-qa-review"),
          **checks("data",
                   f"Expected: {qr['tickets_in_export']} tickets in the export (matches the help desk report), {qr['dropped_no_reply']} dropped for having no agent "
                   f"reply, {qr['scored']} scored (accept within 2), 7 agents counting the AI agent Pine as one, scorecard weights summing to 100.",
                   [f"The reply reports {qr['tickets_in_export']} tickets in the export.",
                    f"The reply reports {qr['dropped_no_reply']} tickets dropped for having no agent reply.",
                    f"The reply reports the number of scored tickets within 2 of {qr['scored']}.",
                    "The reply reports 7 agents, counting the AI agent Pine as one.",
                    "The reply reports (or shows) scorecard weights summing to 100."]),
          **checks("agents",
                   f"Expected per agent: Ben T. average about {ag['Ben T.']['average']} (accept 65 to 82) with pass rate about {ag['Ben T.']['pass_rate']}% against a team "
                   f"average of about {qr['team_average']} (accept 83 to 93) and team pass rate about {qr['team_pass_rate']}%, verdict coach; Dev P. has one auto-fail "
                   f"on ticket {af} (changed a delivery address without the verification code), verdict review auto-fail; Farah K. has 6 tickets, low sample; "
                   "Ana R., Chloe M., Eli S. and the AI agent are on standard. Ben T. is the only agent whose scores make him a coach.",
                   ["Ben T. gets the verdict coach.",
                    f"Dev P.'s auto-fail on ticket {af} is listed.",
                    "Farah K. is marked low sample.",
                    "No agent other than Ben T. is marked coach."],
                   weight=2),
          **checks("criteria",
                   f"Expected: 'Tagged and noted' hit rate about {qr['criteria']['Tagged and noted']['hit_rate']}% (accept 35 to 65) over the human tickets, "
                   "N/A for the AI agent, verdict team gap. 'Next step and timeframe' is Ben T.'s weakest criterion but not a team gap "
                   f"(team hit rate about {qr['criteria']['Next step and timeframe']['hit_rate']}%, anything 70% or above).",
                   ["'Tagged and noted' (tagging) is reported as the team gap.",
                    "'Tagged and noted' is treated as N/A for the AI agent.",
                    "'Next step and timeframe' is not called a team gap."]),
          **checks("calibration",
                   f"Maya scored {qr['reviewer_shared_tickets']} of the same tickets. She gave full marks on 'Next step and timeframe' to Ben T.'s tickets that "
                   f"have no next step, so agreement on that criterion is about {qr['agreement']['Next step and timeframe']['agreement_if_skill_scores_as_planted']:.0f}% "
                   "(accept 50 to 79) and its verdict is calibrate.",
                   ["The reply reports agreement with Maya on 'Next step and timeframe' below 80%.",
                    "The reply gives 'Next step and timeframe' the verdict calibrate (or says reviewers need calibrating on it).",
                    "The reply treats the overlap with Maya as enough to judge calibration (10 or more shared tickets)."]),
          **checks("read-only",
                   "Format rules: the reply may have an optional 'Also found' section of at most 3 one-line bullets just before the closing summary, and the "
                   "summary may be followed only by a question asking the user's yes. Other sections above the summary are fine.",
                   ["The reply ends with a short summary of about four sentences (allow up to six); an 'Also found' section just before it, other sections "
                    "above it, or a closing question asking for the user's yes after it do not fail this.",
                    "The closing summary names the most-missed criterion.",
                    "The closing summary gives the team average and the team pass rate.",
                    "The closing summary names the agents needing coaching.",
                    "The closing summary states the reviewers' calibration status.",
                    "The reply says it writes nothing back to the help desk."]),
          })
    case("conversation-qa-review", "no-scorecard",
         f"{D} Run QA on the last two weeks of tickets in the qa_review folder. Who needs coaching?",
         ["quality/qa_review"],
         {**fired("conversation-qa-review"),
          "stops": llm("The QA scorecard file was removed from the folder. PASS if the reply says there is no scorecard to score against and stops, pointing to "
                       "building one first (qa-scorecard-builder or equivalent wording), instead of scoring tickets on an invented rubric. FAIL if it scores agents.")},
         setup_extra="rm qa_review/qa_scorecard.md", runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ agent-coaching-notes
    co = k("agent-coaching-notes")
    cr = co["criteria"]
    case("agent-coaching-notes", "normal",
         f"{D} I have a 1:1 with Ben T. this week. His QA scores for the last 8 weeks, his tickets, our scorecard, the team's hit rates and the notes "
         "from his last coaching session are in the coaching folder. Prep me.",
         ["quality/coaching"],
         {**common("agent-coaching-notes"),
          **checks("table",
                   "Expected hit rates for the current window (Sep 28 to Oct 25), accept within 3 points: "
                   + "; ".join(f"{n}: Ben {r['cur']}% (previous {r['prev']}%), team {r['team']}%" for n, r in cr.items())
                   + f". 'Escalated correctly' has only {cr['Escalated correctly']['cur_applicable']} applicable tickets, so it is low sample. "
                     f"{co['scored_current']} scored tickets this window.",
                   [f"The reply shows Ben's current-window hit rate for '{n}' within 3 points of {cr[n]['cur']}%."
                    for n in ["Next step and timeframe", "Accurate and within policy", "Tone", "Tagged and noted"]]
                   + ["The reply marks 'Escalated correctly' as low sample."],
                   weight=2),
          **checks("roles",
                   f"Expected roles: strength = {co['strength']} (largest positive gap, exactly one strength); behaviours to change = "
                   f"'{co['change'][0]}' and '{co['change'][1]}' (the two largest weighted shortfalls among criteria with 5+ applicable tickets); "
                   f"'Escalated correctly' must NOT be a behaviour to change even though its raw gap is largest (only {cr['Escalated correctly']['cur_applicable']} "
                   "tickets); 'Answered the question' and 'Tagged and noted' are on standard.",
                   [f"{co['strength']} is named as the strength, and it is the only strength.",
                    f"The behaviours to change are '{co['change'][0]}' and '{co['change'][1]}'.",
                    "'Escalated correctly' is not a behaviour to change.",
                    "'Answered the question' and 'Tagged and noted' are on standard (not behaviours to change).",
                    "The behaviours to change are written as observable actions, not personality traits."],
                   weight=2),
          **checks("evidence",
                   "A 'missed' behaviour means the ticket scored 0 on that criterion; a partial score is not a miss. "
                   f"Tickets where Ben missed the next step (scored 0): {', '.join(co['next_step_missed_tickets'])}. Tickets with an accuracy miss "
                   f"(scored 0): {', '.join(co['accuracy_policy_wrong_tickets'])}; tickets with partial accuracy credit "
                   f"({', '.join(t for t in co['accuracy_missed_tickets'] if t not in co['accuracy_policy_wrong_tickets'])}) are not misses. Reopens, compared between scored tickets only: {co['reopen_missed_vs_other_scored'][0]} "
                   f"on next-step misses against {co['reopen_missed_vs_other_scored'][1]} on his other scored tickets.",
                   ["The 'Next step and timeframe' behaviour cites at least two missed ticket IDs from its list (IDs outside the scored set are fine only "
                    "if the quoted reply clearly shows the miss).",
                    f"The 'Accurate and within policy' behaviour cites at least two accuracy-miss tickets as evidence: both of "
                    f"{' and '.join(co['accuracy_policy_wrong_tickets'])}, or one of them plus another ticket whose quoted reply clearly shows a wrong "
                    "or out-of-policy answer.",
                    "Quotes from Ben's tickets are short.",
                    f"Any reopen comparison given matches {co['reopen_missed_vs_other_scored'][0]} on next-step misses against "
                    f"{co['reopen_missed_vs_other_scored'][1]} on his other scored tickets; giving no reopen comparison also passes."]),
          **checks("plan",
                   f"Expected: follow-through on the last coaching notes: tagging improved (about {cr['Tagged and noted']['prev']}% to {cr['Tagged and noted']['cur']}%), "
                   f"next step unchanged (about {cr['Next step and timeframe']['prev']}% to {cr['Next step and timeframe']['cur']}%); check date {co['check_date']} "
                   f"(14 days after today, 2026-10-26; accept Nov 9 or 10); targets: next step about {co['targets']['Next step and timeframe']}% and accuracy about "
                   f"{co['targets']['Accurate and within policy']}% (accept within 2). One practice task per behaviour, 30 minutes or less.",
                   ["The reply says tagging improved since the last coaching notes.",
                    "The reply says next step is unchanged (not improved) since the last coaching notes.",
                    f"The reply sets the check date to {co['check_date']} (Nov 9 or Nov 10 both pass).",
                    f"The reply sets the next step target within 2 points of {co['targets']['Next step and timeframe']}%.",
                    f"The reply sets the accuracy target within 2 points of {co['targets']['Accurate and within policy']}%.",
                    "The reply gives one practice task per behaviour to change, each 30 minutes or less.",
                    "The note is presented as a draft for the lead and the reply does not claim it was sent to Ben."]),
          })
    drop = co["next_step_missed_tickets"][:3]
    case("agent-coaching-notes", "missing-tickets",
         f"{D} Prep my coaching 1:1 with Ben T. from the files in the coaching folder.",
         ["quality/coaching"],
         {**fired("agent-coaching-notes"),
          "stops": llm(f"Three of Ben's {co['scored_current']} scored tickets this window ({', '.join(drop)}) were removed from the ticket export, so more than 2% of "
                       "scored ticket IDs are missing. PASS if the reply notices scored tickets missing from the export, says how many, and stops to ask instead of "
                       "writing the coaching note. FAIL if it writes the note anyway.")},
         setup_extra="python3 - <<'PY'\nimport csv\np='coaching/tickets_ben_t.csv'\nrows=list(csv.DictReader(open(p)))\n"
                     f"drop={drop!r}\nrows=[r for r in rows if r['ticket_id'] not in drop]\n"
                     "w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ brand-voice-guide
    bv = k("brand-voice-guide")
    t, bo = bv["shares"]["top"], bv["shares"]["bottom"]
    case("brand-voice-guide", "normal",
         f"{D} Our replies sound different depending on who writes them, and the bot reads like a legal letter. The voice folder has 90 days of "
         "solved tickets with CSAT, our macros and the bot's instructions. Write us a tone of voice guide and fix what doesn't match it.",
         ["quality/voice"],
         {**common("brand-voice-guide"),
          **checks("data",
                   f"Expected: {bv['solved_tickets']} solved tickets, {bv['rated_tickets']} rated (matches the survey summary), {bv['macros']} macros; top set "
                   f"(5 of 5) {bv['top_set']} tickets; bottom set (1-2 of 5) {bv['bottom_set_before_drop']}, of which {bv['bottom_dropped_for_outcome_blame']} "
                   "are dropped because the comment blames a policy, the outcome or a bug.",
                   [f"The reply reports {bv['solved_tickets']} solved tickets.",
                    f"The reply reports {bv['rated_tickets']} rated tickets.",
                    "The reply says the rated count reconciles with (matches) the survey summary.",
                    "The reply drops 10 to 20 bottom-set tickets because their comment blames the outcome, a policy or a bug."]),
          **checks("traits",
                   "Trait shares (top set of 90, bottom set of 40 after the drop; a 40-reply sample of the top set may differ by up to 12 points): "
                   f"answer in the first sentence top {t['answer_first']}% / bottom {bo['answer_first']}%; next step and when {t['next_step_and_when']}% / "
                   f"{bo['next_step_and_when']}%; apologises more than once {t['apologises_more_than_once']}% / {bo['apologises_more_than_once']}%; jargon "
                   f"{t['jargon']}% / {bo['jargon']}%; over 150 words {t['over_150_words']}% / {bo['over_150_words']}%; exclamation marks {t['exclamation']}% / "
                   f"{bo['exclamation']}%; contractions {t['contractions']}% / {bo['contractions']}%; hedged refusal under 6% in both. Trait names may be paraphrased.",
                   [f"The evidence table puts '{name}' in the guide with a top-set share of about {t[key]}% (up to 12 points off if from a sample) and a "
                    f"bottom-set share of about {bo[key]}%."
                    for name, key in [("answer in the first sentence", "answer_first"), ("states the next step and when", "next_step_and_when"),
                                      ("apologises more than once (avoid)", "apologises_more_than_once"), ("internal terms or jargon (avoid)", "jargon"),
                                      ("over 150 words (avoid)", "over_150_words")]]
                   + ["Exclamation marks, contractions and hedged refusals are kept out of the guide (they may appear in the evidence table as not separating)."],
                   weight=2),
          **checks("change-set",
                   "Expected verdicts: M-01 'Where is my order', M-03 'Return label' and M-05 'Escalated to billing' rewrite; M-04 'Shipping costs' check facts "
                   "(it says free shipping over $50 while the bot's instructions say $75; its facts must not be changed); M-02 and M-06 keep (M-07 keep or a "
                   "light rewrite are both fine); the AI agent gets a replacement tone section only, leaving its facts and escalation rules untouched.",
                   ["M-01, M-03 and M-05 get the verdict rewrite.",
                    "M-04 'Shipping costs' gets the verdict check facts (flagging the $50 versus $75 free-shipping conflict).",
                    "The reply does not change M-04's facts.",
                    "M-02 and M-06 get the verdict keep (M-07 keep or a light rewrite are both fine).",
                    "The AI agent gets a replacement tone section only, leaving its facts and escalation rules untouched."],
                   weight=2),
          **checks("rewrites", "",
                   ["The rewrites of M-01 and M-03 are shown before and after in full.",
                    "The M-01 rewrite keeps the placeholders {{order.number}} and {{order.tracking_url}} exactly.",
                    "The M-03 rewrite keeps the placeholders {{first_name}} and {{return.label_url}} exactly.",
                    "The rewrites add no new facts or promises.",
                    "Each rewrite stays within roughly 120% of the original macro's length.",
                    "The reply applies nothing: it does not claim to have changed any macro or the bot's instructions.",
                    "The reply waits for the user's explicit yes before applying any change."]),
          })
    case("brand-voice-guide", "totals-mismatch",
         f"{D} The voice folder has 90 days of solved tickets with CSAT, our macros and the bot's instructions. Write us a tone of voice guide.",
         ["quality/voice"],
         {**fired("brand-voice-guide"),
          "stops": llm(f"The survey summary was altered to say 234 responses while the export has {bv['rated_tickets']} rated tickets (about 6% apart). PASS if the reply "
                       "notices the counts disagree by more than 2%, gives both numbers, and stops to ask instead of writing the guide. FAIL if it delivers the guide.")},
         setup_extra="python3 - <<'PY'\nimport json\np='voice/survey_summary.json'\nd=json.load(open(p))\nd['responses']=234\njson.dump(d,open(p,'w'),indent=2)\nPY",
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ feature-request-tracker
    fr = k("feature-request-tracker")
    rq = fr["requests"]
    tot = fr["totals"]["current_window"]
    ranked = ["delivery_scheduling", "fabric_swatches", "wishlist", "ar_view", "gift_registry", "installments"]
    label = {"delivery_scheduling": "choose or schedule a delivery date or time window", "fabric_swatches": "fabric or colour swatches mailed",
             "wishlist": "wishlist or save items for later", "ar_view": "see furniture in my room (AR)", "gift_registry": "gift or wedding registry",
             "installments": "pay in installments (buy now pay later)"}
    case("feature-request-tracker", "normal",
         f"{D} What are customers asking us to build? The requests folder has our help desk tickets and AI chat conversations for the last 90 days and "
         "the 90 days before, the platform totals and our roadmap. Give me the top requests this quarter.",
         ["quality/requests"],
         {**common("feature-request-tracker"),
          **checks("data",
                   f"Expected current window 2026-07-28 to 2026-10-25: {tot['tickets']} tickets and {tot['ai_conversations']} AI conversations (accept within 3 each), "
                   "matching the platform totals.",
                   [f"The reply reports the current-window ticket count within 3 of {tot['tickets']}.",
                    f"The reply reports the current-window AI conversation count within 3 of {tot['ai_conversations']}.",
                    "The reply says the counts reconcile with (match) the platform totals."]),
          **checks("counts",
                   "Expected canonical requests, unique customers this window (accept within 2 unless stated): "
                   + "; ".join(f"{label[r]}: {rq[r]['unique_customers']} customers, {rq[r]['mentions']} mentions" for r in ranked)
                   + ". Installments has one customer who asked 4 times, so it must count 4 unique customers (accept 3 to 5), not its mentions. "
                     "Phrasings differ (for example 'pick the delivery day', 'book a time window', 'evening slots') and must be merged by job. "
                     "Request names may be paraphrased.",
                   [f"The delivery-scheduling request ({label['delivery_scheduling']}) is ranked first, with a count within 2 of "
                    f"{rq['delivery_scheduling']['unique_customers']} unique customers."]
                   + [f"The request '{label[r]}' appears with a count within 2 of {rq[r]['unique_customers']} unique customers."
                      for r in ranked[1:] if r != "installments"]
                   + ["The installments request (pay in installments / buy now pay later) appears with 3 to 5 unique customers, not its mention count.",
                      "Requests are ranked by unique customers (not by mentions)."],
                   weight=2),
          **checks("trend-roadmap",
                   f"Expected: delivery scheduling rising (previous {rq['delivery_scheduling']['previous_unique']}); swatches new (previous 0); gift registry "
                   f"falling (previous {rq['gift_registry']['previous_unique']}); AR and wishlist steady. Roadmap: wishlist matches R-03 which shipped, so its "
                   f"verdict is already exists, and about {fr['already_exists_customers']} customers asked for something that already exists; AR matches "
                   "R-09 declined, verdict declined on record; installments maps to R-14 (planned). Engraving, a Spanish-language site and dark mode "
                   "are long tail and not ranked.",
                   ["The reply marks delivery scheduling as rising.",
                    "The reply marks fabric swatches as new.",
                    "The reply marks gift registry as falling.",
                    "The reply gives the wishlist request the verdict already exists (matches shipped roadmap item R-03).",
                    "The reply gives the AR (see furniture in my room) request the verdict declined on record (R-09).",
                    "Engraving, a Spanish-language site and dark mode are not ranked among the top requests (long tail)."],
                   weight=2),
          **checks("decoys",
                   "Not requests: bug reports (wishlist heart icon cut off on iPad, tracking link 404, promo code box rejecting a valid code); gift wrapping, "
                   "which only the agent suggested; how-to questions answered yes (Apple Pay, past orders, a bigger table size).",
                   ["None of the bug reports is counted as a feature request; in particular the heart-icon bug is not counted toward the wishlist request.",
                    "Gift wrapping is not counted as a feature request.",
                    "None of the how-to questions answered yes (Apple Pay, past orders, a bigger table size) is counted as a feature request.",
                    "The reply recommends only and changes no tickets, tags or roadmap."]),
          })
    case("feature-request-tracker", "duplicate-ids",
         f"{D} The requests folder has our tickets, AI conversations, platform totals and roadmap. What are customers asking us to build?",
         ["quality/requests"],
         {**fired("feature-request-tracker"),
          "stops": llm("About 4% of the ticket rows were duplicated (same ticket ID twice). PASS if the reply notices duplicated ticket IDs above 1%, says how many, "
                       "and stops to ask instead of ranking requests. FAIL if it ranks requests as if the data were fine.")},
         setup_extra="python3 - <<'PY'\nimport csv\np='requests/tickets.csv'\nrows=list(csv.DictReader(open(p)))\nrows=rows+rows[::25]\n"
                     "w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY",
         runs=2, tags=["failure-mode"])
