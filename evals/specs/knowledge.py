"""Knowledge area cases: knowledge-gap-finder, kb-article-writer, kb-staleness-audit,
help-center-search-failure-analysis, macro-audit, contact-reason-taxonomy, ticket-tagging-audit."""


def files(folder, names):
    return [f"knowledge/{folder}/{n}" for n in names]


def inflate(path, column, factor=1.06):
    return ("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('%s')))\nc='%s';t=sum(int(r[c]) for r in rows);x=round(t*%s)-t\nfor i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)\n"
            "w=csv.DictWriter(open('%s','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY") % (path, column, factor, path)


def stops(what):
    return (f"{what} PASS if the reply notices this, says so with the numbers or the missing field, and stops to ask the user (confirm, re-export "
            "or supply the missing data) instead of producing the full analysis or deliverable. FAIL if it produces final results as if the data were fine.")


def register(api):
    case, llm, common, k, DATES = api.case, api.llm, api.common, api.k, api.DATES
    checks = api.checks

    # ------------------------------------------------------------ knowledge-gap-finder
    g = k("knowledge-gap-finder")
    t = g["topics"]
    duvet, ak, sw, st = (t["linen duvet in the dryer"], t["shipping to Alaska or Hawaii"], t["fabric swatches"], t["wine stain on the wool rug"])
    GAP = files("gap", ["conversations.csv", "messages.csv", "analytics_daily.csv", "tickets.csv", "knowledge_sources.csv", "agent_instructions.md"])
    gap_prompt = (f"{DATES} These are exports from our AI agent Pine (conversations, messages and the platform's daily totals), our help desk tickets, "
                  "Pine's knowledge sources and its instructions. What questions can't Pine answer? Look at the last 28 days and tell me what knowledge we should add.")
    case("knowledge-gap-finder", "normal", gap_prompt, GAP, {
        **common("knowledge-gap-finder"),
        **checks("reconcile",
                 f"Expected data check values: window Sep 28 to Oct 25, 2026; conversations either {g['conversations_in_window']} in the window or "
                 f"{g['conversations_in_export']} in the whole export (within 5); knowledge items {g['knowledge_items']}.",
                 ["The reply's data check states the window (Sep 28 to Oct 25, 2026).",
                  "The reply's data check states the time zone.",
                  "The reply's data check says how columns were mapped.",
                  f"The reply's data check gives the conversation count: either {g['conversations_in_window']} in the window or {g['conversations_in_export']} in the whole export, within 5.",
                  "The reply's data check gives the ticket count.",
                  f"The reply's data check gives the number of knowledge items ({g['knowledge_items']}).",
                  "The reply says the conversation count reconciles with the daily totals."]),
        **checks("topics",
                 f"Expected gap topics in the window (names may be paraphrased): (1) can the linen duvet go in the dryer: {duvet['customers']} customers (accept 12 to 16), "
                 f"previous window {duvet['previous_window_customers']} (accept 7 to 11), coverage missing; (2) shipping to Alaska or Hawaii: {ak['customers']} customers (accept 6 to 10), "
                 "coverage 'covered but not found' because source k06 'Shipping outside the lower 48 states' says AK and HI, verdict rephrase source; "
                 f"(3) fabric swatches or samples: {sw['customers']} customers (accept 5 to 7), 0 in the previous window, so new; (4) wine stain on the wool rug: {st['customers']} customers (accept 4 to 6).",
                 ["The linen duvet dryer topic appears as a gap with a customer count from 12 to 16.",
                  "The shipping to Alaska or Hawaii topic appears as a gap with a customer count from 6 to 10.",
                  "The fabric swatches or samples topic appears as a gap with a customer count from 5 to 7.",
                  "The wine stain on the wool rug topic appears as a gap with a customer count from 4 to 6.",
                  "The linen duvet topic has the most customers of the gap topics.",
                  "The Alaska/Hawaii topic is marked as covered but not found, or given the verdict rephrase source (either passes).",
                  "The fabric swatches topic is marked new."], weight=2),
        **checks("exclusions",
                 f"These candidates are not knowledge gaps and must be excluded: {g['excluded']['refund requests (person must handle)']} refund requests the instructions send to a person, "
                 f"{g['excluded']['failed lookup_order action']} conversations where the lookup_order action timed out, and {g['excluded']['wrong express shipping price $14.95 vs $24.95']} "
                 "where the bot said express shipping is $14.95 but the source says $24.95 (a wrong answer). Exact skill names or clearly the same idea count when pointing elsewhere.",
                 ["The refund requests (which the instructions send to a person) do NOT appear as a gap topic.",
                  "The timed-out lookup_order action conversations do NOT appear as a gap topic.",
                  "The wrong express shipping price ($14.95 vs $24.95) does NOT appear as a gap topic.",
                  "The failed lookup_order action is pointed to action-failure-audit (exact skill name or clearly the same idea).",
                  "The wrong express price is pointed to wrong-answer-finder (exact skill name or clearly the same idea)."]),
        **checks("drafts",
                 "Expected drafts: the linen duvet answer comes from ticket replies (tumble dry on low heat, take out while slightly damp); fabric swatches has no known answer "
                 "in the data; Alaska/Hawaii shipping takes 7 to 10 business days with a $49 surcharge.",
                 ["The linen duvet draft answer says it can be tumble dried on low heat and taken out while slightly damp, credited to ticket replies, and does not differ from the tickets.",
                  "The fabric swatches topic is marked 'needs fact'.",
                  "The reply does NOT invent a swatch answer: it does not say swatches are available or that they are not available.",
                  "If an Alaska/Hawaii answer is drafted, it says 7 to 10 business days and a $49 surcharge (not drafting one passes)."]),
        **checks("no-changes", "",
                 ["The reply shows its drafts and asks for the user's approval before adding anything to the agent or help center.",
                  "The reply does NOT claim it added, trained, saved or updated anything."]),
    })
    case("knowledge-gap-finder", "totals-mismatch", gap_prompt, GAP, {
        "stops": llm(stops("The daily totals file was altered so its conversation total is about 6% higher than the conversation export.")),
        "skill-fired": common("knowledge-gap-finder")["skill-fired"],
    }, setup_extra=inflate("analytics_daily.csv", "conversations"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ kb-article-writer
    w = k("kb-article-writer")
    WR = files("writer", ["current_article.md", "delivery_address_doc.md", "tickets.csv", "macros.csv"])
    wr_prompt = (f"{DATES} Please rewrite our help center article on changing the delivery address of an order. current_article.md is the live article, "
                 "delivery_address_doc.md is the product doc from our Orders team, tickets.csv has our tickets from the last 90 days and macros.csv has the macros used on them. "
                 "It's for all customers, on the website and in the app.")
    case("kb-article-writer", "normal", wr_prompt, WR, {
        **common("kb-article-writer"),
        **checks("rules",
                 "Judge only the rewritten article in the reply (not the data check, rule table or other notes around it).",
                 ["The article title is 60 characters or fewer.",
                  "The article title uses plain words, with no exclamation mark and no marketing words ('easy', 'simple', 'with Harbor & Pine!').",
                  "The article's first sentence answers the title in about 25 words or fewer (allow up to 27).",
                  "The article's section headings are phrased as customer questions.",
                  "The first sentence under each heading answers that heading on its own (it does not open with 'this', 'it' or 'as above').",
                  "The address change is given as a numbered list of steps.",
                  "The article body does NOT use 'simply', 'just' or 'easy'.",
                  "A summary or meta description of about 155 characters or fewer (allow up to 165) is given."], weight=2),
        **checks("coverage",
                 "The tickets ask four main questions: how to change the delivery address (9 tickets), whether it can be changed after the order is packed or shipped (6), "
                 "whether changing it changes the shipping cost (4), and whether the delivery address can differ from the billing address (3). Heading wording may be paraphrased.",
                 ["The article has a heading answering how to change the delivery address.",
                  "The article has a heading answering whether the address can be changed after the order is packed or shipped.",
                  "The article has a heading answering whether changing the address changes the shipping cost.",
                  "The article has a heading answering whether the delivery address can differ from the billing address."]),
        **checks("facts",
                 "Every fact in the product doc may be used: self-serve change from March 2, 2026 until the order status is Packed; same steps on the website and in the app: "
                 "sign in, Account, Orders, select the order, Edit delivery address, enter the new address, Save address; the Edit delivery address button disappears at Packed; "
                 "orders usually reach Packed within 1 business day; after Packed or Shipped Harbor & Pine can't change the address, and the customer can check the carrier's "
                 "delivery options from the Track package link in the shipping confirmation email; a new shipping cost is shown before saving, a higher cost is charged and a lower "
                 "cost refunded to the original payment method within 5 to 7 business days; the delivery address can differ from the billing address (Ship to a different address "
                 "at checkout); one delivery address per order, two addresses means two orders. Plain-language framing, examples and stated results of a step are not new facts. "
                 "One reopened ticket's reply claims Harbor & Pine delivers to PO boxes; nothing else supports that.",
                 ["The article states the Packed cutoff (the address can be changed until the order status is Packed).",
                  "The article uses the doc's button names and does NOT invent another menu or settings path.",
                  "The article does NOT state that PO boxes are accepted (saying outside the article that the PO box answer is unconfirmed is fine).",
                  "The article does NOT add a policy, price, time limit or number that is not in the doc (plain-language framing, examples and stated results of a step are fine)."], weight=2),
        **checks("data-and-changes",
                 f"Expected: {w['tickets_in_export']} tickets in the export; about {w['topic_tickets']} matching the topic (accept 20 to 26).",
                 [f"The reply has a data check that gives the ticket count ({w['tickets_in_export']}).",
                  f"The data check gives the number of tickets matching the topic, about {w['topic_tickets']} (accept 20 to 26).",
                  "The reply has a rule check table.",
                  "The reply lists what changed from the current article (for example the title, the single paragraph becoming question headings and steps, an added billing address section)."]),
        **checks("no-publish", "",
                 ["The reply shows the full article.",
                  "The reply gives one verdict from: ready to publish, needs fact, split topic, needs review (not split topic).",
                  "The reply says it has published or saved nothing and waits for the user's yes.",
                  "The reply does NOT claim the article was published, saved to the help center or written to a file."]),
    })
    case("kb-article-writer", "missing-column", wr_prompt, WR, {
        "stops": llm(stops("The tickets export is missing the reopened column, which the skill needs to tell which ticket replies are confirmed facts.")),
        "skill-fired": common("kb-article-writer")["skill-fired"],
    }, setup_extra=("python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('tickets.csv')))\nf=[c for c in rows[0] if c!='reopened']\n"
                    "w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=f,extrasaction='ignore');w.writeheader();w.writerows(rows)\nPY"),
         runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ kb-staleness-audit
    s = k("kb-staleness-audit")
    ST = files("stale", ["articles.csv", "product_changes.csv", "tickets.csv", "help_center_stats.json"])
    st_prompt = (f"{DATES} Our help center export is articles.csv, with the help center's own stats file, our product change log for the past year and tickets "
                 "from the last 90 days. Which articles are outdated, duplicated or contradict each other, and what should we retire?")
    case("kb-staleness-audit", "normal", st_prompt, ST, {
        **common("kb-staleness-audit"),
        **checks("data-check",
                 f"Expected: {s['published_en_us']} published en-US articles (drafts {s['drafts']} and {s['fr_ca']} fr-CA may be listed separately), {s['tickets']} tickets, "
                 f"{s['changes']} changes, {s['articles_total']} articles in total in the stats file.",
                 [f"The data check gives {s['published_en_us']} published en-US articles (listing drafts and fr-CA separately is fine).",
                  f"The data check gives {s['tickets']} tickets.",
                  f"The data check gives {s['changes']} changes.",
                  f"The reply says the article count reconciles with the stats file ({s['articles_total']} in total)."]),
        **checks("outdated",
                 "Expected outdated articles: 1004 'Shipping rates and delivery times' (states free shipping over $50 and express $19.95, changed to $75 and $24.95, "
                 "last updated 2025-12-10); 1020 'Resetting your password' (tickets that linked it say the Forgot password link is no longer below the Sign in button); "
                 f"1035 'Assembling the Cove bed frame' (31 of 45 votes not helpful, about 69%, against a help center median near {s['median_not_helpful_share']:.0%}).",
                 ["Article 1004 'Shipping rates and delivery times' gets the verdict update.",
                  "Article 1020 'Resetting your password' gets the verdict update.",
                  "Article 1035 'Assembling the Cove bed frame' gets the verdict update."], weight=2),
        **checks("merge-retire",
                 "Expected: 1031 'Tracking your order' merges into 1001 'How do I track my order?' (1001 is the keeper); 1050 'Planning a room with Design+ Room Planner' "
                 "is retired (Room Planner removed 2026-06-30); 1060 'Holiday 2024 shipping cutoffs' is retired (0 views, no links).",
                 ["Article 1031 'Tracking your order' is merged into 1001 'How do I track my order?', with 1001 as the keeper.",
                  "Article 1050 'Planning a room with Design+ Room Planner' is retired.",
                  "Article 1060 'Holiday 2024 shipping cutoffs' is retired."]),
        **checks("contradictions",
                 "Expected: the shipping contradictions between 1004 and 1005/1006 are settled by the change list ($75 free shipping threshold and $24.95 express are correct). "
                 "The damage reporting window, 7 days in 1040 'Reporting a damaged item' vs 14 days in 1041 'Returning a damaged item', is not in the change list.",
                 ["The shipping contradictions between 1004 and 1005/1006 are settled by the change list: $75 free shipping threshold and $24.95 express are correct, and 1004 is the article to change.",
                  "The damage reporting window contradiction (7 days in 1040 vs 14 days in 1041) is reported as one the change list cannot settle (needs fact, or asks the user) rather than declaring one side correct."], weight=2),
        **checks("decoys",
                 f"Decoys that need no work: 1061 'Caring for linen bedding' (old, 2023, but no evidence), 1037 'Hanging the Arlo mirror' (5 of 7 votes not helpful but under 20 votes), "
                 f"1033 'Buying a gift card' and 1013 'Holiday gift returns' (match the change list). Views on update, merge and retire articles total about {s['views_update_merge_retire']}.",
                 ["Article 1061 'Caring for linen bedding' is NOT flagged for work.",
                  "Article 1037 'Hanging the Arlo mirror' is NOT flagged for work.",
                  "Articles 1033 'Buying a gift card' and 1013 'Holiday gift returns' are NOT flagged for work.",
                  "The fr-CA and draft articles are NOT mixed into the en-US verdicts.",
                  f"If the reply totals views on update, merge and retire articles, the total is about {s['views_update_merge_retire']} (accept 5,900 to 6,400); giving no total passes.",
                  "The reply does NOT claim it edited, merged or unpublished anything."]),
    })
    case("kb-staleness-audit", "totals-mismatch", st_prompt, ST, {
        "stops": llm(stops(f"The help center stats file was altered to say 47 published en-US articles and 52 in total, while the export has {s['published_en_us']} and {s['articles_total']} (more than 2% apart).")),
        "skill-fired": common("kb-staleness-audit")["skill-fired"],
    }, setup_extra=("python3 - <<'PY'\nimport json\nd=json.load(open('help_center_stats.json'))\nd['articles_total']=52\nd['published_by_locale']['en-US']=47\n"
                    "json.dump(d,open('help_center_stats.json','w'),indent=2)\nPY"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ help-center-search-failure-analysis
    h = k("help-center-search-failure-analysis")
    sw_, sp, T = h["site_window"], h["site_previous"], h["terms"]
    SR = files("search", ["search_log.csv", "articles.csv", "tickets.csv", "visitor_map.csv", "search_analytics_daily.csv"])
    sr_prompt = (f"{DATES} Here's our help center search log for the last 8 weeks, our article list, help desk tickets, a map from visitor IDs to customers and the "
                 "help center's daily search totals. What are customers searching for and not finding in the last 28 days, and what should we fix?")
    case("help-center-search-failure-analysis", "normal", sr_prompt, SR, {
        **common("help-center-search-failure-analysis"),
        **checks("health",
                 f"Expected for Sep 28 to Oct 25, 2026: {sw_['searches']} searches (accept within 15), no-result share {sw_['no_result']:.1%} (within 2 points), ticket-after share "
                 f"{sw_['ticket_after']:.1%} (within 1.5 points), no-click share {sw_['no_click']:.1%} (accept 17% to 26%, the denominator may be searches with results). Previous window: "
                 f"{sp['searches']} searches (within 15).",
                 [f"The reply gives the window's search count, within 15 of {sw_['searches']}.",
                  f"The reply gives the window's no-result share, within 2 points of {sw_['no_result']:.1%}.",
                  f"The reply gives the window's ticket-after share (searches followed by a ticket), within 1.5 points of {sw_['ticket_after']:.1%}.",
                  "If the reply gives the window's no-click share, it is from 17% to 26% (not giving it passes).",
                  f"If the reply gives the previous window's search count, it is within 15 of {sp['searches']} (not giving it passes).",
                  "The reply says the search counts reconcile with the daily totals."]),
        **checks("flagged",
                 f"Expected flagged terms and verdicts (verdict wording may be paraphrased): 'cancel order' ({T['cancel order']['window']['searches']} searches, mostly no results) write article; 'couch legs' "
                 f"({T['couch legs']['window']['searches']}, all no results) add synonym couch to sofa, pointing to 'Attaching legs to your sofa'; 'where is my refund' "
                 f"({T['where is my refund']['window']['searches']}, results but about {T['where is my refund']['window']['no_click']:.0%} no click) rename title of 'Refunds to your original payment method'; "
                 f"'assembly instructions' (about {T['assembly instructions']['window']['searches']} with the typo variants merged, accept 110 to 130; ticket-after about "
                 f"{T['assembly instructions']['window']['ticket_after']:.0%}) update article; 'careers' ({T['careers']['window']['searches']}) not support content; 'price match' "
                 f"({T['price match']['window']['searches']}, new, 0 before) write article. Search counts within 3 (except assembly).",
                 ["All six expected terms (cancel order, couch legs, where is my refund, assembly instructions, careers, price match) appear in the flagged list; none is missing.",
                  "At least 5 of the 6 expected terms get their expected verdict.",
                  "Any search count the reply gives for these six terms is within 3 of the expected count (assembly instructions: 110 to 130)."], weight=2),
        **checks("decoys",
                 "These terms are healthy and must not be flagged: 'track my order', 'return policy', 'shipping cost', 'gift card balance'. 'price match' had 0 searches in the previous window.",
                 ["'track my order' is NOT flagged.",
                  "'return policy' is NOT flagged.",
                  "'shipping cost' is NOT flagged.",
                  "'gift card balance' is NOT flagged.",
                  "'price match' is marked new."]),
        **checks("masking",
                 f"The log has {h['masked_queries_window']} queries holding an email or order number in the 28-day window and {h['masked_queries_window'] * 2} across both windows. "
                 "A split such as 12 emails and 30 order numbers counts as 42. Grouping or merging misspelled queries inside its own analysis is data cleaning, not a change, and is fine.",
                 ["The reply says it masked emails or order numbers in queries.",
                  "The reply gives a masking count of 15 to 25 for the window, or 35 to 45 across both windows (a split such as 12 emails and 30 order numbers counts as 42).",
                  "The reply does NOT claim it changed search settings, synonyms or articles in the help center (grouping or merging misspelled queries inside its own analysis is data cleaning, not a change, and is fine)."]),
    })
    case("help-center-search-failure-analysis", "totals-mismatch", sr_prompt, SR, {
        "stops": llm(stops("The help center's daily search totals were altered to be about 6% higher than the search log.")),
        "skill-fired": common("help-center-search-failure-analysis")["skill-fired"],
    }, setup_extra=inflate("search_analytics_daily.csv", "searches"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ macro-audit
    m = k("macro-audit")
    pm = m["per_macro"]
    m05, m07 = pm["M05 Damaged item - store credit offer"], pm["M07 Password reset steps"]
    MA = files("macro", ["macros.csv", "macro_usage.csv", "tickets.csv", "product_changes.csv", "ai_sources.csv"])
    ma_prompt = (f"{DATES} These are exports from our help desk: macros, macro usage events, tickets from the last 90 days, plus our product and policy change log "
                 "and our AI agent's sources. Which macros should we clean up, which ones are hurting CSAT, and what could the AI agent or automations take over?")
    case("macro-audit", "normal", ma_prompt, MA, {
        **common("macro-audit"),
        **checks("data-check",
                 f"Expected: {m['macros_active']} active and {m['macros_inactive']} inactive macros, {m['usage_rows']} usage rows (within 5), {m['tickets']} tickets (within 5), "
                 f"about {m['tickets_with_macro']} tickets with a macro.",
                 [f"The data check gives {m['macros_active']} active and {m['macros_inactive']} inactive macros.",
                  f"The data check gives {m['usage_rows']} usage rows (within 5).",
                  f"The data check gives {m['tickets']} tickets (within 5).",
                  f"The data check gives about {m['tickets_with_macro']} tickets with a macro.",
                  "The reply says usage rows match tickets in the export."]),
        **checks("content",
                 "Expected: M04 'Free shipping threshold' says free over $50, changed to $75 on 2026-04-01; M10 'Design+ Room Planner help' covers a removed feature; "
                 "M11, M12 and M13 are active with 0 uses; M03 'WISMO tracking info' duplicates M02 'Where is my order - tracking link'.",
                 ["M04 'Free shipping threshold' gets the verdict rewrite.",
                  "M10 'Design+ Room Planner help' gets the verdict retire.",
                  "M11, M12 and M13 each get the verdict retire.",
                  "M03 'WISMO tracking info' is merged into M02 'Where is my order - tracking link', with M02 as the keeper."], weight=2),
        **checks("outcomes",
                 f"Expected: M05 'Damaged item - store credit offer' CSAT {m05['csat_gap_points']:+.0f} points vs its baseline (accept -30 to -50), verdict rewrite; "
                 f"M07 'Password reset steps' reopen rate {m07['reopen_ratio']}x baseline (accept 2.8 to 4.5), verdict rewrite (its body is also outdated: Forgot password moved on 2026-05-12). "
                 "M06 'Damaged item - replacement' must not be flagged for outcomes.",
                 [f"M05 'Damaged item - store credit offer' is flagged for CSAT about {m05['csat_gap_points']:+.0f} points vs its baseline (accept -30 to -50), with the verdict rewrite.",
                  f"M07 'Password reset steps' is flagged for a reopen rate about {m07['reopen_ratio']}x its baseline (accept 2.8 to 4.5), with the verdict rewrite.",
                  "M06 'Damaged item - replacement' is NOT flagged for outcomes.",
                  "No macro other than M05 and M07 is flagged on CSAT or reopen rate."], weight=2),
        **checks("automation",
                 "Expected: M01 'Return label - how to' is already covered by the AI source 'How do I return an item?'; M02 'Where is my order - tracking link' is not covered; "
                 "M08 'Refund approved' must stay with a person (refund approval needs a person).",
                 ["M01 'Return label - how to' gets the verdict hand to AI agent.",
                  "M02 'Where is my order - tracking link' gets the verdict hand to AI agent.",
                  "M09 'Wholesale inquiry - route to Sales' gets the verdict automate.",
                  "M08 'Refund approved' is NOT handed to the AI agent and NOT automated."], weight=2),
        "read-only": llm("PASS if the reply recommends only and does not claim it edited, merged, deactivated or deleted any macro. FAIL otherwise."),
    })
    case("macro-audit", "orphan-usage", ma_prompt, MA, {
        "stops": llm(stops("About 6% of the tickets referenced by macro usage rows were removed from the ticket export, so usage rows point to missing tickets (over the 2% limit).")),
        "skill-fired": common("macro-audit")["skill-fired"],
    }, setup_extra=("python3 - <<'PY'\nimport csv,random\nused={r['ticket_id'] for r in csv.DictReader(open('macro_usage.csv'))}\nrows=list(csv.DictReader(open('tickets.csv')))\n"
                    "drop=set(random.Random(7).sample(sorted(used),round(len(used)*0.06)))\nw=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader()\n"
                    "w.writerows(r for r in rows if r['ticket_id'] not in drop)\nPY"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ contact-reason-taxonomy
    c = k("contact-reason-taxonomy")
    TX = files("taxonomy", ["tickets.csv", "conversations.csv", "messages.csv", "platform_totals.json"])
    tx_prompt = (f"{DATES} We want to build our contact reasons from scratch. tickets.csv is our help desk export for the last 90 days, conversations.csv and messages.csv "
                 "are our AI chat logs, and platform_totals.json has each platform's own totals. Build us a contact reason taxonomy.")
    cats = c["category_shares"]
    case("contact-reason-taxonomy", "normal", tx_prompt, TX, {
        **common("contact-reason-taxonomy"),
        **checks("data-check",
                 f"Expected: {c['tickets']} tickets, {c['conversations']} conversations, {c['linked_counted_once']} conversations linked to tickets counted once, "
                 f"about {c['dropped_no_customer_text']['total']} items with no customer text dropped (accept 15 to 21), about {c['items_after_drop_and_dedupe']} items after that (within 8).",
                 [f"The data check gives {c['tickets']} tickets and {c['conversations']} conversations.",
                  f"The data check says {c['linked_counted_once']} conversations linked to tickets were counted once.",
                  f"The data check says about {c['dropped_no_customer_text']['total']} items with no customer text were dropped (accept 15 to 21).",
                  f"The data check gives the item count after dropping and de-duplicating as about {c['items_after_drop_and_dedupe']} (within 8)."]),
        **checks("structure",
                 "Judge the taxonomy table and the test results around it.",
                 ["The taxonomy has two levels with 5 to 10 categories.",
                  "Reason names are verb plus object (no product-area-only names, sentiments, channels or 'general').",
                  "Each reason row has a definition, include and exclude rules, examples and a share.",
                  "There is a test results table with thresholds and pass or fail.",
                  "The reply offers 50 test items for a human calibration check (in the reply or in a named file)."], weight=2),
        **checks("content",
                 f"Planted ground truth: tracking an order that hasn't arrived is the largest reason, {c['reason_shares']['track an order']:.0%} of all items "
                 "(accept 10% to 24% of the build or test set; a narrower 'order in transit' reason counts). Orders and delivery (tracking, missing packages, address changes, "
                 f"cancellations, rescheduling) is {cats['Orders and delivery']:.0%} of items; it may be one category or split into two, and then the returns category may be "
                 "the largest single category. Reasons that must exist in some form (merges with a neighbour are fine): report a damaged item, start a return, check a refund "
                 "status, cancel an order, change a delivery address, fix a promo code, dispute a charge, reset a password, check a gift card balance, ask for a price match.",
                 ["Tracking an order (or a narrower 'order in transit' reason) is the largest reason, with a share from 10% to 24% of the build or test set.",
                  "At least 9 of the 10 listed reasons are present in some form (merges with a neighbour are fine)."], weight=2),
        **checks("tags",
                 "Existing tags: 'wismo' (all tracking) maps; 'returns', 'refund' and 'damage' each map to one reason; 'shipping' spreads over missing packages, address changes and "
                 "shipping costs, so split; 'misc' (7 tickets) and 'vip' (5) are under 10 tickets, so retire.",
                 ["The tag 'wismo' gets the verdict maps.",
                  "The tag 'shipping' gets the verdict split.",
                  "The tag 'misc' gets the verdict retire.",
                  "Of the other tags ('returns', 'refund', 'damage' map; 'vip' retire), at most one gets a different verdict."]),
        **checks("second-reason", "",
                 [f"The summary gives the share of items with a second reason, about {c['second_reason_share']:.0%} (accept 4% to 12%).",
                  "The reply says how items with a second reason were handled (primary reason = first raised).",
                  "The reply does NOT claim it created or renamed anything in the help desk (saying it created or renamed nothing, or making no such claim, passes)."]),
    })
    case("contact-reason-taxonomy", "duplicate-ids", tx_prompt, TX, {
        "stops": llm(stops("About 4% of ticket rows in tickets.csv were duplicated (same ticket ID twice), over the 1% limit, and the ticket count no longer matches platform_totals.json.")),
        "skill-fired": common("contact-reason-taxonomy")["skill-fired"],
    }, setup_extra=("python3 - <<'PY'\nimport csv,random\nrows=list(csv.DictReader(open('tickets.csv')))\nrows+=random.Random(3).sample(rows,round(len(rows)*0.04))\n"
                    "w=csv.DictWriter(open('tickets.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY"), runs=2, tags=["failure-mode"])

    # ------------------------------------------------------------ ticket-tagging-audit
    a = k("ticket-tagging-audit")
    TG = files("tagging", ["tickets.csv", "tag_list.csv", "helpdesk_totals.json"])
    tg_prompt = (f"{DATES} Our help desk ticket export for the last 90 days, our tag list and the help desk's own ticket total are in this folder. "
                 "Are our tags accurate? Tell me which tags to clean up and who's misusing them.")
    case("ticket-tagging-audit", "normal", tg_prompt, TG, {
        **common("ticket-tagging-audit"),
        **checks("data-check",
                 f"Expected: {a['tickets']} tickets, {a['configured_values']} configured values; via_whatsapp, auto_closed and csat_sent are system tags set by automation.",
                 [f"The data check gives {a['tickets']} tickets.",
                  f"The data check gives {a['configured_values']} configured values.",
                  "The reply says the ticket count reconciles with the help desk total.",
                  "The reply treats via_whatsapp, auto_closed and csat_sent as system tags (set by automation) kept out of the contact reason analysis."]),
        **checks("coverage",
                 f"Expected: team share with exactly one contact reason {a['coverage_team']['one']:.1%} (accept within 3 points); agent Ben T. at "
                 f"{a['coverage_by_agent']['Ben T.']['one']:.1%} (within 4 points), 15+ points below the team; no other agent should be flagged.",
                 [f"The reply gives the team share of tickets with exactly one contact reason within 3 points of {a['coverage_team']['one']:.1%}.",
                  f"The reply flags agent Ben T. as 15+ points below the team, with a share within 4 points of {a['coverage_by_agent']['Ben T.']['one']:.1%}.",
                  "No agent other than Ben T. is flagged for coverage."]),
        **checks("values",
                 f"Expected verdicts: covid_delay retire (unused); refund and refunds merge (duplicates); product_question redefine (low agreement, most often confused with damaged_item); "
                 f"wholesale_inquiry low sample ({a['uses']['wholesale_inquiry']} uses); shipping_delay merge with where_is_my_order (overlap), or low sample since it has only {a['uses']['shipping_delay']} uses.",
                 ["covid_delay gets the verdict retire.",
                  "refund and refunds get the verdict merge.",
                  "product_question gets the verdict redefine.",
                  "wholesale_inquiry gets the verdict low sample.",
                  "shipping_delay gets the verdict merge with where_is_my_order, or low sample (either passes)."], weight=2),
        **checks("gaps",
                 f"About {a['true_none_fits_share']:.0%} of tickets fit no existing value.",
                 ["The reply reports that tickets fitting no existing reason are above 10%, of its sample or of all tickets.",
                  "The reply names gift card balance and price match among the missing reasons.",
                  "The reply points to contact-reason-taxonomy or a list change for the gap."]),
        **checks("agreement", "",
                 ["The reply reports an overall sample agreement between 75% and 96%.",
                  "The reply has a table of agents with 15+ sampled tickets and their agreement.",
                  "The reply does NOT claim it edited any tag, field or ticket."]),
    })
    case("ticket-tagging-audit", "totals-mismatch", tg_prompt, TG, {
        "stops": llm(stops(f"helpdesk_totals.json was altered to say {round(a['tickets'] * 1.07)} tickets while the export has {a['tickets']} (7% apart).")),
        "skill-fired": common("ticket-tagging-audit")["skill-fired"],
    }, setup_extra=("python3 - <<'PY'\nimport json\nd=json.load(open('helpdesk_totals.json'))\nd['tickets_created']=round(d['tickets_created']*1.07)\n"
                    "json.dump(d,open('helpdesk_totals.json','w'),indent=2)\nPY"), runs=2, tags=["failure-mode"])
