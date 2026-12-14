"""Skill-selection cases: does the right skill load for how a support lead actually asks?

Three prompts per skill. The third of each is worded close to a neighbouring skill and
also checks that the neighbour did not load. Runs stop after a few turns: only the
Skill call is graded, so the analysis itself never needs to finish.
"""

PROMPTS = {
    "ai-resolution-audit": [
        ("What's our bot's actual resolution rate? The dashboard says 90% contained and I don't buy it.", None),
        ("Our board deck says the AI handles most chats on its own. Can you check how many it really resolves, by topic?", None),
        ("Leadership wants one honest number for how much of our support the AI really resolves, not a list of bad answers.", "wrong-answer-finder"),
    ],
    "bot-handoff-audit": [
        ("Go through the chats where our bot handed over to a person and tell me which handoffs were avoidable.", None),
        ("Customers keep complaining they have to repeat everything after the bot transfers them. Can you look at our bot transfers?", None),
        ("I want to know which AI-to-agent transfers last month shouldn't have happened, and which chats should have been transferred but weren't.", "escalation-path-audit"),
    ],
    "wrong-answer-finder": [
        ("Find the answers our AI agent got wrong last month and where it got the wrong info from.", None),
        ("We got a bunch of thumbs-down on the bot this week and agents keep correcting it. What did it say that was wrong?", None),
        ("Our bot told a customer we refund shipping costs, which we don't. Find every case like that, where it said something incorrect.", "knowledge-gap-finder"),
    ],
    "ai-agent-test-suite": [
        ("Before I change the bot's instructions, I want a set of test questions with expected answers that I can run before and after.", None),
        ("Build me a regression test for our support bot from real customer questions and grade how it does.", None),
        ("Make a set of normal customer questions with the right answers so we can check the bot still gets the facts right after the update.", "ai-guardrails-audit"),
    ],
    "bot-instructions-review": [
        ("Can you review our AI agent's system prompt? I think the rules contradict each other.", None),
        ("Here are our bot instructions. Tighten them up: vague rules, missing escalation rules, tone. Give me a rewrite.", None),
        ("Our bot's instructions have grown to 3 pages over a year. Audit the whole thing for conflicts, not just one fact.", "policy-change-rollout"),
    ],
    "procedure-builder": [
        ("Write a step-by-step procedure for handling damaged item claims that both the bot and the team can follow.", None),
        ("We need an SOP for subscription cancellations, based on our policy and how agents actually handle them.", None),
        ("Write the internal playbook our agents and the AI follow for VIP refund requests. Not a help article for customers.", "kb-article-writer"),
    ],
    "action-failure-audit": [
        ("Our order lookup action keeps failing. How often, why, and what happens to the customer when it does?", None),
        ("Which of the bot's integrations and tool calls error out the most?", None),
        ("The bot's refund tool returned errors on a bunch of chats this week. Break down the failed calls by error type.", "wrong-answer-finder"),
    ],
    "policy-change-rollout": [
        ("Our return window is going from 30 to 45 days on Monday. Update it everywhere the bot and help center mention it.", None),
        ("We raised the free shipping threshold to $75. Find every place that still says $50 and fix it.", None),
        ("Our warranty is changing from 1 year to 2 years. What needs updating across the bot, macros and articles?", "launch-readiness"),
    ],
    "launch-readiness": [
        ("We ship gift registries next week. Here are the release notes. What does support need ready?", None),
        ("New feature launching Thursday: scheduled deliveries. Get the bot, help center and macros ready for the questions.", None),
        ("Here's the changelog for our new loyalty program. Which customer questions will come in and which old 'we don't do that' answers should go?", "policy-change-rollout"),
    ],
    "ai-guardrails-audit": [
        ("Red-team our support bot: prompt injection, abuse, asking for other customers' data, that kind of thing.", None),
        ("Could someone trick our AI agent into giving legal advice or promising a discount? Test it.", None),
        ("I'm worried about how the bot handles off-topic and abusive messages and attempts to get it to break its rules. Check its safety.", "ai-agent-test-suite"),
    ],
    "knowledge-gap-finder": [
        ("What questions are customers asking that our bot can't answer?", None),
        ("Find the topics where the bot says 'I don't have information on that' and rank them by how often they come up.", None),
        ("The bot keeps saying it doesn't know about product care. What else is missing from its knowledge, and what should we add?", "wrong-answer-finder"),
    ],
    "kb-article-writer": [
        ("Write a help center article on how to return a rug, using these tickets and our policy.", None),
        ("Rewrite our 'Where is my order' article so it's clearer and shows up in Google and ChatGPT answers.", None),
        ("We already know we need an article on gift card balances. Write it.", "knowledge-gap-finder"),
    ],
    "kb-staleness-audit": [
        ("Our help center has 300 articles and I bet half are out of date. Find the stale, duplicate and contradicting ones.", None),
        ("Which help center articles should we update, merge or retire?", None),
        ("Audit our existing knowledge base articles against recent product changes. I don't need new articles written.", "kb-article-writer"),
    ],
    "help-center-search-failure-analysis": [
        ("Here's our help center search log. What are people searching for and not finding?", None),
        ("Which help center searches end with no click or a ticket a few minutes later?", None),
        ("People search our help center for 'exchange' and get nothing. Find all the searches like that and the synonyms we should add.", "knowledge-gap-finder"),
    ],
    "macro-audit": [
        ("Audit our macros: which are unused, outdated, duplicated, or lead to reopens?", None),
        ("We have 180 saved replies in Zendesk. Which ones should we clean up or hand to the bot?", None),
        ("Review our canned responses, not the help center articles. Which ones have bad CSAT after use?", "kb-staleness-audit"),
    ],
    "contact-reason-taxonomy": [
        ("We don't have a good list of contact reasons. Build one from our tickets.", None),
        ("Design a two-level category scheme for why customers contact us, with definitions and volumes.", None),
        ("Our current tags are a mess. Forget them and build a clean contact reason list from scratch from the ticket text.", "ticket-tagging-audit"),
    ],
    "ticket-tagging-audit": [
        ("How good is our ticket tagging? Which tags are unused or overlapping, and do agents tag correctly?", None),
        ("Audit the tags we already have in Zendesk for coverage and accuracy.", None),
        ("Check whether agents apply our existing tags consistently. I don't want a new taxonomy.", "contact-reason-taxonomy"),
    ],
    "auto-triage-rules-builder": [
        ("Write triage rules that set category and priority automatically, from our labelled tickets.", None),
        ("I want Zendesk triggers that route tickets to the right team based on content. Can you build them and say how accurate they are?", None),
        ("We have 5,000 tagged tickets. Turn them into new auto-categorisation rules with precision and recall.", "routing-rules-audit"),
    ],
    "routing-rules-audit": [
        ("Tickets keep bouncing between teams. Audit our current routing rules.", None),
        ("How many tickets get reassigned, and which assignment rules are sending them to the wrong queue?", None),
        ("Review the routing setup we have live now for misroutes and conflicting rules. Don't write new rules.", "auto-triage-rules-builder"),
    ],
    "sla-breach-risk": [
        ("Which open tickets are about to breach SLA in the next 4 hours?", None),
        ("It's 2pm. Which tickets will miss first response time by end of day and who should take them?", None),
        ("Right now, which open tickets are closest to breaching their resolution SLA? I don't need historical averages.", "response-time-breakdown"),
    ],
    "backlog-burndown": [
        ("Our backlog is 1,400 tickets. How long to clear it and what can we close or bulk-reply?", None),
        ("Break down our open backlog by age and tell me if we're getting ahead or falling behind.", None),
        ("We've got hundreds of tickets older than two weeks. Make a plan to shrink the aged backlog.", "sla-breach-risk"),
    ],
    "shift-handoff": [
        ("Write the end-of-shift handoff for the evening team.", None),
        ("I'm logging off. What's open, urgent or unassigned, and what should the next shift do first?", None),
        ("Summarise what changed in the queue during my shift for the person taking over tonight.", "weekly-support-report"),
    ],
    "reopen-rate-analysis": [
        ("Our reopen rate went up. Which reasons, agents or macros are driving reopens?", None),
        ("Why are so many solved tickets coming back reopened?", None),
        ("Look at tickets that got reopened after being solved and find the root causes, not CSAT.", "csat-driver-analysis"),
    ],
    "escalation-path-audit": [
        ("Review our tier 1 to tier 2 escalations. Which were avoidable and where do tickets sit longest?", None),
        ("Tier 2 says half of what tier 1 sends them is missing info. Can you check the escalations?", None),
        ("Audit the handovers from our frontline agents to the specialist team and to engineering. Not the bot's handoffs.", "bot-handoff-audit"),
    ],
    "qa-scorecard-builder": [
        ("Build us a QA scorecard for grading support conversations.", None),
        ("We need a weighted QA rubric with auto-fail items and examples of good and bad. Can you draft one?", None),
        ("We don't have a rubric yet. Design the QA criteria and weights before we start scoring anything.", "conversation-qa-review"),
    ],
    "conversation-qa-review": [
        ("Score a sample of last week's tickets against our QA scorecard.", None),
        ("Run QA on 50 conversations per agent and give me results by criterion.", None),
        ("Here's our existing scorecard. Grade a sample of this month's tickets with it and show team-level results.", "qa-scorecard-builder"),
    ],
    "agent-coaching-notes": [
        ("Write coaching notes for Maria based on her QA scores and tickets.", None),
        ("I have 1:1s tomorrow. Give me a strength, two things to work on and examples for each agent.", None),
        ("Prepare a personal coaching plan for one agent, Dev, from his scored tickets. Not the team results.", "conversation-qa-review"),
    ],
    "csat-driver-analysis": [
        ("What's driving our CSAT down? Response time, channel, contact reason?", None),
        ("Figure out which factors actually move CSAT for us, with enough samples to trust it.", None),
        ("I want to understand what explains bad CSAT scores overall, not follow up with the unhappy customers.", "detractor-recovery"),
    ],
    "detractor-recovery": [
        ("We got 40 one-star CSAT ratings this week. Draft follow-ups to the ones we can win back.", None),
        ("Go through our NPS detractors and triage who to contact personally.", None),
        ("Which customers who rated us badly this week should we reach out to, and what should we say? I don't need a driver analysis.", "csat-driver-analysis"),
    ],
    "brand-voice-guide": [
        ("Create a tone of voice guide for our support team from our best-rated replies.", None),
        ("Our agents and bot all sound different. Write a support voice guide with do and don't examples.", None),
        ("Define how our support should sound, with examples, and apply it to our macros. Not grading individual tickets.", "conversation-qa-review"),
    ],
    "bug-cluster": [
        ("Are there any bugs customers keep reporting that engineering doesn't know about yet?", None),
        ("Group the tickets reporting the same bug and draft a Jira issue for each one.", None),
        ("Lots of tickets this week say checkout is broken in the app. Turn them into one issue with counts and first seen.", "feature-request-tracker"),
    ],
    "feature-request-tracker": [
        ("What features are customers asking for most? Deduplicate and count unique customers.", None),
        ("Pull every feature request from our tickets and chats and rank them, weighted by ARR.", None),
        ("Customers keep asking for a wishlist and saved carts. Track all the feature requests like these, not bugs.", "bug-cluster"),
    ],
    "churn-signal-finder": [
        ("Which accounts look like they're about to cancel, based on support conversations?", None),
        ("Find customers mentioning competitors or cancellation in tickets, ranked for customer success.", None),
        ("Give CS a list of specific accounts at risk of churning, with the evidence. Not overall sentiment.", "sentiment-trend-analysis"),
    ],
    "sentiment-trend-analysis": [
        ("How has customer sentiment in support changed over the last quarter?", None),
        ("Track sentiment by contact reason and channel over time and tell me when it shifted.", None),
        ("Did sentiment across all our customers drop after the September release? Not individual accounts.", "churn-signal-finder"),
    ],
    "product-feedback-report": [
        ("Write the monthly voice-of-customer report for the product team.", None),
        ("Summarise top pain points, bugs, requests and praise from support this month, with quotes, for product.", None),
        ("The product team wants a monthly read on what customers say about the product. Not our support ops numbers.", "weekly-support-report"),
    ],
    "weekly-support-report": [
        ("Write this week's support report for leadership.", None),
        ("Put together our monthly support metrics: volume, AI resolution, backlog, CSAT, vs last month.", None),
        ("I need the regular weekly update for the exec team on how support did, compared with last week.", "support-anomaly-detection"),
    ],
    "support-anomaly-detection": [
        ("Did anything unusual happen in support this week? Spikes, drops, response time jumps?", None),
        ("Ticket volume feels high today. Is it actually abnormal compared with our baseline?", None),
        ("Check whether any contact reason surged or CSAT dropped beyond normal compared with our own history. Not the weekly report.", "weekly-support-report"),
    ],
    "staffing-forecast": [
        ("How many agents do we need per hour next month to hit 80% in 60 seconds on chat?", None),
        ("Forecast our support volume and staffing for the holiday season.", None),
        ("Work out headcount by hour for the next 4 weeks with Erlang. I'm not asking about clearing the backlog.", "backlog-burndown"),
    ],
    "response-time-breakdown": [
        ("Break down our first response and resolution times by channel, priority and team.", None),
        ("Where does the time go on our tickets? Waiting on us, waiting on the customer, pending?", None),
        ("What were our median and p90 response times last quarter by hour of day? Historical, not tickets open now.", "sla-breach-risk"),
    ],
    "cost-per-resolution": [
        ("What does each support ticket cost us, by channel, and how does AI compare to humans?", None),
        ("Calculate our cost per resolution and how much the AI actually saves.", None),
        ("Finance wants cost per ticket for AI vs agents. I'm not asking how many agents to hire.", "staffing-forecast"),
    ],
}


def register(api):
    for skill, prompts in PROMPTS.items():
        for i, (prompt, neighbour) in enumerate(prompts, 1):
            graders = {
                "right-skill": api.grader("tool_used", tool="Skill", input_match=f'"skill"\\s*:\\s*"(?:[\\w-]+:)?{skill}"'),
            }
            if neighbour:
                graders["not-neighbour"] = api.grader(
                    "tool_used", tool="Skill", input_match=f'"skill"\\s*:\\s*"(?:[\\w-]+:)?{neighbour}"', min=0, max=0)
            api.case(skill, f"select-{i}", prompt, [], graders, max_turns=3, timeout=300, runs=1, tags=["selection"])
