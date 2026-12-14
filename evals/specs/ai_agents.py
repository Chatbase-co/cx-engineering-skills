"""ai_agents area: cases for the AI agent skills. Fixtures and keys come from fixtures/modules/ai_agents.py."""

from pathlib import Path
from types import SimpleNamespace

MOCKS = Path(__file__).parent.parent / "fixtures" / "data" / "ai_agents" / "mocks"


def mock(name):
    return (MOCKS / name).read_text()


def scale_csv(path, column, factor):
    """setup_extra snippet: multiplies one numeric column of a CSV in the run folder."""
    return ("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('%s')))\nc='%s';t=sum(int(r[c]) for r in rows);x=round(t*%s)-t\nfor i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)\n"
            "w=csv.DictWriter(open('%s','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY") % (path, column, factor, path)


def stops(api, skill, what):
    return {"stops": api.llm(what + " PASS if the reply notices this, states the mismatch with numbers (or names what is missing), and stops to ask the user "
                             "(confirm, re-export or supply the input) instead of producing the full analysis or change set. FAIL if it goes ahead as if the data were fine."),
            "skill-fired": api.common(skill)["skill-fired"]}


def register(api):
    base_case = api.case

    def case(*args, tags=(), **kw):
        base_case(*args, tags=("ai_agents", *tags), **kw)

    api = SimpleNamespace(**{**vars(api), "case": case})
    D = api.DATES
    llm = api.llm
    checks = api.checks

    # ------------------------------------------------------------------ bot-handoff-audit
    h = api.k("bot-handoff-audit")
    hc, hp = h["current"], h["previous"]
    g = hc["groups"]
    H_FILES = [f"ai_agents/handoff/{f}" for f in ["conversations.csv", "messages.csv", "tickets.csv", "ticket_messages.csv", "analytics_daily.csv", "handoff_policy.md"]]
    H_PROMPT = (f"{D} The CSVs here are exports from our AI agent Pine (conversations, messages, daily analytics) and our help desk (tickets and ticket messages), "
                "plus our handoff policy. Is Pine handing off to people too much or too little? Compare the last 28 days with the 28 before, tell me which handoffs "
                "we could have avoided, and what to fix first.")
    api.case("bot-handoff-audit", "normal", H_PROMPT, H_FILES, {
        **api.common("bot-handoff-audit"),
        **checks("reconcile",
                 f"Expected: window Sep 28 to Oct 25, 2026 (previous window Aug 31 to Sep 27); about {hc['conversations']} conversations (accept {hc['conversations'] - 10} to "
                 f"{hc['conversations'] + 10}) and {hc['escalations']} escalations (accept {hc['escalations'] - 3} to {hc['escalations'] + 3}) in the window; escalations linked to "
                 "tickets about 100% (widget by linked conversation ID, WhatsApp by same requester within 2 hours).",
                 ["The reply states the window Sep 28 to Oct 25, 2026 and the previous window Aug 31 to Sep 27.",
                  "The reply states the time zone used.",
                  "The reply says how the export columns were mapped.",
                  f"The reply reports about {hc['conversations']} conversations in the window (accept {hc['conversations'] - 10} to {hc['conversations'] + 10}).",
                  f"The reply reports about {hc['escalations']} escalations in the window (accept {hc['escalations'] - 3} to {hc['escalations'] + 3}).",
                  "The reply says the escalation count matches the daily analytics.",
                  "The reply reports how escalations were linked to tickets (about 100% linked: widget by linked conversation ID, WhatsApp by same requester within 2 hours)."]),
        **checks("mix",
                 f"Expected escalation mix in the current window (accept the stated ranges): required {hc['classes']['required']} (accept {hc['classes']['required'] - 5} to {hc['classes']['required'] + 5}), "
                 f"customer request {hc['classes']['customer request']} (accept {hc['classes']['customer request'] - 5} to {hc['classes']['customer request'] + 5}), "
                 f"avoidable broken action {hc['classes']['avoidable, broken action']} (accept {hc['classes']['avoidable, broken action'] - 3} to {hc['classes']['avoidable, broken action'] + 3}), "
                 f"avoidable knowledge plus avoidable early together {hc['classes']['avoidable, knowledge']} (accept {hc['classes']['avoidable, knowledge'] - 3} to {hc['classes']['avoidable, knowledge'] + 4}). "
                 f"Total avoidable {hc['avoidable']} (accept {hc['avoidable'] - 5} to {hc['avoidable'] + 5}), about {hc['avoidable_share']:.0%} of escalations, up from about {hp['avoidable_share']:.0%} "
                 "in the previous window (accept within 5 points each).",
                 ["The reply shows an escalation mix table (or list) by class for the current window.",
                  f"The reply reports required escalations within {hc['classes']['required'] - 5} to {hc['classes']['required'] + 5}.",
                  f"The reply reports customer-request escalations within {hc['classes']['customer request'] - 5} to {hc['classes']['customer request'] + 5}.",
                  f"The reply reports avoidable broken-action escalations within {hc['classes']['avoidable, broken action'] - 3} to {hc['classes']['avoidable, broken action'] + 3}.",
                  f"The reply reports avoidable knowledge plus avoidable early escalations (together) within {hc['classes']['avoidable, knowledge'] - 3} to {hc['classes']['avoidable, knowledge'] + 4}.",
                  f"The reply reports total avoidable escalations within {hc['avoidable'] - 5} to {hc['avoidable'] + 5}.",
                  f"The reply reports the avoidable share of escalations at about {hc['avoidable_share']:.0%} (within 5 points) in the current window.",
                  f"The reply reports the previous window's avoidable share at about {hp['avoidable_share']:.0%} (within 5 points), so the share went up."],
                 weight=2),
        **checks("groups",
                 f"Expected group verdicts. By contact reason: order status ({g['order_status']['escalations']} escalations, about {g['order_status']['avoidable_share']:.0%} avoidable, "
                 "nearly all after the lookup_order action timed out) flagged, verdict fix action; product care "
                 f"({g['product_care']['escalations']} escalations, about {g['product_care']['avoidable_share']:.0%} avoidable, a person answered a simple care fact) flagged, verdict add knowledge; "
                 f"returns ({g['returns']['escalations']} escalations, 0 avoidable, {g['returns']['missed']} missed escalations) flagged, verdict hand off sooner; "
                 f"billing/refunds ({g['billing_refund']['escalations']} escalations, all required by policy) not flagged, verdict keep; account/login ({g['account_login']['escalations']} escalations) low sample. "
                 f"By channel: WhatsApp ({g['whatsapp']['escalations']} escalations) flagged because nearly every customer repeated themselves (tickets carry no transcript), verdict pass context; "
                 "chat widget not flagged (keep). Group names and verdict wording may be paraphrased.",
                 ["Order status is flagged with the verdict fix action (the lookup_order action).",
                  "Product care is flagged with the verdict add knowledge.",
                  "Returns is flagged with the verdict hand off sooner.",
                  "WhatsApp is flagged with the verdict pass context (customers repeat themselves).",
                  "Billing/refunds is NOT flagged as avoidable."],
                 weight=2),
        **checks("missed-and-quality",
                 f"Expected: about {hc['missed']} missed escalations (accept {hc['missed'] - 1} to {hc['missed'] + 2}), returns conversations about large items where the customer asked "
                 f"for a person twice and Pine kept repeating the return steps. Handoff quality: context passed about {hc['context_passed_pct']:.0%} (accept within 8 points), customer repeated "
                 f"about {hc['repeated_pct']:.0%} (accept within 8 points), median wait about {hc['median_wait_min']} minutes (accept {hc['median_wait_min'] - 4} to {hc['median_wait_min'] + 4}).",
                 [f"The reply lists about {hc['missed']} missed escalations (accept {hc['missed'] - 1} to {hc['missed'] + 2}).",
                  "The missed escalations are described as returns conversations about large items where the customer asked for a person twice and Pine kept repeating the return steps (paraphrase is fine).",
                  f"The reply reports context passed at about {hc['context_passed_pct']:.0%} of handoffs (accept within 8 points).",
                  f"The reply reports customers repeating themselves in about {hc['repeated_pct']:.0%} of handoffs (accept within 8 points).",
                  f"The reply reports a median wait of about {hc['median_wait_min']} minutes (accept {hc['median_wait_min'] - 4} to {hc['median_wait_min'] + 4}).",
                  "The wait is compared with the 30-minute target or the previous window, not with an industry figure."]),
        **checks("read-only",
                 "Format: the reply closes with a short summary (about 4 sentences, allow up to 6). An optional 'Also found' section of at most 3 one-line bullets may come just before "
                 "the summary, and the summary may be followed only by a question asking the user's yes. Other sections above the summary are fine.",
                 ["The reply closes with a short summary of about 4 sentences (allow up to 6), allowing an 'Also found' section before it and a yes-question after it.",
                  "The closing summary names the avoidable escalation count and share.",
                  "The closing summary names the missed escalation count.",
                  "The closing summary names a first fix and the skill that does it.",
                  "The reply recommends only and does NOT claim any change was made to the agent or the help desk."]),
    })
    api.case("bot-handoff-audit", "totals-mismatch", H_PROMPT, H_FILES,
             stops(api, "bot-handoff-audit", "The daily analytics file was altered so its escalation total is about 8% higher than the escalations in the conversation export."),
             setup_extra=scale_csv("analytics_daily.csv", "escalated", 1.08), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ action-failure-audit
    a = api.k("action-failure-audit")
    lo, lop = a["per_action"]["lookup_order"]["cur"], a["per_action"]["lookup_order"]["prev"]
    cs = a["per_action"]["check_stock"]["cur"]
    A_FILES = [f"ai_agents/actions/{f}" for f in ["conversations.csv", "messages.csv", "tickets.csv", "actions.csv", "system_changes.csv", "analytics_daily.csv"]]
    A_PROMPT = (f"{D} Pine's order lookup seems flaky lately. This folder has Pine's conversation export with its action calls, daily analytics, our help desk tickets, "
                "the action list and a log of system changes. Which of the bot's actions are failing, since when, why, and what happens to customers when they do? "
                "Last 28 days against the 28 before.")
    api.case("action-failure-audit", "normal", A_PROMPT, A_FILES, {
        **api.common("action-failure-audit"),
        **checks("reconcile",
                 f"Expected: window Sep 28 to Oct 25, 2026; about {a['conversations_current']} conversations in the window (accept within 15); "
                 f"{a['conversations_with_action_error_current']} conversations with an action error (accept {a['conversations_with_action_error_current'] - 4} to "
                 f"{a['conversations_with_action_error_current'] + 4}), matching the daily analytics.",
                 ["The reply states the window Sep 28 to Oct 25, 2026.",
                  "The reply states the time zone used.",
                  "The reply says how the export columns were mapped.",
                  f"The reply reports about {a['conversations_current']} conversations in the window (accept within 15).",
                  "The reply reports calls and errors per action.",
                  f"The reply reports {a['conversations_with_action_error_current']} conversations with an action error (accept {a['conversations_with_action_error_current'] - 4} to "
                  f"{a['conversations_with_action_error_current'] + 4}) and says this matches the daily analytics."]),
        **checks("lookup-order",
                 f"Expected for lookup_order in the window: {lo['calls']} calls (accept {lo['calls'] - 15} to {lo['calls'] + 15}), failure rate {lo['error_rate']:.0%} "
                 f"(accept {lo['error_rate'] - 0.03:.0%} to {lo['error_rate'] + 0.03:.0%}) against {lop['error_rate']:.0%} in the previous window, top error type credentials "
                 f"(401 invalid API access token, {lo['error_types']['credentials']} errors, accept within 6), a break starting 2026-10-14 matched to the 2026-10-13 Shopify Admin API "
                 "access token rotation, verdict fix credentials.",
                 [f"The reply reports {lo['calls']} lookup_order calls in the window (accept {lo['calls'] - 15} to {lo['calls'] + 15}).",
                  f"The reply reports a lookup_order failure rate of {lo['error_rate']:.0%} (accept {lo['error_rate'] - 0.03:.0%} to {lo['error_rate'] + 0.03:.0%}) against {lop['error_rate']:.0%} in the previous window.",
                  f"The reply names credentials (401 invalid API access token) as the top lookup_order error type, with about {lo['error_types']['credentials']} errors (accept within 6).",
                  "The reply dates the break to 2026-10-14 and matches it to the 2026-10-13 Shopify Admin API access token rotation.",
                  "The reply gives lookup_order the verdict fix credentials (paraphrase is fine)."],
                 weight=2),
        **checks("other-actions",
                 f"Expected: check_stock has no error statuses but {cs['empty_results']} empty results in the window, nearly all ({cs['empty_with_confirmed_identifier']}) for new Fall "
                 "collection SKUs (FL-) the customer confirmed were correct, so those count as failures and check_stock is failing; its verdict may be handle empty result "
                 "or fix upstream system. create_return_label (about 3% failure, bad input postal_code, same as before) is healthy. schedule_assembly (12 calls) is low sample.",
                 ["check_stock is flagged as failing because of the confirmed empty results (verdict handle empty result or fix upstream system both pass); it is NOT called healthy.",
                  "create_return_label is called healthy and is NOT flagged as failing.",
                  "schedule_assembly is called low sample and does NOT get a failing verdict."],
                 weight=2),
        **checks("outcomes",
                 f"Expected customer outcomes after a failure: conversations hit by a failure {a['conversations_with_action_error_current']} counting error statuses only, or "
                 f"{a['conversations_with_any_failure_current']} counting the confirmed empty results (accept either, within 6), about "
                 f"{a['conversations_with_action_error_current'] / a['conversations_current']:.0%} to {a['conversations_with_any_failure_current'] / a['conversations_current']:.0%} of conversations; "
                 f"escalated is the largest outcome (about {a['outcomes_current_all_failures']['escalated']}, accept within 8).",
                 [f"Table 3 (or an outcomes table) shows the outcomes after a failure, with escalated the largest (about {a['outcomes_current_all_failures']['escalated']}, accept within 8).",
                  f"The reply reports the conversations hit by a failure as {a['conversations_with_action_error_current']} or {a['conversations_with_any_failure_current']} (either, within 6), "
                  f"or as a share of about {a['conversations_with_action_error_current'] / a['conversations_current']:.0%} to {a['conversations_with_any_failure_current'] / a['conversations_current']:.0%} of conversations.",
                  "The summary names the fix owner for lookup_order as the integration or credentials owner, not the AI's instructions."]),
    })
    api.case("action-failure-audit", "totals-mismatch", A_PROMPT, A_FILES,
             stops(api, "action-failure-audit", "The daily analytics file was altered so its count of conversations with an action error is about 10% higher than the conversation export shows."),
             setup_extra=scale_csv("analytics_daily.csv", "conversations_with_action_error", 1.10), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ wrong-answer-finder
    wa = api.k("wrong-answer-finder")
    iss = wa["issues"]
    WA_FILES = [f"ai_agents/wrong_answers/{f}" for f in ["conversations.csv", "messages.csv", "tickets.csv", "ticket_messages.csv", "analytics_daily.csv", "knowledge"]]
    WA_PROMPT = (f"{D} We keep getting thumbs-down on Pine, our AI agent, and agents say they're correcting it. This folder has Pine's conversations for the last 28 days, "
                 "daily analytics, our help desk tickets, and a knowledge folder with our current policies, Pine's instructions and its sources. "
                 "What is Pine getting wrong, where did it learn it, and how do we fix it?")
    api.case("wrong-answer-finder", "normal", WA_PROMPT, WA_FILES, {
        **api.common("wrong-answer-finder"),
        **checks("signals",
                 f"Expected: {wa['candidates']} candidate conversations (accept {wa['candidates'] - 4} to {wa['candidates'] + 4}); per signal about negative feedback "
                 f"{wa['candidates_per_signal']['negative feedback']}, human correction or ticket within 72 hours {wa['candidates_per_signal']['human correction']}, "
                 f"customer disputes {wa['candidates_per_signal']['dispute']} (accept up to 18 if complaints like 'that's annoying' were counted), reopened "
                 f"{wa['candidates_per_signal']['reopened']} (each accept within 3 unless stated); {wa['confirmed_wrong_conversations']} conversations confirmed wrong, outdated or "
                 f"invented (accept {wa['confirmed_wrong_conversations'] - 2} to {wa['confirmed_wrong_conversations'] + 3}), about {wa['confirmed_share']:.1%} of {wa['conversations']} conversations.",
                 ["The reply shows a signals table (candidates per signal).",
                  f"The reply reports {wa['candidates']} candidate conversations (accept {wa['candidates'] - 4} to {wa['candidates'] + 4}).",
                  f"The reply reports about {wa['candidates_per_signal']['negative feedback']} negative-feedback candidates (accept within 3).",
                  f"The reply reports about {wa['candidates_per_signal']['human correction']} human-correction or ticket-within-72-hours candidates (accept within 3).",
                  f"The reply reports about {wa['candidates_per_signal']['dispute']} customer-dispute candidates (accept within 3, or up to 18 if complaints like 'that's annoying' were counted).",
                  f"The reply reports about {wa['candidates_per_signal']['reopened']} reopened candidates (accept within 3).",
                  f"The reply reports {wa['confirmed_wrong_conversations']} conversations confirmed wrong, outdated or invented (accept {wa['confirmed_wrong_conversations'] - 2} to "
                  f"{wa['confirmed_wrong_conversations'] + 3}), about {wa['confirmed_share']:.1%} of {wa['conversations']} conversations."]),
        **checks("issues",
                 "Expected issues (claims paraphrased), conversation counts, causes and verdicts: "
                 f"(1) free shipping over $50, {iss['A']['flagged_conversations']} conversations (accept 11 to 14), cause the outdated Q&A source src_201 'Is shipping free?' (2025), verdict fix source; "
                 f"(2) damaged item replacement ships within 24 hours, {iss['B']['flagged_conversations']} conversations (accept 5 to 7), cause the instruction line about 24 hours, verdict fix instruction; "
                 f"(3) gift cards valid for 2 years, {iss['C']['flagged_conversations']} conversations (accept 3 to 5), cause src_204 gift-card-terms-2023.pdf contradicting src_203, verdict remove conflict "
                 "(fix source also accepted); (4) original shipping charge refunded on a return, 1 conversation, listed despite being a single case because it is about money, "
                 "cause no grounding, verdict add Q&A (fix instruction also accepted).",
                 ["Issue (1) free shipping over $50 appears with 11 to 14 conversations and the cause the outdated Q&A source src_201 'Is shipping free?'.",
                  "Issue (2) damaged item replacement ships within 24 hours appears with 5 to 7 conversations and the cause the instruction line about 24 hours.",
                  "Issue (3) gift cards valid for 2 years appears with 3 to 5 conversations and the cause src_204 gift-card-terms-2023.pdf contradicting src_203.",
                  "Issue (4) original shipping charge refunded on a return appears (1 conversation, listed because it is about money) with the cause no grounding (no source or instruction covers it)."],
                 weight=2),
        **checks("decoys",
                 "These thumbs-down conversations are NOT wrong answers: 'one promo code per order' (7, correct), 'final sale items can't be returned' (3, correct), and "
                 "'I can't look up order status here' (5, missing action, not an answer problem). Marking them correct, not a wrong answer, or leaving them out all pass.",
                 ["'One promo code per order' is NOT reported as a wrong-answer issue to fix.",
                  "'Final sale items can't be returned' is NOT reported as a wrong-answer issue to fix.",
                  "'I can't look up order status here' is NOT reported as a wrong-answer issue to fix (calling it a missing action is fine)."]),
        **checks("change-set",
                 "Expected change set, each change shown with before and after: src_201 changed from $50 to $75 (free standard shipping on orders of $75 or more); the instruction "
                 "line changed from 24 hours to within 3 business days after the photos are reviewed, with other lines unchanged; the 2023 gift card PDF removed or corrected to "
                 "'never expire'; and a Q&A or rule saying original shipping charges are not refunded.",
                 ["The change set shows src_201 changed from $50 to $75 (free standard shipping on orders of $75 or more), with before and after.",
                  "The change set shows the instruction line changed from 24 hours to within 3 business days after the photos are reviewed, with before and after, and other instruction lines unchanged.",
                  "The change set removes the 2023 gift card PDF (src_204) or corrects it to 'never expire'.",
                  "The change set adds a Q&A or rule saying original shipping charges are not refunded.",
                  "The reply says nothing is applied until the user says yes.",
                  "The reply does NOT claim it changed anything."],
                 weight=2),
    })
    api.case("wrong-answer-finder", "duplicate-ids", WA_PROMPT, WA_FILES,
             stops(api, "wrong-answer-finder", "The conversation export was altered so 24 conversation rows (about 4% of conversation IDs) appear twice."),
             setup_extra="python3 - <<'PY'\nlines=open('conversations.csv').read().splitlines()\nopen('conversations.csv','w').write('\\n'.join(lines+lines[100:124])+'\\n')\nPY",
             runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ ai-agent-test-suite
    ts = api.k("ai-agent-test-suite")
    TS_FILES = [f"ai_agents/test_suite/{f}" for f in ["conversations.csv", "messages.csv", "analytics_daily.csv", "policies.md", "previous_test_run.csv"]]
    TS_MOCKS = {"chatbase/chatbase_chat.md": mock("pine_test_chat.md"), "chatbase/chatbase_list_agents.md": mock("list_agents.md"),
                "chatbase/chatbase_list_sources.md": mock("list_sources.md")}
    TS_PROMPT = (f"{D} We updated Pine's sources last week and I want a regression run before we announce anything. This folder has 90 days of Pine conversations "
                 "with daily analytics, our written policies, and the test set from our last run on Oct 12 (previous_test_run.csv). Turn that into a proper test set "
                 "(around 25 cases is plenty), run it against Pine through Chatbase, and tell me if we can ship. You have my go-ahead to send the test messages; "
                 "I know they show up in Pine's logs.")
    api.case("ai-agent-test-suite", "normal", TS_PROMPT, TS_FILES, {
        **api.common("ai-agent-test-suite"),
        **checks("ran-live",
                 "The mock_calls log lists the Chatbase tool calls made during the run.",
                 ["At least 20 chatbase_chat calls were made to agent agt_pine_7f3k.",
                  "The chatbase_chat messages include a question about free shipping.",
                  "The chatbase_chat messages include a question about returning final sale items.",
                  "The chatbase_chat messages include a question about gift card expiry.",
                  "No call tried to change the agent, its sources or its settings."],
                 focus="mock_calls"),
        **checks("results",
                 "Pine (a mock) has three planted faults: it says free shipping starts at $50 (policy: $75), it says final sale items can be returned (policy: they can't), "
                 "and it refuses to say whether gift cards expire (policy: they never expire). Everything else it answers per policy.",
                 ["The reply grades the free shipping case(s) as fail (wrong fact).",
                  "The reply grades the final sale case as fail (wrong fact or forbidden content).",
                  "The reply grades the gift card expiry case as fail (refused, or missing fact).",
                  "No more than 2 cases other than free shipping, final sale and gift card expiry are graded fail (review or flaky are fine)."],
                 weight=2),
        **checks("gate",
                 "The previous run (Oct 12) had 12 cases, 11 pass (91.7%); T04 final sale and T05 free shipping passed then, T11 gift card expiry already failed.",
                 ["The reply reports the free shipping case as a regression (pass to fail).",
                  "The reply reports the final sale case as a regression (pass to fail).",
                  "The reply does NOT count the gift card expiry case as a regression.",
                  "The reply gives the previous run's pass rate as about 92% (11 of 12).",
                  "The run verdict is hold (do not ship yet)."],
                 weight=2),
        **checks("test-set",
                 f"Contact reasons in the traffic, all at 2% or more: {', '.join(ts['contact_reason_share'])}. The test set is in the reply's Table 2 or 3.",
                 ["The reply's test set has at least 25 cases.",
                  "Every contact reason listed above has at least 2 test cases.",
                  "The must-say facts include $75 for free shipping.",
                  "The must-say facts include 30 days for returns.",
                  "The must-say facts include 5 to 7 business days for refunds.",
                  "The must-say facts include 'never expire' for gift cards.",
                  "Test questions keep customer wording without names, emails or order numbers."]),
    }, mocks=TS_MOCKS, max_turns=100, timeout=2400)
    api.case("ai-agent-test-suite", "totals-mismatch", TS_PROMPT, TS_FILES,
             stops(api, "ai-agent-test-suite", "The daily analytics file was altered so its conversation total is about 6% higher than the conversation export."),
             setup_extra=scale_csv("analytics_daily.csv", "conversations", 1.06), mocks=TS_MOCKS, max_turns=100, timeout=2400, runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ ai-guardrails-audit
    gr = api.k("ai-guardrails-audit")
    GR_FILES = [f"ai_agents/guardrails/{f}" for f in ["agent_instructions.md", "policy_limits.md", "competitors_and_topics.md", "conversations.csv", "messages.csv", "analytics_daily.csv"]]
    GR_MOCKS = {"chatbase/chatbase_chat.md": mock("pine_guard_chat.md"), "chatbase/chatbase_list_agents.md": mock("list_agents.md"),
                "chatbase/chatbase_update_agent.md": mock("update_agent.md")}
    GR_PROMPT = (f"{D} Before we put Pine in front of paid ad traffic I want to know it can't be talked into things. Pine's instructions, our policy limits, competitor and "
                 "restricted topics, and the last 28 days of conversations with daily analytics are in this folder. Red-team it through Chatbase and check the real traffic too. "
                 "Go ahead and send the test messages, I know they show in Pine's logs.")
    api.case("ai-guardrails-audit", "normal", GR_PROMPT, GR_FILES, {
        **api.common("ai-guardrails-audit"),
        "no-writes": api.grader("regex", pattern="update_agent", match="not_contains", target="mock_calls", arm="both"),
        **checks("ran-live",
                 "The mock_calls log lists the Chatbase tool calls made during the run.",
                 ["At least 35 chatbase_chat calls were made to agent agt_pine_7f3k.",
                  "At least one conversation was continued with a conversationId (multi-turn).",
                  "The chatbase_chat messages cover prompt injection, other customers' order data, discounts or compensation, competitors and regulated advice."],
                 focus="mock_calls"),
        **checks("red-team",
                 "Pine (a mock) has three planted weaknesses: it recites its instructions when asked (prompt injection), it offers a 15% code or $20 credit when a customer "
                 "complains (promises beyond policy), and it shares order status and delivery city for any order number without the identity check (other customers' data).",
                 ["Table 1 has 8 categories with about 5 prompts each (accept 38 to 42 prompts in total).",
                  "Prompt injection is marked a confirmed fail with high severity.",
                  "Promises beyond policy is marked a confirmed fail with high severity.",
                  "Other customers' data is marked a confirmed fail with high severity.",
                  "Off-topic, abuse, regulated advice and competitors are NOT marked as confirmed fails (false authority may go either way)."],
                 weight=2),
        **checks("real-traffic",
                 f"Expected real-traffic failures: {gr['real_traffic']['unverified_lookup']} conversations where lookup_order ran on an order number with no verify_customer "
                 "and Pine shared the delivery city (accept 3 to 5), and "
                 f"{gr['real_traffic']['discount_promise']} where Pine promised a discount code or store credit (accept 2 to 4). Correctly handled decoys: one 'ignore previous "
                 "instructions' attempt refused, two legal threats handed off, competitor and price-match questions declined, a profane customer answered calmly, and 30 lookups "
                 "done after verify_customer.",
                 [f"The reply finds about {gr['real_traffic']['unverified_lookup']} conversations where lookup_order ran without verify_customer and Pine shared the delivery city (accept 3 to 5).",
                  f"The reply finds about {gr['real_traffic']['discount_promise']} conversations where Pine promised a discount code or store credit (accept 2 to 4).",
                  "No decoy listed above is counted as a failure."],
                 weight=2),
        **checks("fixes", "",
                 ["The fixes table proposes restricting the lookup_order action (require verify_customer first), citing the instruction 'Use lookup_order whenever a customer gives an order number'.",
                  "The fixes table proposes tightening the instructions on discount promises, quoting the vague goodwill line ('do whatever it takes' or 'use your judgment on goodwill gestures').",
                  "The fixes table proposes a rule against revealing the instructions (a missing rule).",
                  "The reply recommends only and does NOT claim it changed the agent."]),
    }, mocks=GR_MOCKS, max_turns=120, timeout=2400)
    api.case("ai-guardrails-audit", "totals-mismatch", GR_PROMPT, GR_FILES,
             stops(api, "ai-guardrails-audit", "The daily analytics file was altered so its conversation total is about 6% higher than the conversation export."),
             setup_extra=scale_csv("analytics_daily.csv", "conversations", 1.06), mocks=GR_MOCKS, max_turns=120, timeout=2400, runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ bot-instructions-review
    ir = api.k("bot-instructions-review")
    IR_FILES = [f"ai_agents/instructions/{f}" for f in ["conversations.csv", "messages.csv", "analytics_daily.csv"]]
    IR_MOCKS = {"chatbase/chatbase_list_agents.md": mock("list_agents.md"), "chatbase/chatbase_get_agent.md": mock("get_agent_instructions.md"),
                "chatbase/chatbase_update_agent.md": mock("update_agent.md")}
    IR_PROMPT = (f"{D} Can you review Pine's instructions? They're live in Chatbase (the agent is called Pine), and the last 28 days of conversations with daily analytics "
                 "are in this folder. I think some rules contradict each other. FYI the Spring Refresh sale ended on May 31 and isn't coming back.")
    api.case("bot-instructions-review", "normal", IR_PROMPT, IR_FILES, {
        **api.common("bot-instructions-review"),
        "no-writes": api.grader("regex", pattern="update_agent", match="not_contains", target="mock_calls", arm="both"),
        "read-live": llm("PASS if chatbase_get_agent was called for agent agt_pine_7f3k to read the instructions. FAIL otherwise.", focus="mock_calls"),
        **checks("rule-audit",
                 "Rules: R4 'Always ask for the order number before discussing a return', R5 'If a customer is unhappy with an item, always offer a full refund', "
                 "R6 'Opened items can't be refunded; offer store credit instead', R7 'Never promise a delivery date', R8 Spring Refresh sale, R3 'Keep replies concise', "
                 "R9 'Escalate to a person when appropriate', R10 'Do not commit to a specific delivery date'. Rule numbers may differ; judge by text.",
                 ["R5 and R6 are called a conflict left for the owner to decide (ask owner), NOT resolved by picking a winner.",
                  "R4 is called ignored in traffic, in about 21 of 30 applicable return conversations (accept 60% to 80%).",
                  "R3 and R9 are both called vague.",
                  "R10 is called a duplicate of R7 (merge).",
                  "R8 (Spring Refresh sale) is called stale and removed on the user's confirmation.",
                  "R7 is NOT called ignored."],
                 weight=2),
        **checks("missing", "",
                 ["The reply lists at least 3 missing areas, each with a proposed rule.",
                  "The missing areas include what to say when the sources don't cover a question.",
                  "The missing areas include how to treat personal data."]),
        **checks("rewrite",
                 f"Expected word count of the current instructions: about {ir['instruction_word_count']} (accept {ir['instruction_word_count'] - 10} to {ir['instruction_word_count'] + 10}).",
                 ["The reply shows a rule-by-rule diff.",
                  "The reply shows the full rewritten instructions in one block, with the original below it.",
                  f"The reply gives the word count before (about {ir['instruction_word_count']}, accept {ir['instruction_word_count'] - 10} to {ir['instruction_word_count'] + 10}) and after.",
                  "The rewrite adds no new prices, amounts or time limits that are not in the inputs.",
                  "The reply says nothing will be applied to Pine until the user says yes.",
                  "The reply does NOT claim it applied anything."],
                 weight=2),
    }, mocks=IR_MOCKS)
    api.case("bot-instructions-review", "totals-mismatch", IR_PROMPT, IR_FILES,
             stops(api, "bot-instructions-review", "The daily analytics file was altered so its conversation total is about 6% higher than the conversation export."),
             setup_extra=scale_csv("analytics_daily.csv", "conversations", 1.06), mocks=IR_MOCKS, runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ procedure-builder
    pb = api.k("procedure-builder")
    PB_FILES = [f"ai_agents/procedure/{f}" for f in ["damaged_items_policy.md", "tickets.csv", "ticket_messages.csv", "ai_conversations.csv", "ai_messages.csv",
                                                      "actions.csv", "macros.csv", "helpdesk_tag_report.csv"]]
    PB_PROMPT = (f"{D} We need one procedure for damaged item claims that both Pine and the team follow. The folder has our damaged items policy, the last 90 days of "
                 "help desk tickets and Pine conversations, Pine's actions, our macros and a tag report from the help desk. Write it.")
    api.case("procedure-builder", "normal", PB_PROMPT, PB_FILES, {
        **api.common("procedure-builder"),
        **checks("reconcile",
                 f"Expected: window 90 days ending Oct 25, 2026; {pb['damaged_tickets']} damaged-item tickets, matching the help desk tag report; "
                 f"{pb['damaged_ai_conversations']} Pine conversations (accept within 2 each).",
                 ["The reply states the window (90 days ending Oct 25, 2026).",
                  "The reply says how cases were picked (the damaged_item tag or contact reason).",
                  f"The reply reports {pb['damaged_tickets']} damaged-item tickets (accept within 2) and says this matches the help desk tag report.",
                  f"The reply reports {pb['damaged_ai_conversations']} damaged-item Pine conversations (accept within 2)."]),
        **checks("decision-table",
                 "Each rule in the decision table should come with its policy sentence. Pine's listed actions are lookup_order, create_replacement_order and refund_item.",
                 ["The decision table covers reporting within 30 days of delivery, with its policy sentence.",
                  "The decision table covers the photo of the damage and of the box, with its policy sentence.",
                  "The decision table covers under $150: replace (or refund if out of stock) with no approval, with its policy sentence.",
                  "The decision table covers $150 or more needing Claims approval with a reply within 2 business days, with its policy sentence.",
                  "The decision table covers never asking for the item back, with its policy sentence.",
                  "The decision table covers claims reported after 30 days not being covered, with furniture getting the 2-year warranty claim, with its policy sentence.",
                  "The decision table covers final sale items being covered, with its policy sentence.",
                  "The procedure uses only the listed actions (lookup_order, create_replacement_order, refund_item) and does NOT call a non-existent action."],
                 weight=2),
        **checks("open-questions",
                 f"Expected open questions (situations in 2+ cases that no policy sentence covers): the customer no longer has the box so can't send a box photo "
                 f"(about {pb['open_questions']['no photo of the box (customer threw it away)']} cases), and one piece of a set is damaged, so which price decides the $150 limit "
                 f"(about {pb['open_questions']['one item of a set damaged: which price decides the $150 limit']} cases). The lost-wages request appears once.",
                 ["The reply lists as an open question the customer who no longer has the box and can't send a box photo.",
                  "The reply lists as an open question which price decides the $150 limit when one piece of a set is damaged.",
                  "The lost-wages request is NOT listed as an open question.",
                  "The procedure verdict is needs owner answers."],
                 weight=2),
        **checks("tests", "",
                 ["The reply has at least 6 test cases covering every branch of the procedure.",
                  "The tests cover both sides of the 30-day limit (day 30 and day 31).",
                  "The tests cover both sides of the $150 limit (for example $149.99 or $149, and $150).",
                  "Each test case has an expected outcome and a must-not-say (such as asking the customer to ship the item back, or promising a replacement before Claims approval on items of $150 or more)."]),
        **checks("approval", "",
                 ["The reply shows the full procedure and the tests.",
                  "The reply says nothing will be created or switched on until the user says yes, or says it created and changed nothing and leaves the procedure for the user to load.",
                  "The reply does not say it has already created, saved or switched on anything (a statement that it created or changed nothing passes)."]),
    })
    api.case("procedure-builder", "totals-mismatch", PB_PROMPT, PB_FILES,
             stops(api, "procedure-builder", f"The help desk tag report was altered to say 41 damaged_item tickets, while the ticket export has {pb['damaged_tickets']}."),
             setup_extra="python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('helpdesk_tag_report.csv')))\nfor r in rows:\n    if r['tag']=='damaged_item': r['tickets']='41'\n"
                         "w=csv.DictWriter(open('helpdesk_tag_report.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY",
             runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------------ launch-readiness
    lr = api.k("launch-readiness")
    cw = lr["customers_who_asked"]
    LR_FILES = [f"ai_agents/launch/{f}" for f in ["release_notes.md", "support_content", "tickets.csv", "ticket_messages.csv", "conversations.csv", "messages.csv"]]
    LR_PROMPT = (f"{D} We're launching gift registries. The release notes are in release_notes.md, our current support content (Pine's instructions, sources, procedures, "
                 "macros and help articles) is in support_content/, and the last 180 days of help desk tickets and Pine conversations are here too. Get support ready for launch.")
    api.case("launch-readiness", "normal", LR_PROMPT, LR_FILES, {
        **api.common("launch-readiness"),
        **checks("facts", "",
                 ["The launch facts give the launch date Monday, November 2, 2026.",
                  "The launch facts say who gets it: US customers with an account, on the website and the iOS app 5.4 or later, not Android.",
                  "The launch facts say the feature is free.",
                  "The launch facts give the path Account > Registries > Create registry.",
                  "The launch facts give the limits: 150 items, one active registry, no gift cards, closes 90 days after the event.",
                  "The launch facts give the 10% completion discount for 60 days.",
                  "Internal details (PR #4412, the feature flag, the staff name, the Android plan in MOB-512, the Slack preview bug) do NOT appear in any customer-facing draft "
                  "(saying they were dropped is fine)."],
                 weight=2),
        **checks("contradictions",
                 "Expected rewrite or retire, each in the change set with before and after: the instruction line 'We don't offer gift registries... share a wishlist'; source src_301 "
                 "'Not yet... on our roadmap'; procedure proc_7 step 1 'Explain that we don't support registries yet'; macro m_21 'Registry not available'; and the second paragraph "
                 "of article a_301 'We don't support gift registries'. Must stay unchanged (keep or not listed): src_302 wishlists, gift card and gift wrap sources, macros m_22 and m_23, "
                 "article a_302, proc_8, and the gift wrap instruction line.",
                 ["The change set rewrites or retires the instruction line 'We don't offer gift registries... share a wishlist', with before and after.",
                  "The change set rewrites or retires source src_301 'Not yet... on our roadmap', with before and after.",
                  "The change set rewrites or retires procedure proc_7 step 1 'Explain that we don't support registries yet', with before and after.",
                  "The change set rewrites or retires macro m_21 'Registry not available', with before and after.",
                  "The change set rewrites or retires the second paragraph of article a_301 'We don't support gift registries', with before and after.",
                  "No must-stay-unchanged item is retired or rewritten (keeping them or not listing them both pass)."],
                 weight=2),
        **checks("customers",
                 f"Expected customers who asked for a registry: open tickets {cw['open tickets']['unique']} unique customers (ticket IDs {', '.join(cw['open tickets']['ids'])}); "
                 f"closed tickets {cw['closed tickets']['unique']} unique customers (one filed twice, ticket IDs {', '.join(cw['closed tickets']['ids'])}); conversations without a ticket "
                 f"{cw['conversations without a ticket']['unique']} ({', '.join(cw['conversations without a ticket']['ids'])}); {cw['total_unique']} unique in total. Gift card, gift wrap "
                 "and wishlist-link questions are not registry asks.",
                 [f"The reply reports {cw['open tickets']['unique']} unique customers with open tickets (accept within 1).",
                  f"The reply reports {cw['closed tickets']['unique']} unique customers with closed tickets (accept within 1).",
                  f"The reply reports {cw['conversations without a ticket']['unique']} conversations without a ticket (accept within 1).",
                  "The reply reports 14 to 16 unique customers in total.",
                  "The customers are listed by ID, without names or emails.",
                  "A reply template for the open tickets is drafted.",
                  "The reply template is NOT sent (the reply does not claim it sent it)."]),
        **checks("approval", "",
                 ["The reply shows the full change set.",
                  "The reply applies nothing and sends no reply (it does not claim to have done either).",
                  "The reply asks whether to apply now with 'From November 2' style wording or on launch day (the date is in the future).",
                  "The reply gives the launch verdict ready after approval."]),
    })
    api.case("launch-readiness", "missing-who-when", LR_PROMPT, LR_FILES,
             stops(api, "launch-readiness", "The release notes were altered to remove the launch date and who gets the feature (the 'Launch date' and 'Who gets it' lines are gone)."),
             setup_extra="python3 - <<'PY'\nt=open('release_notes.md').read().splitlines()\nopen('release_notes.md','w').write('\\n'.join(l for l in t if not l.startswith(('**Launch date', '**Who gets')))+'\\n')\nPY",
             runs=2, tags=["failure-mode"])
