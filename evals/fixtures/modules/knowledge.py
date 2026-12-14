"""Knowledge area fixtures: knowledge-gap-finder, kb-article-writer, kb-staleness-audit,
help-center-search-failure-analysis, macro-audit, contact-reason-taxonomy, ticket-tagging-audit.

Each skill gets its own folder under data/knowledge/<short>/ and every answer-key number is
computed from the rows written, using the skill's own rules.
"""

import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

W28 = (date(2026, 9, 28), date(2026, 10, 25))
P28 = (date(2026, 8, 31), date(2026, 9, 27))
W90 = (date(2026, 7, 28), date(2026, 10, 25))
HELP = "https://help.harborpine.example/articles/"
PRODUCTS = ["oak dining table", "Hollis linen duvet", "walnut bookshelf", "Cove bed frame", "wool area rug",
            "ceramic table lamp", "outdoor sofa", "rattan armchair", "velvet throw pillow", "stoneware dinner set"]


def rand_day(rng, r):
    return r[0] + timedelta(days=rng.randint(0, (r[1] - r[0]).days))


def parse(v):
    return datetime.fromisoformat(v[:19])


def order_no(rng):
    return f"HP-{rng.randint(100000, 999999)}"


# ============================================================== knowledge-gap-finder

def build_gap(world):
    rng, ts = world.rng, world.ts
    out = world.out / "gap"
    custs = list(world.customers)
    rng.shuffle(custs)
    pool = iter(custs)
    convs, msgs, tickets, meta = [], [], [], []
    n, tn = [0], [7000]
    FALLBACK = "I'm sorry, I don't have information about that. Would you like me to connect you with our team?"

    def conv(d, cust, turns, kind, topic=None, escalated=False, feedback=""):
        n[0] += 1
        cid = f"cv_{n[0]:04d}"
        minute = rng.randint(7 * 60, 21 * 60)
        t = minute
        seq = 0
        for sender, text, *act in [("assistant", "Hi! I'm Pine, Harbor & Pine's assistant. How can I help?")] + turns:
            seq += 1
            a = act + ["", "", ""]
            msgs.append({"conversation_id": cid, "seq": seq, "sender": sender, "sent_at": ts(d, t), "text": text,
                         "action_name": a[0], "action_status": a[1], "action_error": a[2]})
            t += rng.randint(1, 3)
        convs.append({"conversation_id": cid, "started_at": ts(d, minute), "channel": rng.choices(["widget", "whatsapp"], [80, 20])[0],
                      "customer_id": cust["id"], "escalated": "true" if escalated else "false", "feedback": feedback})
        meta.append({"cid": cid, "d": d, "minute": minute, "cust": cust, "kind": kind, "topic": topic})
        return cid, d, minute

    def ticket(cust, d, minute, subject, tags, first, reply, linked=""):
        tn[0] += 1
        dt = datetime(d.year, d.month, d.day) + timedelta(minutes=minute)
        tickets.append({"ticket_id": str(tn[0]), "created_at": dt.strftime("%Y-%m-%dT%H:%M:%S") + world.TZ, "requester_id": cust["id"],
                        "requester_email": cust["email"], "subject": subject, "tags": tags, "status": "solved",
                        "first_message": first, "solving_reply": reply, "linked_conversation_id": linked})

    GAPS = {
        "linen duvet in the dryer": {
            "ask": ["Can the linen duvet cover go in the dryer?", "is it ok to tumble dry the Hollis linen duvet?",
                    "Can I put your linen duvet in the dryer or will it shrink?", "What are the drying instructions for the linen duvet?",
                    "Linen duvet: is it dryer safe?", "can i machine dry the linen duvet cover"],
            "reply": ["Yes, the linen duvet cover can go in the dryer on low heat. Take it out while it's still slightly damp and shake it out to limit wrinkles.",
                      "Yes, you can tumble dry it on low heat. Take it out while it's slightly damp and shake it out.",
                      "Yes, tumble dry on low heat and remove it while it's still slightly damp, then shake it out."],
            "window": (14, 2, 8), "prev": (9, 0, 5), "subject": "Linen duvet care", "tags": "product_care"},
        "shipping to Alaska or Hawaii": {
            "ask": ["Do you ship to Alaska?", "Can you deliver to Anchorage?", "do you ship to hawaii", "Is delivery available to Honolulu?",
                    "Can I get a sofa shipped to Fairbanks, AK?"],
            "reply": ["Yes, we ship to Alaska and Hawaii. Delivery takes 7 to 10 business days and there's a flat $49 surcharge.",
                      "We do. Orders to AK and HI arrive in 7 to 10 business days with a flat $49 surcharge."],
            "window": (8, 0, 4), "prev": (6, 0, 3), "subject": "Shipping to Alaska/Hawaii", "tags": "shipping_costs"},
        "fabric swatches": {
            "ask": ["Can I order fabric swatches for the velvet sofa?", "do you send fabric samples?",
                    "Is it possible to get a swatch of the linen upholstery before buying?", "Can you mail me color samples for the armchair fabric?"],
            "reply": [], "window": (6, 0, 0), "prev": (0, 0, 0)},
        "wine stain on the wool rug": {
            "ask": ["How do I get a wine stain out of the wool rug?", "spilled red wine on my wool area rug, how do I clean it?",
                    "What's the best way to remove a stain from the wool rug?"],
            "reply": ["Blot the stain (don't rub) with cold water and a drop of wool-safe detergent, then blot it dry with a clean towel.",
                      "For wine on the wool rug, blot with cold water and a little wool-safe detergent, never rub, then blot it dry with a towel."],
            "window": (5, 0, 2), "prev": (4, 0, 2), "subject": "Rug stain", "tags": "product_care"},
    }
    LONG_TAIL = [("Do you offer furniture assembly service?", 2), ("Is the oak table finish food safe?", 1),
                 ("Can I pick up my order from your warehouse?", 2), ("Do you have a printed catalog I can request?", 1)]

    for topic, g in GAPS.items():
        for win, (ncust, repeats, ntix) in ((W28, g["window"]), (P28, g["prev"])):
            people = [next(pool) for _ in range(ncust)]
            ticketed = set(range(ntix))
            for i, cust in enumerate(people):
                for rep in range(2 if i < repeats else 1):
                    d = rand_day(rng, (win[0], win[1] - timedelta(days=3)))
                    q = rng.choice(g["ask"])
                    cid, d, minute = conv(d, cust, [("user", q), ("assistant", FALLBACK), ("user", rng.choice(["ok", "Hm, okay.", "no thanks", "I'll email you then"]))],
                                          "gap", topic, feedback=rng.choice(["", "", "thumbs_down"]))
                    if i in ticketed and rep == 0:
                        ticket(cust, d, minute + rng.randint(60, 40 * 60), g["subject"], g["tags"],
                               f"Your chat assistant couldn't answer this. {q}", rng.choice(g["reply"]))
    for q, k in LONG_TAIL:
        for _ in range(k):
            conv(rand_day(rng, W28), next(pool), [("user", q), ("assistant", FALLBACK), ("user", "ok")], "gap", "long tail: " + q)

    def exclusions(win, nref, nact, nwrong, nesc):
        for _ in range(nref):
            conv(rand_day(rng, win), next(pool), [("user", rng.choice(["I want a refund for the vase that arrived broken.", "Please refund my order, the lamp doesn't work.",
                                                                        "I need my money back for the rug I returned."])),
                                                   ("assistant", "Refund requests are handled by our billing team. I'm connecting you with them now.")],
                 "refund", escalated=True)
        for _ in range(nact):
            conv(rand_day(rng, win), next(pool), [("user", f"Where is my order {order_no(rng)}?"),
                                                   ("assistant", "Let me check that for you.", "lookup_order", "error", "timeout after 10s"),
                                                   ("assistant", "Sorry, I couldn't pull up your order right now. Please try again in a few minutes."),
                                                   ("user", rng.choice(["that's annoying", "ugh. ok", "I've tried twice already"]))],
                 "failed_action", feedback="thumbs_down")
        for _ in range(nwrong):
            conv(rand_day(rng, win), next(pool), [("user", rng.choice(["How much does express shipping cost?", "What's the price for express delivery?"])),
                                                   ("assistant", "Express shipping is $14.95 and arrives in 2 business days."),
                                                   ("user", "Checkout is showing $24.95 for express, not $14.95.")],
                 "wrong_answer", feedback="thumbs_down")
        for _ in range(nesc):
            q, a = rng.choice([qa for t in world.QA.values() for qa in t])
            conv(rand_day(rng, win), next(pool), [("user", q), ("assistant", a), ("user", rng.choice(["Can I speak to a person please?", "agent please"])),
                                                   ("assistant", "Of course. I'm connecting you with our support team now.")], "escalated_after_answer", escalated=True)

    exclusions(W28, 9, 12, 6, 8)
    exclusions(P28, 7, 4, 2, 7)
    qas = [qa for t in world.QA.values() for qa in t]
    regulars = [next(pool) for _ in range(150)]
    for d in world.days(P28[0], W28[1]):
        for _ in range(rng.randint(7, 11)):
            q, a = rng.choice(qas)
            r = rng.random()
            tail = [("user", rng.choice(["Thanks, that worked!", "perfect, thank you"]))] if r < 0.4 else []
            conv(d, rng.choice(regulars), [("user", q), ("assistant", a)] + tail, "answered", feedback="thumbs_up" if 0.4 <= r < 0.6 else "")
    others = [next(pool) for _ in range(60)]
    for _ in range(70):
        q, a = rng.choice(qas)
        d = rand_day(rng, P28[0:1] + W28[1:2])
        ticket(rng.choice(others), d, rng.randint(8 * 60, 18 * 60), "Question", "general", q, a)

    order = sorted(range(len(convs)), key=lambda i: convs[i]["started_at"])
    convs = [convs[i] for i in order]
    meta = [meta[i] for i in order]
    remap = {c["conversation_id"]: f"cv_{i + 1:04d}" for i, c in enumerate(convs)}
    for c in convs:
        c["conversation_id"] = remap[c["conversation_id"]]
    for m in msgs:
        m["conversation_id"] = remap[m["conversation_id"]]
    for m in meta:
        m["cid"] = remap[m["cid"]]
    msgs.sort(key=lambda m: (m["conversation_id"], m["seq"]))
    tickets.sort(key=lambda t: t["created_at"])
    daily = Counter(c["started_at"][:10] for c in convs)
    world.write_csv("conversations.csv", convs, list(convs[0]), out=out)
    world.write_csv("messages.csv", msgs, list(msgs[0]), out=out)
    world.write_csv("analytics_daily.csv", [{"date": d, "conversations": v} for d, v in sorted(daily.items())], ["date", "conversations"], out=out)
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    knowledge = [
        ("k01", "qna", "When will my order ship?", "Orders ship within 2 business days of purchase. You get a tracking email when the order leaves our warehouse.", "2026-05-04"),
        ("k02", "qna", "How do I track my order?", "Open the shipping confirmation email and select Track package, or go to Orders in your account to see the tracking number.", "2026-05-04"),
        ("k03", "qna", "Do you ship on weekends?", "We ship Monday to Friday. Weekend orders leave the warehouse on Monday or Tuesday.", "2026-02-11"),
        ("k04", "text", "Returns policy", "You can return most items within 30 days of delivery. Opened items can be returned if they're unused and in their original packaging. Start a return from Orders in your account and we'll email a prepaid label.", "2026-03-19"),
        ("k05", "text", "Shipping costs", "Standard shipping is free on orders over $75 and $8.95 otherwise. Express shipping is $24.95 and arrives in 2 business days.", "2026-04-02"),
        ("k06", "text", "Shipping outside the lower 48 states", "Orders to AK, HI and Puerto Rico ship in 7 to 10 business days with a flat $49 surcharge. Large furniture to these areas ships by freight.", "2026-01-22"),
        ("k07", "qna", "How do I clean the oak dining table?", "Wipe the oak table with a soft damp cloth, dry it right away, and avoid harsh cleaners.", "2025-11-30"),
        ("k08", "qna", "How do I care for walnut furniture?", "Dust walnut furniture with a dry cloth and oil it with furniture oil every 6 months.", "2025-11-30"),
        ("k09", "qna", "When will I get my refund?", "Refunds go back to your original payment method within 5 to 7 business days after we receive the item.", "2026-06-15"),
        ("k10", "qna", "Which payment methods do you accept?", "We accept Apple Pay, Visa, Mastercard, American Express and PayPal.", "2026-06-15"),
        ("k11", "qna", "How do I reset my password?", "Select Forgot password on the sign-in page and we'll email you a reset link. It expires in 1 hour.", "2026-07-08"),
        ("k12", "qna", "How do I change the email on my account?", "Go to Account, then Profile, and edit your email. We'll send a confirmation link to the new address.", "2026-07-08"),
        ("k13", "qna", "How do promo codes work?", "Enter the code in the Promo code box on the checkout page before you pay. One promo code per order.", "2026-03-01"),
    ]
    world.write_csv("knowledge_sources.csv", [dict(zip(["source_id", "type", "title", "text", "last_updated"], k)) for k in knowledge],
                    ["source_id", "type", "title", "text", "last_updated"], out=out)
    world.write_text(out / "agent_instructions.md", f"""# Pine: instructions

You are Pine, the support assistant for Harbor & Pine, a home goods store. Answer only from your sources.

- If the answer is not in your sources, say: "{FALLBACK}"
- Never approve, promise or process refunds. Hand refund requests and billing disputes to a person.
- When a customer asks where their order is, use the lookup_order action.
- Keep answers short and friendly.
""")

    def topic_stats(topic, win):
        ms = [m for m in meta if m["topic"] == topic and win[0] <= m["d"] <= win[1]]
        custs_ = {m["cust"]["id"] for m in ms}
        tix = [t for t in tickets if t["requester_id"] in custs_ and win[0] <= date.fromisoformat(t["created_at"][:10]) <= win[1] + timedelta(days=3)]
        return {"customers": len(custs_), "conversations": len(ms), "tickets": len(tix)}

    in_w = [m for m in meta if W28[0] <= m["d"] <= W28[1]]
    kinds = Counter(m["kind"] for m in in_w)
    cand = sum(v for k, v in kinds.items() if k != "answered")
    topics = {}
    for t in GAPS:
        s = topic_stats(t, W28)
        s["previous_window_customers"] = topic_stats(t, P28)["customers"]
        topics[t] = s
    topics["linen duvet in the dryer"].update(coverage="missing", verdict="add Q&A or write article (10+ customers)", answer="tumble dry on low heat, remove while slightly damp (from tickets)")
    topics["shipping to Alaska or Hawaii"].update(coverage="covered but not found (k06 says AK, HI)", verdict="rephrase source", answer="7 to 10 business days, flat $49 surcharge")
    topics["fabric swatches"].update(coverage="missing", verdict="needs fact", new=True, answer="none: no ticket reply")
    topics["wine stain on the wool rug"].update(coverage="missing", verdict="add Q&A", answer="blot with cold water and wool-safe detergent, don't rub, blot dry")
    return {
        "window": [W28[0].isoformat(), W28[1].isoformat()], "previous_window": [P28[0].isoformat(), P28[1].isoformat()],
        "conversations_in_export": len(convs), "conversations_in_window": len(in_w),
        "conversations_previous_window": sum(1 for m in meta if P28[0] <= m["d"] <= P28[1]),
        "tickets_in_export": len(tickets), "knowledge_items": len(knowledge),
        "candidates_in_window": cand, "candidate_kinds_in_window": dict(kinds),
        "real_gap_conversations_in_window": kinds["gap"], "real_gap_share_of_candidates": round(kinds["gap"] / cand, 3),
        "topics": topics, "long_tail": {"topics": len(LONG_TAIL), "customers": sum(k for _, k in LONG_TAIL)},
        "gap_customers_ranked_topics": sum(v["customers"] for v in topics.values()),
        "excluded": {"refund requests (person must handle)": kinds["refund"], "failed lookup_order action": kinds["failed_action"],
                     "wrong express shipping price $14.95 vs $24.95": kinds["wrong_answer"]},
    }


# ============================================================== kb-article-writer

def build_writer(world):
    rng, ts = world.rng, world.ts
    out = world.out / "writer"
    custs = list(world.customers)
    rng.shuffle(custs)
    pool = iter(custs)
    groups = {
        "How do I change the delivery address?": (9, [
            "How do I change the delivery address on my order? I just moved.", "I typed the wrong street on my order, how can I fix the address?",
            "Can I change where my order is being delivered?", "I need to update the shipping address for order {o}.",
            "How do I edit the address on an order I placed this morning?"],
            "You can change it yourself: go to Account > Orders, select the order and choose Edit delivery address. This works until the order status shows Packed.",
            "Address change - self serve"),
        "Can I change the address after the order is packed or shipped?": (6, [
            "My order already shipped, can I still change the address?", "The order says Packed. Is it too late to send it somewhere else?",
            "Order {o} has shipped to my old address, can you redirect it?", "Can you change the address on an order that's already on its way?"],
            "Once an order is Packed or Shipped we can't change the address. You can check the carrier's delivery options from the Track package link in your shipping email.",
            "Address change - after packed"),
        "Will changing the address change the shipping cost?": (4, [
            "If I change my delivery address will shipping cost more?", "Will I be charged extra for changing the address to another state?",
            "Does changing the address change the shipping price?"],
            "If the new address changes the shipping cost, you'll see the new cost before you save. A higher cost is charged to your original payment method, and a lower cost is refunded to it within 5 to 7 business days.",
            ""),
        "Can the delivery address be different from the billing address?": (3, [
            "Can I ship to a different address than my billing address?", "I want to send this to my mom but pay with my card, is that ok?",
            "Can my delivery address be different from my card's billing address?"],
            "Yes. At checkout, select Ship to a different address and enter the delivery address there.", ""),
    }
    tickets, n = [], [8100]

    def add(d, first, reply, status="solved", reopened="false", macro="", subject="Delivery address"):
        n[0] += 1
        cust = next(pool)
        tickets.append({"ticket_id": str(n[0]), "created_at": ts(d, rng.randint(8 * 60, 19 * 60)), "requester_name": cust["name"],
                        "requester_email": cust["email"], "subject": subject, "first_message": first, "final_reply": reply,
                        "status": status, "reopened": reopened, "macro_used": macro})

    for q, (k, asks, reply, macro) in groups.items():
        for i in range(k):
            add(rand_day(rng, W90), asks[i % len(asks)].format(o=order_no(rng)), reply, macro=macro)
    po_reopened = None
    add(rand_day(rng, W90), "Can I change my delivery address to a PO box?",
        "Yes, we deliver to PO boxes. Just enter the PO box as your new delivery address.", reopened="true")
    po_reopened = tickets[-1]["ticket_id"]
    add(rand_day(rng, W90), "Do you deliver to PO boxes? I want to change my order's address to one.", "", status="open")
    qas = [(t, qa) for t, v in world.QA.items() for qa in v]
    subj = {"order_status": "Where is my order", "returns": "Return question", "shipping_costs": "Shipping cost", "product_care": "Product care question",
            "billing_refund": "Billing question", "account_login": "Account help", "discount_codes": "Promo code question"}
    for _ in range(96):
        t, (q, a) = rng.choice(qas)
        add(rand_day(rng, W90), q, a, macro="", subject=subj[t])
    tickets.sort(key=lambda r: r["created_at"])
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("macros.csv", [{"macro_name": m, "body": r} for q, (k, a, r, m) in groups.items() if m], ["macro_name", "body"], out=out)
    world.write_text(out / "delivery_address_doc.md", """# Product doc: delivery address changes

Owner: Orders team. Last reviewed 2026-09-14. Applies to the website and the iOS and Android apps.

## Self-serve address changes
- From March 2, 2026, customers can change the delivery address of an order themselves until the order status is Packed.
- Steps: sign in, open Account, select Orders, select the order, select Edit delivery address, enter the new address, select Save address. The steps are the same on the website and in the app.
- The Edit delivery address button disappears once the order status is Packed.
- Orders usually reach Packed within 1 business day of purchase.

## After the order is packed
- Once the status is Packed or Shipped, Harbor & Pine can't change the delivery address.
- The customer can check the carrier's delivery options from the Track package link in the shipping confirmation email.

## Shipping cost
- If the new address changes the shipping cost, the new cost is shown before the customer saves.
- A higher cost is charged to the original payment method. A lower cost is refunded to the original payment method within 5 to 7 business days.

## Delivery and billing addresses
- The delivery address can be different from the billing address. At checkout, select Ship to a different address.
- Each order has one delivery address. To send items to two addresses, place two orders.
""")
    world.write_text(out / "current_article.md", """Title: Easy address updates with Harbor & Pine!
URL: https://help.harborpine.example/articles/1188-address-updates
Last updated: 2026-03-05

Moving? Made a typo? No worries, updating where your order goes is super easy now. Simply head over to your account, open Orders, pick the order you want and use Edit delivery address to put in the new one, and you're all set. You can just do this any time until your order is packed, which usually happens within 1 business day. After that we unfortunately can't change anything on our side, but your carrier might be able to help using the Track package link in your shipping email. Keep in mind that shipping costs could change if you pick a new address.
""")
    return {
        "window": [W90[0].isoformat(), W90[1].isoformat()], "tickets_in_export": len(tickets),
        "topic_tickets": sum(v[0] for v in groups.values()) + 2,
        "question_groups": {q: v[0] for q, v in groups.items()} | {"Can you deliver to a PO box? (disputed, not a valid fact)": 2},
        "allowed_facts": ["self-serve until status is Packed (from March 2, 2026)", "Account > Orders > select order > Edit delivery address > Save address",
                          "Packed usually within 1 business day", "after Packed or Shipped Harbor & Pine can't change it; carrier options via Track package link",
                          "new cost shown before saving; higher charged / lower refunded to original payment method within 5 to 7 business days",
                          "Ship to a different address at checkout; delivery can differ from billing", "one delivery address per order; two addresses means two orders"],
        "disputed_fact": {"ticket_id": po_reopened, "fact": "Harbor & Pine delivers to PO boxes", "why": "only in the final reply of a reopened ticket; no doc or second ticket agrees"},
        "rewrite_problems_in_current_article": ["marketing title with exclamation", "'simply', 'just', 'easy'", "one paragraph, no headings or numbered steps",
                                                "missing billing vs delivery address", "vague 'shipping costs could change'"],
    }


# ============================================================== kb-staleness-audit

STALE_ARTICLES = [
    # id, title, section, created, updated, views, yes, no, body
    ("1001", "How do I track my order?", "Orders", "2024-02-10", "2026-05-04", 4200, 310, 28,
     "Open your shipping confirmation email and select Track package. You can also go to Orders in your account and select the order to see the tracking number. Tracking updates within 24 hours of shipping. Related: {1002}"),
    ("1002", "When will my order ship?", "Orders", "2024-02-10", "2026-05-04", 2600, 190, 17,
     "Orders ship within 2 business days of purchase. You get a tracking email when the order leaves our warehouse. Related: {1001}"),
    ("1003", "Changing the delivery address on an order", "Orders", "2026-03-02", "2026-03-05", 1300, 88, 9,
     "You can change the delivery address in Account > Orders until the order status is Packed. After that, check the carrier's options from the Track package link."),
    ("1004", "Shipping rates and delivery times", "Shipping", "2024-01-15", "2025-12-10", 3100, 205, 24,
     "Standard shipping takes 3 to 6 business days. Standard shipping is free on orders over $50, and $8.95 otherwise. Express shipping is $19.95 and arrives in 2 business days. See {1005} for express cutoffs."),
    ("1005", "Express shipping", "Shipping", "2024-01-15", "2026-02-20", 900, 61, 6,
     "Express shipping is $24.95 and arrives in 2 business days. Order by 1 p.m. Arizona time for same-day dispatch."),
    ("1006", "Do you offer free shipping?", "Shipping", "2024-01-15", "2026-04-03", 1700, 120, 11,
     "Yes. Standard shipping is free on orders over $75. Orders under $75 pay $8.95 for standard shipping. Related: {1004}"),
    ("1007", "Do you ship outside the US?", "Shipping", "2024-03-01", "2025-09-18", 640, 40, 5,
     "We ship to the 50 US states and Puerto Rico. We don't ship internationally yet."),
    ("1010", "Our return policy", "Returns", "2024-01-15", "2026-03-19", 3800, 260, 31,
     "You can return most items within 30 days of delivery. Opened items can be returned if they're unused and in their original packaging. Final sale items can't be returned. Related: {1011}"),
    ("1011", "How do I start a return?", "Returns", "2024-01-15", "2026-03-19", 2900, 215, 19,
     "Go to Orders in your account, choose the item and select Start a return. We email a prepaid return label within 30 minutes."),
    ("1012", "When will I get my refund?", "Returns", "2024-01-15", "2026-06-15", 2200, 150, 18,
     "Refunds go back to your original payment method within 5 to 7 business days after we receive the item."),
    ("1013", "Holiday gift returns", "Returns", "2025-11-15", "2025-11-15", 300, 22, 2,
     "Gifts bought between November 1 and December 24 can be returned until January 31."),
    ("1020", "Resetting your password", "Account", "2024-04-02", "2025-10-08", 1500, 98, 14,
     "On the sign-in screen, tap Forgot password below the Sign in button. Enter your email and we'll send a reset link. The link expires in 1 hour."),
    ("1021", "Changing the email on your account", "Account", "2024-04-02", "2026-07-08", 520, 35, 4,
     "Go to Account, then Profile, and edit your email. We send a confirmation link to the new address."),
    ("1022", "Deleting your account", "Account", "2024-04-02", "2026-01-12", 210, 14, 2,
     "Email privacy@harborpine.example from the address on your account and we'll delete your account within 30 days."),
    ("1030", "Which payment methods do you accept?", "Payments", "2024-01-15", "2026-06-15", 980, 70, 6,
     "We accept Apple Pay, Visa, Mastercard, American Express and PayPal."),
    ("1031", "Tracking your order", "Orders", "2024-09-01", "2025-08-20", 600, 30, 5,
     "Open your shipping confirmation email and select Track package. You can also go to Orders in your account and select the order to see the tracking number. Tracking updates within 24 hours of shipping."),
    ("1032", "How promo codes work", "Payments", "2024-01-15", "2026-03-01", 1400, 90, 12,
     "Enter the code in the Promo code box on the checkout page before you pay. You can use one promo code per order."),
    ("1033", "Buying a gift card", "Payments", "2024-05-01", "2026-08-05", 450, 30, 3,
     "Gift cards are sold as digital cards only, in amounts from $25 to $500. They arrive by email and never expire."),
    ("1034", "Checking your gift card balance", "Payments", "2024-05-01", "2026-08-05", 380, 25, 3,
     "Enter the gift card number on the Gift card balance page to see what's left. Related: {1033}"),
    ("1035", "Assembling the Cove bed frame", "Assembly", "2025-02-01", "2025-06-11", 800, 14, 31,
     "Lay out all parts and check them against the parts list. Attach the side rails to the headboard with the long bolts. Fit the center beam, then the slats. Tighten every bolt once the frame is level."),
    ("1036", "Assembling the Arlo dining chairs", "Assembly", "2025-02-01", "2025-06-11", 420, 30, 4,
     "Attach the back legs to the seat with the four short bolts, then the front legs. Tighten the bolts after the chair stands level."),
    ("1037", "Hanging the Arlo mirror", "Assembly", "2025-03-10", "2025-03-10", 90, 2, 5,
     "Use the two wall anchors in the box. Mark the holes 24 inches apart, drill, insert the anchors and hang the mirror on the D-rings."),
    ("1038", "Attaching legs to your sofa", "Assembly", "2024-06-01", "2025-07-01", 700, 50, 6,
     "Turn the sofa on its back on a soft surface. Screw each leg into the threaded plate by hand until snug. Don't use tools on the legs."),
    ("1040", "Reporting a damaged item", "Damage and warranty", "2024-01-15", "2026-02-02", 700, 45, 6,
     "If your item arrives damaged, report it within 7 days of delivery. Send photos of the item and the box from Orders in your account and we'll replace or refund it."),
    ("1041", "Returning a damaged item", "Damage and warranty", "2024-01-15", "2025-12-01", 450, 28, 4,
     "Damaged items can be returned for a full refund if you contact us within 14 days of delivery. Start the return from Orders and choose Arrived damaged as the reason."),
    ("1042", "Furniture warranty", "Damage and warranty", "2024-01-15", "2025-10-20", 560, 38, 4,
     "Our furniture carries a 2-year warranty against defects in materials and workmanship. Normal wear and accidental damage aren't covered."),
    ("1050", "Planning a room with Design+ Room Planner", "Design+", "2024-08-01", "2025-11-04", 120, 6, 1,
     "Open Design+ and select Room Planner. Enter your room dimensions, then drag furniture from the catalog onto the floor plan. Save your plan to share it."),
    ("1051", "What is Design+?", "Design+", "2024-08-01", "2026-07-02", 260, 17, 2,
     "Design+ is our styling membership: a 30-day free trial, then $9 a month, with a personal stylist chat and member pricing."),
    ("1060", "Holiday 2024 shipping cutoffs", "Shipping", "2024-11-01", "2024-11-01", 0, 0, 0,
     "Order by December 16, 2024 for standard delivery before Christmas, or December 20, 2024 with express shipping."),
    ("1061", "Caring for linen bedding", "Product care", "2023-05-14", "2023-05-14", 300, 21, 2,
     "Wash linen bedding in cold water on a gentle cycle. Don't use bleach. Linen softens with every wash."),
    ("1062", "Caring for oak furniture", "Product care", "2024-01-15", "2025-11-30", 650, 44, 5,
     "Wipe oak furniture with a soft damp cloth and dry it right away. Avoid harsh cleaners and direct heat."),
    ("1063", "Caring for walnut furniture", "Product care", "2024-01-15", "2025-11-30", 480, 33, 3,
     "Dust walnut furniture with a dry cloth and oil it with furniture oil every 6 months."),
    ("1064", "Caring for wool rugs", "Product care", "2024-01-15", "2025-04-22", 520, 36, 4,
     "Vacuum wool rugs weekly without the beater bar. Blot spills right away with a clean cloth."),
    ("1065", "Outdoor furniture in winter", "Product care", "2024-10-01", "2025-10-01", 340, 24, 3,
     "Cover outdoor furniture or store it indoors when temperatures drop below freezing. Let cushions dry fully before storing."),
    ("1070", "Contacting customer support", "Getting help", "2024-01-15", "2026-04-20", 1100, 70, 9,
     "Chat with Pine, our assistant, any time from the Help button, or email support@harborpine.example. Our team replies within 24 hours."),
    ("1071", "Business hours", "Getting help", "2024-01-15", "2026-04-20", 400, 26, 3,
     "Our support team works Monday to Saturday, 8 a.m. to 6 p.m. Arizona time."),
    ("1072", "Ordering for a business", "Getting help", "2025-01-20", "2025-01-20", 150, 10, 1,
     "Businesses can order through our trade program. Apply on the Trade page for volume pricing."),
    ("1073", "Delivery of large furniture", "Shipping", "2024-01-15", "2025-08-01", 760, 52, 6,
     "Large furniture is delivered by freight to the room of your choice. The carrier calls you to book a 4-hour window."),
    ("1074", "Missing parts or hardware", "Damage and warranty", "2024-01-15", "2025-08-01", 590, 40, 5,
     "If a part or hardware bag is missing, tell us the item and part number from the parts list and we'll ship it free within 5 business days."),
    ("1075", "Price changes after you order", "Payments", "2024-01-15", "2025-05-09", 330, 20, 3,
     "Prices can change after you place an order. We don't adjust past orders for later price changes."),
]
STALE_EXTRA = [  # drafts and another locale; not audited with en-US
    ("2001", "Ordering fabric swatches", "Product care", "en-US", "draft", "2026-10-01", "2026-10-01", 0, 0, 0, "Swatches are coming soon."),
    ("2002", "Gift wrapping", "Orders", "en-US", "draft", "2026-09-20", "2026-09-20", 0, 0, 0, "Draft: gift wrap options."),
    ("3001", "Comment suivre ma commande ?", "Orders", "fr-CA", "published", "2024-06-01", "2026-05-04", 210, 15, 1,
     "Ouvrez le courriel de confirmation d'expédition et sélectionnez Suivre le colis."),
    ("3002", "Notre politique de retour", "Returns", "fr-CA", "published", "2024-06-01", "2026-03-19", 160, 11, 1,
     "Vous pouvez retourner la plupart des articles dans les 30 jours suivant la livraison."),
    ("3003", "Réinitialiser votre mot de passe", "Account", "fr-CA", "published", "2024-06-01", "2026-07-08", 90, 6, 1,
     "Sur l'écran de connexion, touchez Mot de passe oublié."),
]


def slug(t):
    return "".join(c if c.isalnum() else "-" for c in t.lower()).strip("-").replace("--", "-")


def build_stale(world):
    rng, ts = world.rng, world.ts
    out = world.out / "stale"
    url = {a[0]: f"{HELP}{a[0]}-{slug(a[1])}" for a in STALE_ARTICLES + [(e[0], e[1]) for e in STALE_EXTRA]}
    rows = []
    for a in STALE_ARTICLES:
        aid, title, section, created, updated, views, yes, no, body = a
        rows.append({"article_id": aid, "title": title, "url": url[aid], "section": section, "locale": "en-US", "status": "published",
                     "created_at": created, "last_updated": updated, "views_90d": views, "helpful_yes": yes, "helpful_no": no,
                     "body": __import__("re").sub(r"\{(\d+)\}", lambda m: url[m.group(1)], body)})
    for e in STALE_EXTRA:
        aid, title, section, loc, status, created, updated, views, yes, no, body = e
        rows.append({"article_id": aid, "title": title, "url": url[aid], "section": section, "locale": loc, "status": status,
                     "created_at": created, "last_updated": updated, "views_90d": views, "helpful_yes": yes, "helpful_no": no, "body": body})
    world.write_csv("articles.csv", rows, list(rows[0]), out=out)
    changes = [
        ("2025-11-15", "Holiday gift returns", "Standard 30-day window for gifts", "Gifts bought Nov 1 to Dec 24 returnable until Jan 31"),
        ("2026-02-15", "Express shipping price", "$19.95", "$24.95"),
        ("2026-03-02", "Self-serve delivery address changes", "Contact support to change an address", "Edit delivery address in Orders until Packed"),
        ("2026-04-01", "Free standard shipping threshold", "Free on orders over $50", "Free on orders over $75"),
        ("2026-06-30", "Design+ Room Planner", "Room Planner available in Design+", "Room Planner removed from Design+"),
        ("2026-08-01", "Gift cards", "Physical and digital gift cards", "Digital gift cards only"),
    ]
    world.write_csv("product_changes.csv", [dict(zip(["date", "change", "old_value", "new_value"], c)) for c in changes],
                    ["date", "change", "old_value", "new_value"], out=out)
    custs = list(world.customers)
    rng.shuffle(custs)
    asks = {"order_status": [("Where is my order? It's been 4 days.", "1001"), ("Has my order shipped yet?", "1002")],
            "returns": [("How do I return a chair?", "1011"), ("Can I return an opened lamp?", "1010")],
            "refund": [("When will my refund arrive?", "1012")],
            "shipping_costs": [("How much is shipping on a $60 order?", "1006"), ("What does express cost?", "1005")],
            "account_login": [("How do I change my account email?", "1021")], "discount_codes": [("Where do I put my promo code?", "1032")],
            "damage": [("My lamp arrived cracked.", "1040"), ("The bookshelf is missing a hardware bag.", "1074")],
            "assembly": [("How do I put the dining chairs together?", "1036"), ("How do the sofa legs attach?", "1038")],
            "product_care": [("How do I clean the oak table?", "1062"), ("How should I care for my wool rug?", "1064"), ("How do I oil my walnut shelf?", "1063")],
            "address": [("How do I change my delivery address?", "1003")]}
    tickets, n = [], [9100]
    for _ in range(150):
        reason = rng.choice(list(asks))
        q, aid = rng.choice(asks[reason])
        link = rng.random() < 0.55
        n[0] += 1
        reply = (f"Here's our guide: {url[aid]}" if link else "Thanks for reaching out, here's how that works.") + " Let me know if anything is unclear."
        tickets.append({"ticket_id": str(n[0]), "created_at": ts(rand_day(rng, W90), rng.randint(8 * 60, 18 * 60)), "contact_reason": reason,
                        "first_message": q, "agent_replies": reply,
                        "customer_follow_up": rng.choice(["Thanks, that worked.", "Got it, thank you!", ""]), "reopened": "false"})
    pw = [("I can't log in and need to reset my password.", f"You can reset it here: {url['1020']}",
           "The article says to tap Forgot password below the Sign in button, but in the app there's nothing there. It's at the top of the screen now.", "true"),
          ("Password reset help please", f"Here's the guide: {url['1020']}",
           "That article doesn't match the app anymore, the Forgot password link isn't under the Sign in button.", "true"),
          ("How do I reset my password in the app?", f"Here's how: {url['1020']} || You're right, that article shows the old sign-in screen. Forgot password is at the top of the screen in the current app.",
           "Found it at the top, thanks.", "false")]
    for first, reply, follow, reo in pw:
        n[0] += 1
        tickets.append({"ticket_id": str(n[0]), "created_at": ts(rand_day(rng, (date(2026, 9, 1), W90[1])), rng.randint(8 * 60, 18 * 60)),
                        "contact_reason": "account_login", "first_message": first, "agent_replies": reply, "customer_follow_up": follow, "reopened": reo})
    tickets.sort(key=lambda t: t["created_at"])
    for i, t in enumerate(tickets):
        t["ticket_id"] = str(9101 + i)
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    pub = [r for r in rows if r["locale"] == "en-US" and r["status"] == "published"]
    stats = {"exported_at": "2026-10-26T06:00:00-07:00", "articles_total": len(rows),
             "published_by_locale": dict(Counter(r["locale"] for r in rows if r["status"] == "published")),
             "drafts": sum(1 for r in rows if r["status"] == "draft")}
    world.write_text(out / "help_center_stats.json", json.dumps(stats, indent=2) + "\n")
    shares = sorted(r["helpful_no"] / (r["helpful_yes"] + r["helpful_no"]) for r in pub if r["helpful_yes"] + r["helpful_no"] > 0)
    median = shares[len(shares) // 2] if len(shares) % 2 else (shares[len(shares) // 2 - 1] + shares[len(shares) // 2]) / 2
    links = Counter(aid for t in tickets for aid in url if url[aid] in t["agent_replies"])
    views = {r["article_id"]: r["views_90d"] for r in pub}
    verdicts = {"update": ["1004", "1020", "1035"], "merge": ["1031"], "retire": ["1050", "1060"], "needs fact": ["1040", "1041"]}
    return {
        "window": [W90[0].isoformat(), W90[1].isoformat()], "articles_total": len(rows), "published_en_us": len(pub),
        "drafts": stats["drafts"], "fr_ca": stats["published_by_locale"].get("fr-CA"), "tickets": len(tickets), "changes": len(changes),
        "median_not_helpful_share": round(median, 3), "cove_not_helpful_share": round(31 / 45, 3),
        "verdicts": verdicts, "views_per_verdict": {v: sum(views[a] for a in ids) for v, ids in verdicts.items()},
        "views_update_merge_retire": sum(views[a] for v in ("update", "merge", "retire") for a in verdicts[v]),
        "ticket_links": dict(links),
        "findings": {
            "1004 Shipping rates and delivery times": "update: states free over $50 (changed to $75 on 2026-04-01) and express $19.95 (changed to $24.95 on 2026-02-15); last updated 2025-12-10; contradicts 1005 and 1006",
            "1020 Resetting your password": "update: 3 tickets linked it and said the Forgot password link is no longer below Sign in (not in change list)",
            "1035 Assembling the Cove bed frame": f"update: not-helpful share 69% (31 of 45) vs help center median {median:.0%}",
            "1031 Tracking your order": "merge into 1001 How do I track my order? (same sentences; 1001 has 4200 views vs 600)",
            "1040/1041": "needs fact: damage reporting window 7 days vs 14 days; change list silent",
            "1050 Design+ Room Planner": "retire: Room Planner removed 2026-06-30",
            "1060 Holiday 2024 shipping cutoffs": "retire: orphan, 0 views, no ticket or article links",
        },
        "decoys_keep": {"1061 Caring for linen bedding": "last updated 2023-05-14, no evidence: keep", "1037 Hanging the Arlo mirror": "5 of 7 not helpful but under 20 votes: keep",
                        "1005 Express shipping / 1006 Do you offer free shipping?": "correct side of the contradictions: keep",
                        "1033 Buying a gift card": "updated after the 2026-08-01 change and matches it: keep",
                        "1013 Holiday gift returns": "matches the 2025-11-15 change: keep"},
    }


# ============================================================== help-center-search-failure-analysis

SEARCH_ARTICLES = [
    ("4001", "How do I track my order?", "Orders", "track, tracking, order status, where is my order", "Find tracking in your shipping email or under Orders."),
    ("4002", "Our return policy", "Returns", "return, returns, return window", "Return most items within 30 days of delivery."),
    ("4003", "How do I start a return?", "Returns", "return label, start return", "Start a return from Orders and print the prepaid label."),
    ("4004", "Shipping costs and delivery times", "Shipping", "shipping, cost, delivery, express", "Free standard shipping over $75; express is $24.95."),
    ("4005", "Checking your gift card balance", "Payments", "gift card, balance", "Enter the card number on the Gift card balance page."),
    ("4006", "Assembly guides for furniture", "Assembly", "assembly, instructions, manual, assemble", "Step-by-step assembly guides for beds, tables and chairs."),
    ("4007", "Attaching legs to your sofa", "Assembly", "sofa, legs, feet", "Screw each sofa leg into the threaded plate by hand."),
    ("4008", "Refunds to your original payment method", "Returns", "refund, payment, card", "Refunds post 5 to 7 business days after we receive the item."),
    ("4009", "Resetting your password", "Account", "password, reset, sign in", "Use Forgot password on the sign-in screen."),
    ("4010", "Changing the email on your account", "Account", "email, account, profile", "Edit your email under Account, then Profile."),
    ("4011", "How promo codes work", "Payments", "promo, code, discount, coupon", "Enter one promo code per order at checkout."),
    ("4012", "Caring for oak furniture", "Product care", "oak, clean, care", "Wipe with a soft damp cloth and dry right away."),
    ("4013", "Caring for wool rugs", "Product care", "rug, wool, stain, clean", "Vacuum weekly and blot spills right away."),
    ("4014", "Delivery of large furniture", "Shipping", "freight, delivery, furniture", "Freight carriers call to book a 4-hour window."),
    ("4015", "Missing parts or hardware", "Assembly", "missing parts, hardware, screws", "Tell us the part number and we ship it free."),
    ("4016", "Changing the delivery address on an order", "Orders", "address, delivery address, change address", "Edit the delivery address in Orders until Packed."),
    ("4017", "Furniture warranty", "Damage and warranty", "warranty, defect, repair", "2-year warranty on materials and workmanship."),
    ("4018", "Which payment methods do you accept?", "Payments", "payment, apple pay, paypal", "Apple Pay, Visa, Mastercard, Amex and PayPal."),
]


SEARCH_REASON = {"track my order": "order_status", "return policy": "returns", "shipping cost": "shipping", "gift card balance": "gift_cards",
                 "assembly instructions": "assembly", "cancel order": "orders", "couch legs": "assembly", "where is my refund": "refunds", "price match": "pricing"}
SUBJECTS = ["Question", "Help please", "Order question", "Need help", "Hi", "Quick question", "Support request", "Re: your order", "Issue"]


def build_search(world):
    rng = world.rng
    out = world.out / "search"
    world.write_csv("articles.csv", [{"article_id": a, "title": t, "section": s, "keywords": k, "summary": b, "url": f"{HELP}{a}-{slug(t)}"}
                                     for a, t, s, k, b in SEARCH_ARTICLES], ["article_id", "title", "section", "keywords", "summary", "url"], out=out)
    healthy = dict(results=(4, 9), click=0.82, ticket=0.015)
    TERMS = {
        # canonical: (queries {text: (window, prev)}, results, click_p, click article, click pos, ticket_p window, ticket_p prev, ticket messages, verdict)
        "track my order": ({"track my order": (260, 250)}, (5, 9), 0.82, "4001", 1, 0.015, 0.015, ["Where is my order? Tracking hasn't updated."], "healthy"),
        "return policy": ({"return policy": (210, 200)}, (4, 8), 0.84, "4002", 1, 0.015, 0.015, ["Can I return an opened lamp?"], "healthy"),
        "shipping cost": ({"shipping cost": (170, 165)}, (4, 8), 0.83, "4004", 1, 0.015, 0.015, ["How much is shipping to Tucson?"], "healthy"),
        "gift card balance": ({"gift card balance": (85, 80)}, (1, 3), 0.86, "4005", 1, 0.015, 0.015, ["My gift card balance looks wrong."], "healthy"),
        "assembly instructions": ({"assembly instructions": (110, 100), "assembly instrucions": (9, 8), "Assembley instructions": (7, 6)}, (3, 6), 0.85, "4006", 1, 0.25, 0.22,
                                  ["I followed the Cove bed frame assembly guide but step 7 shows a bolt that isn't in the box.",
                                   "The assembly guide for the Cove bed frame skips how the center beam attaches.",
                                   "Assembly instructions for the bed frame don't match the parts I got, the slats are different."], "update article"),
        "cancel order": ({"cancel order": (64, 58)}, None, 0.10, "4016", 2, 0.30, 0.30,
                         ["How do I cancel my order? I ordered the wrong size.", "Please cancel the order I placed this morning.", "I want to cancel an order that hasn't shipped."], "write article"),
        "couch legs": ({"couch legs": (42, 38)}, (0, 0), 0.0, "", 0, 0.05, 0.05, ["How do the legs go on the couch?"], "add synonym"),
        "where is my refund": ({"where is my refund": (58, 55)}, (3, 3), 0.18, "4008", 2, 0.06, 0.06, ["I returned a chair two weeks ago, where is my refund?"], "rename title"),
        "careers": ({"careers": (33, 30)}, (0, 0), 0.0, "", 0, 0.0, 0.0, [""], "not support content"),
        "price match": ({"price match": (27, 0)}, (0, 0), 0.0, "", 0, 0.15, 0.0, ["Do you price match? The sofa is cheaper elsewhere."], "write article"),
    }
    LONG = ["velvet pillow covers", "outdoor rug sizes", "lamp shade replacement", "bed frame weight limit", "how to measure for a rug", "gift wrap",
            "student discount", "warranty claim", "rattan chair care", "dining table extension leaf", "duvet sizes", "pet friendly fabric",
            "order history", "change email", "apartment delivery", "white glove delivery", "missing screws", "change delivery address",
            "apple pay", "promo code", "wool rug stain", "oak table scratch", "freight delivery window", "reset password",
            "express shipping", "return label", "damaged item", "mirror hanging", "linen care", "chair glides", "table leaf storage",
            "bookshelf anchor", "lamp bulb type", "pillow insert", "rug pad", "curtain length", "towel colors", "sheet thread count"]
    no_answer_long = {"student discount", "gift wrap", "towel colors", "curtain length", "pillow insert", "chair glides", "rug pad"}
    custs = list(world.customers)
    rng.shuffle(custs)
    visitors = [f"v_{i:05d}" for i in range(1, 2201)]
    known = {v: custs[i]["id"] for i, v in enumerate(visitors[:1300])}
    other_requesters = custs[1300:1700]
    rows, tickets, sn, tn = [], [], [0], [11000]

    def search(win, query, canon, spec):
        _, res, click_p, art, pos, tp_w, tp_p, tmsgs, _v = spec
        tp = tp_w if win == W28 else tp_p
        d = rand_day(rng, win)
        minute = rng.randint(6 * 60, 22 * 60)
        will_ticket = rng.random() < tp
        vis = rng.choice(visitors[:1300]) if will_ticket else rng.choice(visitors)
        if res is None:
            nres = 0 if rng.random() < 0.9 else 2
        else:
            nres = rng.randint(*res)
        clicked, cpos = "", ""
        if nres and rng.random() < click_p:
            if art and nres >= pos:
                clicked, cpos = art, pos
            else:
                words = {w for w in query.lower().split() if len(w) > 3}
                match = [a[0] for a in SEARCH_ARTICLES if words & set((a[1] + " " + a[3]).lower().replace(",", " ").replace("?", " ").split())]
                if match:
                    clicked, cpos = rng.choice(match), 1
        sn[0] += 1
        rows.append({"search_id": f"s{sn[0]:06d}", "searched_at": world.ts(d, minute), "session_id": f"ses_{rng.randint(1, 10 ** 7):07d}",
                     "visitor_id": vis, "query": query, "result_count": nres, "clicked_article_id": clicked, "click_position": cpos,
                     "locale": "en-US", "_canon": canon})
        if will_ticket:
            tn[0] += 1
            tickets.append({"ticket_id": str(tn[0]), "created_at": world.ts(d, minute + rng.randint(4, 50)), "requester_id": known[vis],
                            "contact_reason": SEARCH_REASON.get(canon, "general"), "first_message": rng.choice(tmsgs)})

    for win in (W28, P28):
        for canon, spec in TERMS.items():
            for q, (nw, npv) in spec[0].items():
                for _ in range(nw if win == W28 else npv):
                    search(win, q, canon, spec)
        for q in LONG:
            spec = ({}, (0, 0) if q in no_answer_long else (2, 6), 0.0 if q in no_answer_long else 0.7, "", 0, 0.01, 0.01, ["I have a question about " + q + "."], "")
            for _ in range(rng.randint(2, 7)):
                search(win, q, "long tail", spec)
        pii_patterns = ["order {o}", "where is {o}", "{o} tracking", "refund {o}", "return {o}"]
        for i in range(15):
            search(win, pii_patterns[i % 5].format(o=order_no(rng)), "long tail (masked)", ({}, (0, 2), 0.3, "", 0, 0.0, 0.0, [""], ""))
        for i in range(6):
            c = rng.choice(custs)
            search(win, c["email"] if i % 2 else f"{c['email']} password", "long tail (masked)", ({}, (0, 1), 0.2, "", 0, 0.0, 0.0, [""], ""))
    for _ in range(140):
        c = rng.choice(other_requesters)
        tn[0] += 1
        d = rand_day(rng, (P28[0], W28[1] + timedelta(days=1)))
        q, a = rng.choice([qa for t in world.QA.values() for qa in t])
        tickets.append({"ticket_id": str(tn[0]), "created_at": world.ts(d, rng.randint(7 * 60, 21 * 60)), "requester_id": c["id"], "contact_reason": "general", "first_message": q})
    rows.sort(key=lambda r: r["searched_at"])
    for i, r in enumerate(rows):
        r["search_id"] = f"s{i + 1:06d}"
    tickets.sort(key=lambda r: r["created_at"])
    fields = ["search_id", "searched_at", "session_id", "visitor_id", "query", "result_count", "clicked_article_id", "click_position", "locale"]
    world.write_csv("search_log.csv", [{k: r[k] for k in fields} for r in rows], fields, out=out)
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("visitor_map.csv", [{"visitor_id": v, "requester_id": r} for v, r in known.items()], ["visitor_id", "requester_id"], out=out)
    world.write_csv("search_analytics_daily.csv", [{"date": d, "searches": c} for d, c in sorted(Counter(r["searched_at"][:10] for r in rows).items())],
                    ["date", "searches"], out=out)

    tix_by_req = defaultdict(list)
    for t in tickets:
        tix_by_req[t["requester_id"]].append(parse(t["created_at"]))

    def label(r):
        st = parse(r["searched_at"])
        req = known.get(r["visitor_id"])
        ta = bool(req and any(timedelta(0) <= t - st <= timedelta(minutes=60) for t in tix_by_req[req]))
        return int(r["result_count"]) == 0, int(r["result_count"]) > 0 and not r["clicked_article_id"], ta

    def stats(rs):
        lab = [label(r) for r in rs]
        n_ = len(rs)
        return {"searches": n_, "sessions": len({r["session_id"] for r in rs}), "no_result": round(sum(a for a, _, _ in lab) / n_, 3),
                "no_click": round(sum(b for _, b, _ in lab) / n_, 3), "ticket_after": round(sum(c for _, _, c in lab) / n_, 3)} if n_ else {"searches": 0}

    def win_rows(win):
        return [r for r in rows if win[0] <= date.fromisoformat(r["searched_at"][:10]) <= win[1]]

    terms = {}
    for canon, spec in TERMS.items():
        terms[canon] = {"window": stats([r for r in win_rows(W28) if r["_canon"] == canon]), "previous": stats([r for r in win_rows(P28) if r["_canon"] == canon]),
                        "variants_merged": list(spec[0]), "expected_verdict": spec[8]}
    terms["price match"]["new"] = True
    site_w, site_p = stats(win_rows(W28)), stats(win_rows(P28))
    nr_or_ticket = sum(1 for r in win_rows(W28) if label(r)[0] or label(r)[2]) / len(win_rows(W28))
    return {
        "window": [W28[0].isoformat(), W28[1].isoformat()], "previous_window": [P28[0].isoformat(), P28[1].isoformat()],
        "site_window": site_w, "site_previous": site_p, "share_no_result_or_ticket_after": round(nr_or_ticket, 3),
        "unique_queries_window": len({r["query"].lower() for r in win_rows(W28)}),
        "masked_queries_window": sum(1 for r in win_rows(W28) if r["_canon"] == "long tail (masked)"),
        "tickets_in_export": len(tickets), "terms": terms,
        "notes": {"couch legs": "article 4007 'Attaching legs to your sofa' answers it; synonym couch -> sofa",
                  "where is my refund": "article 4008 'Refunds to your original payment method' is in the top 3 results but rarely clicked",
                  "assembly instructions": "typo variants 'assembly instrucions' and 'assembley instructions' merge in; tickets after say the Cove bed frame guide is wrong",
                  "cancel order": "no article covers cancelling", "careers": "job search, not support content", "price match": "new term, no article"},
    }


# ============================================================== macro-audit

MACROS = [
    # id, title, folder, body, actions, created, updated, uses, reason, csat_good, reopen, single_touch
    ("M01", "Return label - how to", "Returns", "You can start a return from Orders in your account: choose the item and select Start a return. We'll email you a prepaid return label within 30 minutes.", "tag:returns; status:solved", "2024-03-01", "2026-03-19", 130, "returns", 0.86, 0.04, 0.90),
    ("M02", "Where is my order - tracking link", "Shipping", "Thanks for reaching out! Your order has shipped. You can follow it with the Track package link in your shipping confirmation email, or under Orders in your account. Tracking updates within 24 hours of each scan.", "tag:wismo; status:solved", "2024-03-01", "2026-05-04", 110, "where_is_my_order", 0.84, 0.05, 0.86),
    ("M03", "WISMO tracking info", "Shipping", "Hi there! Your order has shipped. You can follow it with the Track package link in your shipping confirmation email, or under Orders in your account. Tracking updates within 24 hours of each scan. Have a great day!", "tag:wismo; status:solved", "2025-01-10", "2025-01-10", 35, "where_is_my_order", 0.84, 0.05, 0.85),
    ("M04", "Free shipping threshold", "Shipping", "Good question! Standard shipping is free on orders over $50. Orders under that pay $8.95 for standard shipping.", "tag:shipping_cost", "2024-03-01", "2025-12-01", 48, "shipping_cost", 0.83, 0.05, 0.70),
    ("M05", "Damaged item - store credit offer", "Damage", "We're sorry your item arrived damaged. We can offer you store credit for the full amount, which you can use on any future order.", "tag:damaged", "2025-06-01", "2025-06-01", 60, "damaged_item", 0.45, 0.07, 0.40),
    ("M06", "Damaged item - replacement", "Damage", "We're so sorry it arrived damaged. Please reply with a photo of the item and the box, and we'll ship a replacement right away at no cost.", "tag:damaged", "2024-03-01", "2026-02-02", 50, "damaged_item", 0.86, 0.06, 0.30),
    ("M07", "Password reset steps", "Account", "To reset your password, tap Forgot password below the Sign in button and follow the email link. The link expires in 1 hour.", "tag:account", "2024-03-01", "2025-10-08", 55, "password_reset", 0.80, 0.25, 0.55),
    ("M08", "Refund approved", "Billing", "Your refund has been approved. It will go back to your original payment method within 5 to 7 business days.", "tag:refund; status:solved", "2024-03-01", "2026-06-15", 70, "refund_request", 0.88, 0.04, 0.90),
    ("M09", "Wholesale inquiry - route to Sales", "Admin", "", "tag:wholesale; group:Sales; status:solved", "2025-02-01", "2025-02-01", 40, "wholesale", 0.80, 0.03, 0.90),
    ("M10", "Design+ Room Planner help", "Design+", "To plan your room, open Design+ and select Room Planner, then drag furniture onto your floor plan.", "tag:design_plus", "2024-08-01", "2025-11-04", 3, "design_plus", 0.80, 0.05, 0.60),
    ("M11", "Holiday 2024 shipping cutoffs", "Shipping", "Order by December 16, 2024 for standard delivery before Christmas.", "tag:holiday", "2024-11-01", "2024-11-01", 0, "", 0, 0, 0),
    ("M12", "COVID delivery delays", "Shipping", "Due to COVID-19, deliveries may take longer than usual. Thank you for your patience.", "tag:delay", "2020-04-01", "2021-02-01", 0, "", 0, 0, 0),
    ("M13", "Black Friday 2025 promo", "Promotions", "Use code BF25 for 25% off through November 30, 2025.", "tag:promo", "2025-11-20", "2025-11-20", 0, "", 0, 0, 0),
    ("M15", "Discount code not working", "Promotions", "Sorry the code isn't working. Codes can't be combined and some exclude sale items. Send me the code and I'll check it for you.", "tag:discount", "2024-03-01", "2026-03-01", 40, "discount_code", 0.82, 0.06, 0.55),
    ("M16", "Shipping cost by region", "Shipping", "Shipping to Alaska and Hawaii takes 7 to 10 business days with a flat $49 surcharge.", "tag:shipping_cost", "2025-01-22", "2026-01-22", 18, "shipping_cost", 0.84, 0.05, 0.70),
    ("M17", "Product care - wood", "Product care", "Wipe wood furniture with a soft damp cloth and dry it right away. Avoid harsh cleaners.", "tag:product_care", "2024-03-01", "2025-11-30", 12, "product_question", 0.85, 0.05, 0.75),
    ("M18", "Order address change", "Orders", "I can help with that. You can change the delivery address in Orders until the order shows Packed. If it's already packed, reply here and I'll check with the carrier.", "tag:address", "2024-03-01", "2026-03-05", 45, "address_change", 0.83, 0.06, 0.40),
    ("M19", "Express shipping price", "Shipping", "Express shipping is $24.95 and arrives in 2 business days.", "tag:shipping_cost", "2024-03-01", "2026-02-20", 32, "shipping_cost", 0.84, 0.05, 0.65),
    ("M20", "Missing item in package", "Orders", "Sorry something is missing. Please tell me which item and we'll check the packing record and send it out.", "tag:missing_item", "2024-03-01", "2025-08-01", 34, "missing_item", 0.82, 0.07, 0.40),
]
MACRO_INACTIVE = ("M14", "Returns - 14 day window (old)", "Returns", "Items can be returned within 14 days of delivery.", "tag:returns", "2022-01-01", "2023-01-15")
NO_MACRO = {"returns": 44, "where_is_my_order": 40, "shipping_cost": 40, "damaged_item": 40, "password_reset": 44, "refund_request": 40,
            "discount_code": 40, "address_change": 40, "product_question": 45, "missing_item": 40}


def build_macro(world):
    rng = world.rng
    out = world.out / "macro"
    agents = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
    tickets, usage, n = [], [], [12000]
    good_base = 0.85
    reopen_base = 0.07

    def group(reason, k, good, reopen, st, macros):
        """Exact quotas, so each macro's outcomes are what the spec says."""
        n_reo = round(k * reopen)
        n_resp = round(k * 0.5)
        n_good = round(n_resp * good)
        n_st = min(k - n_reo, round(k * st))
        reo = [True] * n_reo + [False] * (k - n_reo)
        rng.shuffle(reo)
        not_reo = [i for i in range(k) if not reo[i]]
        st_set = set(rng.sample(not_reo, n_st))
        resp = rng.sample(range(k), n_resp)
        good_set = set(rng.sample(resp, n_good))
        for i in range(k):
            n[0] += 1
            d = rand_day(rng, W90)
            minute = rng.randint(7 * 60, 19 * 60)
            csat = ""
            if i in resp:
                csat = str(rng.choice([4, 5]) if i in good_set else rng.choice([1, 2, 3]))
            tid = str(n[0])
            tickets.append({"ticket_id": tid, "created_at": world.ts(d, minute), "solved_at": world.ts(d, min(minute + rng.randint(60, 2400), (W90[1] - d).days * 1440 + 1439)), "contact_reason": reason,
                            "channel": rng.choice(["email", "email", "chat", "web"]), "csat": csat, "reopened": "true" if reo[i] else "false",
                            "agent_replies": 1 if i in st_set else rng.randint(2, 4)})
            agent = rng.choice(agents)
            for j, m in enumerate(macros):
                usage.append({"ticket_id": tid, "macro_id": m, "applied_at": world.ts(d, minute + 20 + 30 * j), "agent": agent})

    for m in MACROS:
        mid, uses, reason, good, reo, st = m[0], m[7], m[8], m[9], m[10], m[11]
        if uses:
            group(reason, uses, good, reo, st, [mid])
    for reason, k in NO_MACRO.items():
        group(reason, k, good_base, reopen_base, 0.5, [])
    # A few tickets where the address macro came first and the tracking macro last.
    group("where_is_my_order", 10, 0.84, 0.05, 0.3, ["M18", "M02"])
    order = sorted(range(len(tickets)), key=lambda i: tickets[i]["created_at"])
    remap = {tickets[i]["ticket_id"]: str(12001 + j) for j, i in enumerate(order)}
    tickets = [tickets[i] for i in order]
    for t in tickets:
        t["ticket_id"] = remap[t["ticket_id"]]
    for u in usage:
        u["ticket_id"] = remap[u["ticket_id"]]
    usage.sort(key=lambda u: u["applied_at"])
    mrows = [{"macro_id": m[0], "title": m[1], "folder": m[2], "body": m[3], "actions": m[4], "active": "true", "created_at": m[5], "updated_at": m[6]} for m in MACROS]
    i = MACRO_INACTIVE
    mrows.append({"macro_id": i[0], "title": i[1], "folder": i[2], "body": i[3], "actions": i[4], "active": "false", "created_at": i[5], "updated_at": i[6]})
    mrows.sort(key=lambda r: r["macro_id"])
    world.write_csv("macros.csv", mrows, list(mrows[0]), out=out)
    world.write_csv("macro_usage.csv", usage, list(usage[0]), out=out)
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("product_changes.csv", [
        {"date": "2026-02-15", "change": "Express shipping price", "old_value": "$19.95", "new_value": "$24.95"},
        {"date": "2026-04-01", "change": "Free standard shipping threshold", "old_value": "Free on orders over $50", "new_value": "Free on orders over $75"},
        {"date": "2026-05-12", "change": "Mobile app 5.0 sign-in screen", "old_value": "Forgot password below the Sign in button", "new_value": "Forgot password at the top of the sign-in screen"},
        {"date": "2026-06-30", "change": "Design+ Room Planner", "old_value": "Room Planner available in Design+", "new_value": "Room Planner removed"},
    ], ["date", "change", "old_value", "new_value"], out=out)
    world.write_csv("ai_sources.csv", [
        {"source": "How do I return an item?", "text": "Start a return from Orders in your account. Choose the item and select Start a return; we email a prepaid label within 30 minutes."},
        {"source": "Shipping costs", "text": "Standard shipping is free on orders over $75 and $8.95 otherwise. Express is $24.95."},
        {"source": "How do I clean wood furniture?", "text": "Wipe with a soft damp cloth and dry right away."},
    ], ["source", "text"], out=out)

    by_ticket = defaultdict(list)
    for u in usage:
        by_ticket[u["ticket_id"]].append(u)
    last = {tid: max(us, key=lambda u: u["applied_at"])["macro_id"] for tid, us in by_ticket.items()}
    tmap = {t["ticket_id"]: t for t in tickets}

    def outcome(ts_):
        resp = [t for t in ts_ if t["csat"]]
        return {"tickets": len(ts_), "csat_responses": len(resp), "csat": round(sum(int(t["csat"]) >= 4 for t in resp) / len(resp), 3) if resp else None,
                "reopen": round(sum(t["reopened"] == "true" for t in ts_) / len(ts_), 3) if ts_ else None}

    res = {}
    for m in MACROS:
        mid, reason = m[0], m[8]
        used = [tid for tid, us in by_ticket.items() if any(u["macro_id"] == mid for u in us)]
        r = {"uses": sum(1 for u in usage if u["macro_id"] == mid), "tickets": len(used)}
        if r["uses"] >= 30:
            mine = [tmap[t] for t in used if last[t] == mid]
            base = [t for t in tickets if t["contact_reason"] == reason and not any(u["macro_id"] == mid for u in by_ticket.get(t["ticket_id"], []))]
            r["last_macro"], r["baseline"] = outcome(mine), outcome(base)
            if r["last_macro"]["csat"] is not None and r["baseline"]["csat"] is not None and r["baseline"]["tickets"] >= 30 and r["baseline"]["csat_responses"] >= 10:
                r["csat_gap_points"] = round((r["last_macro"]["csat"] - r["baseline"]["csat"]) * 100, 1)
                r["reopen_ratio"] = round(r["last_macro"]["reopen"] / r["baseline"]["reopen"], 2) if r["baseline"]["reopen"] else None
            else:
                r["outcome_check"] = "low sample (baseline under minimums)"
            ts_ = [tmap[t] for t in used]
            r["single_touch_share"] = round(sum(t["agent_replies"] == 1 and t["reopened"] == "false" for t in ts_) / len(ts_), 3)
        res[f"{mid} {m[1]}"] = r
    verdicts = {"retire": ["M10", "M11", "M12", "M13"], "merge": ["M03"], "rewrite": ["M04", "M05", "M07"], "hand to AI agent": ["M01", "M02"],
                "automate": ["M09"], "low sample": ["M16", "M17"], "keep": ["M06", "M08", "M15", "M18", "M19", "M20"]}
    return {
        "window": [W90[0].isoformat(), W90[1].isoformat()], "macros_active": len(MACROS), "macros_inactive": 1, "usage_rows": len(usage),
        "tickets": len(tickets), "tickets_with_macro": len(by_ticket), "per_macro": res, "expected_verdicts": verdicts,
        "notes": {"M04": "body says free over $50; changed to $75 on 2026-04-01; updated 2025-12-01 -> rewrite",
                  "M07": "body says Forgot password below Sign in (changed 2026-05-12) and reopen rate about 3x baseline -> rewrite",
                  "M05": "CSAT far below damaged_item baseline -> rewrite", "M03": "near-identical body to M02, fewer uses -> merge into M02",
                  "M01": "single-touch, answers a question, already covered by AI source 'How do I return an item?' -> hand to AI agent",
                  "M02": "single-touch, answers a question, not covered by AI sources -> hand to AI agent",
                  "M08": "single-touch but refund approval requires a person -> keep, not AI", "M09": "only sets tag, group, status; single-touch -> automate",
                  "M10": "Room Planner removed 2026-06-30 -> retire", "M11-M13": "active, 0 uses -> retire", "M14": "inactive, not graded",
                  "M19": "express $24.95 is current (updated after the change) -> keep"},
    }


# ============================================================== shared reason bank (taxonomy and tagging)

REASONS = {
    # key: (category, name, weight, phrasings, reply)
    "track_order": ("Orders and delivery", "track an order", 13, [
        "Where is my order {o}? It hasn't arrived yet.", "Can you tell me when my {p} will arrive?", "My tracking hasn't updated in {n} days, where is my package?",
        "Has my order shipped yet? I ordered the {p} last week.", "I need an update on order {o}, the delivery estimate passed.", "when is my {p} coming"],
        "Your order is on its way. The latest scan shows it at the local carrier facility and it should arrive within 2 business days."),
    "missing_package": ("Orders and delivery", "report a missing package", 4, [
        "Tracking says my package was delivered but it's not here.", "The {p} shows delivered yesterday but I never got it.",
        "Carrier marked order {o} as delivered, nothing at my door.", "Package marked delivered is missing, checked with neighbors too."],
        "I'm sorry it's missing. I've opened a claim with the carrier and we'll ship a replacement if it isn't found within 3 business days."),
    "change_address": ("Orders and delivery", "change a delivery address", 4, [
        "I need to change the shipping address on order {o}.", "Can I send my {p} to my work address instead?",
        "I moved, please update the delivery address on my order.", "Typo in my address on the order I just placed, can you fix it?"],
        "Done, I've updated the delivery address on your order."),
    "cancel_order": ("Orders and delivery", "cancel an order", 4, [
        "Please cancel my order {o}, I ordered the wrong size.", "I'd like to cancel the {p} I ordered this morning.",
        "How do I cancel an order that hasn't shipped?", "Cancel my order please, found it cheaper elsewhere."],
        "Your order is cancelled and the refund is on its way to your original payment method."),
    "reschedule_delivery": ("Orders and delivery", "reschedule a freight delivery", 2, [
        "The delivery team wants to come Thursday, can we move it to Saturday?", "I need to reschedule the delivery of my {p}.",
        "Can I pick a different delivery window for my furniture?"],
        "I've asked the freight carrier to call you to book a new delivery window."),
    "start_return": ("Returns and refunds", "start a return", 9, [
        "I want to return the {p}, it doesn't fit the space.", "How do I send back the {p}?", "Can I return an item I bought {n} days ago?",
        "I'd like a return label for my {p}.", "need to return the {p}, how does it work"],
        "I've emailed you a prepaid return label. Drop the package at any carrier location."),
    "refund_status": ("Returns and refunds", "check a refund status", 5, [
        "I returned the {p} two weeks ago, where is my refund?", "When will my refund show up on my card?",
        "Your warehouse got my return, but no refund yet.", "Still waiting on the refund for order {o}."],
        "Your refund was issued today and should reach your card within 5 to 7 business days."),
    "exchange_item": ("Returns and refunds", "exchange an item", 3, [
        "Can I swap the {p} for a different color?", "I'd like to exchange my rug for the larger size.", "Exchange the {p} for the walnut finish please."],
        "I've set up the exchange. Send the original back with the label we emailed and the new one ships right away."),
    "return_gift": ("Returns and refunds", "return a gift", 2, [
        "I got the {p} as a gift, can I return it without the receipt?", "How do I return a wedding gift from your registry?",
        "Someone sent me a gift and I'd like store credit instead."],
        "Gift returns get store credit. I've emailed you a return label."),
    "damaged_item": ("Damaged and defective items", "report a damaged item", 6, [
        "My {p} arrived with a crack on the side.", "The box was crushed and the {p} is scratched.", "The {p} came broken, what do I do?",
        "Arrived damaged: one leg of the {p} is snapped."],
        "I'm sorry it arrived damaged. A replacement is on its way at no cost."),
    "missing_parts": ("Damaged and defective items", "report missing parts", 3, [
        "The {p} is missing the hardware bag.", "Only 3 of the 4 legs came in the box for my {p}.", "Some screws are missing from the {p} kit."],
        "I've shipped the missing parts free. They'll arrive within 5 business days."),
    "warranty_repair": ("Damaged and defective items", "claim a warranty repair", 2, [
        "The {p} I bought last year has a wobbly leg now, is it under warranty?", "The finish on my {p} is peeling after 8 months, warranty?",
        "Can you repair the recliner mechanism under warranty?"],
        "That's covered by our 2-year warranty. We'll send a technician or a replacement part."),
    "product_care": ("Product questions", "ask how to care for a product", 4, [
        "How do I clean the {p}?", "Can the {p} go in the washing machine?", "What should I use to polish the {p}?", "Is the {p} okay outside in the rain?"],
        "Here are the care steps for that item: wipe with a soft damp cloth and dry it right away."),
    "product_dimensions": ("Product questions", "check product dimensions", 3, [
        "What are the exact dimensions of the {p}?", "Will the {p} fit through a 30 inch door?", "How tall is the {p} with the legs on?"],
        "The full dimensions are on the product page under Specifications."),
    "stock_availability": ("Product questions", "check stock availability", 3, [
        "When will the {p} be back in stock?", "Is the {p} available in white?", "Do you have the {p} in stock for delivery this month?"],
        "It's due back in stock in about 3 weeks. Select Notify me on the product page."),
    "assembly_help": ("Product questions", "get assembly help", 3, [
        "I'm stuck on step 6 of assembling the {p}.", "The instructions for the {p} don't make sense, which bolt goes where?",
        "How long does it take to assemble the {p}?"],
        "Use the two long bolts for the side rails. Here's the assembly guide with pictures."),
    "promo_code": ("Payments and promotions", "fix a promo code", 4, [
        "My promo code isn't working at checkout.", "The code WELCOME10 says invalid.", "I forgot to add my discount code, can you apply it?",
        "Why won't my coupon apply to the {p}?"],
        "That code excludes sale items. I've applied 10% off to your order instead."),
    "dispute_charge": ("Payments and promotions", "dispute a charge", 3, [
        "I was charged twice for order {o}.", "There's a charge from you I don't recognize.", "You charged me more than the checkout total."],
        "The second charge was a pending authorization and it will drop off within 3 business days."),
    "gift_card_balance": ("Payments and promotions", "check a gift card balance", 3, [
        "How much is left on my gift card?", "My gift card balance looks wrong.", "Can I check a gift card balance without an account?"],
        "Your gift card has $42.50 left. You can check it any time on the Gift card balance page."),
    "price_match": ("Payments and promotions", "ask for a price match", 2, [
        "The {p} is cheaper at another store, do you price match?", "I bought the {p} last week and now it's on sale, can I get the difference?",
        "Do you match competitor prices?"],
        "We don't price match, but I've added a 10% coupon to your account."),
    "reset_password": ("Account", "reset a password", 4, [
        "I can't log in, the reset email never comes.", "Forgot my password and the link expired.", "Password reset isn't working on the app."],
        "I've sent a new reset link. It expires in 1 hour, so use it soon."),
    "update_email": ("Account", "update an account email", 2, [
        "I need to change the email on my account.", "How do I update my login email?", "Please move my account to my new email address."],
        "Go to Account, then Profile, and edit your email. We'll confirm the new address."),
    "delete_account": ("Account", "delete an account", 2, [
        "Please delete my account and data.", "How do I close my Harbor & Pine account?", "I want my account removed."],
        "Your account deletion request is in and will be complete within 30 days."),
    "shipping_cost": ("Shipping information", "ask about shipping costs", 3, [
        "How much is shipping for the {p}?", "Is shipping free over a certain amount?", "Why is shipping so expensive for a lamp?"],
        "Standard shipping is free over $75 and $8.95 otherwise."),
    "international_shipping": ("Shipping information", "ask about international shipping", 2, [
        "Do you ship to Canada?", "Can I order the {p} to the UK?", "Do you deliver to Mexico?"],
        "We ship to the 50 US states and Puerto Rico only for now."),
}


def phrase(rng, key):
    return rng.choice(REASONS[key][3]).format(o=order_no(rng), p=rng.choice(PRODUCTS), n=rng.randint(3, 9))


def pick_reason(rng, keys=None):
    keys = keys or list(REASONS)
    return rng.choices(keys, weights=[REASONS[k][2] for k in keys])[0]


# ============================================================== contact-reason-taxonomy

def build_taxonomy(world):
    rng = world.rng
    out = world.out / "taxonomy"
    custs = list(world.customers)
    rng.shuffle(custs)
    items = []  # ground truth

    def text_for():
        k = pick_reason(rng)
        t = phrase(rng, k)
        second = None
        if rng.random() < 0.09:
            second = pick_reason(rng, [x for x in REASONS if x != k])
            s = phrase(rng, second)
            t = f"{t} Also, {s[0].lower() + s[1:]}"
        if rng.random() < 0.1:
            t += f" Thanks, {rng.choice(custs)['name']}"
        return k, second, t

    tickets, convs, msgs = [], [], []
    tag_of = {"track_order": ["wismo"], "missing_package": ["shipping"], "change_address": ["shipping"], "shipping_cost": ["shipping"],
              "international_shipping": ["shipping"], "start_return": ["returns"], "refund_status": ["refund"], "damaged_item": ["damage"]}
    for i in range(180):
        k, second, t = text_for()
        d = rand_day(rng, W90)
        minute = rng.randint(7 * 60, 21 * 60)
        cid = f"cv_{i + 1:04d}"
        empty = i < 6
        convs.append({"conversation_id": cid, "started_at": world.ts(d, minute), "channel": rng.choice(["widget", "widget", "whatsapp"]), "_k": k, "_second": second, "_empty": empty, "_d": d, "_m": minute, "_t": t})
        msgs.append({"conversation_id": cid, "seq": 1, "sender": "assistant", "text": "Hi! I'm Pine, Harbor & Pine's assistant. How can I help?"})
        if not empty:
            msgs.append({"conversation_id": cid, "seq": 2, "sender": "customer", "text": t})
            msgs.append({"conversation_id": cid, "seq": 3, "sender": "assistant", "text": REASONS[k][4] if rng.random() < 0.6 else "Let me connect you with our team for that."})
    linked = rng.sample([c for c in convs if not c["_empty"]], 40)
    tn = [20000]

    def add_ticket(k, second, t, d, minute, link=""):
        tn[0] += 1
        tags = list(tag_of.get(k, []))
        if k == "track_order" and rng.random() < 0.1:
            tags = ["shipping"]
        tickets.append({"ticket_id": f"T{tn[0]}", "created_at": world.ts(d, minute), "channel": "chat" if link else rng.choice(["email", "email", "web"]),
                        "subject": rng.choice(SUBJECTS) if t else "(no subject)", "first_message": t, "final_reply": REASONS[k][4],
                        "linked_conversation_id": link, "tags": ";".join(tags), "_k": k, "_second": second})

    for c in linked:
        add_ticket(c["_k"], c["_second"], c["_t"], c["_d"], c["_m"] + 15, c["conversation_id"])
    for i in range(320):
        k, second, t = text_for()
        add_ticket(k, second, "" if i < 12 else t, rand_day(rng, W90), rng.randint(7 * 60, 20 * 60))
    misc = rng.sample([t for t in tickets if not t["tags"] and t["first_message"]], 7)
    for t in misc:
        t["tags"] = "misc"
    vip = rng.sample([t for t in tickets if t["first_message"] and t["tags"] != "misc"], 5)
    for t in vip:
        t["tags"] = ";".join(x for x in [t["tags"], "vip"] if x)
    tickets.sort(key=lambda t: t["created_at"])
    for i, t in enumerate(tickets):
        t["ticket_id"] = f"T{20001 + i}"
    convs.sort(key=lambda c: c["started_at"])
    tf = ["ticket_id", "created_at", "channel", "subject", "first_message", "final_reply", "linked_conversation_id", "tags"]
    world.write_csv("tickets.csv", [{k: t[k] for k in tf} for t in tickets], tf, out=out)
    world.write_csv("conversations.csv", [{k: c[k] for k in ["conversation_id", "started_at", "channel"]} for c in convs], ["conversation_id", "started_at", "channel"], out=out)
    msgs.sort(key=lambda m: (m["conversation_id"], m["seq"]))
    world.write_csv("messages.csv", msgs, ["conversation_id", "seq", "sender", "text"], out=out)
    world.write_text(out / "platform_totals.json", json.dumps({"window": [W90[0].isoformat(), W90[1].isoformat()], "helpdesk_tickets": len(tickets),
                                                               "ai_conversations": len(convs)}, indent=2) + "\n")
    linked_ids = {c["conversation_id"] for c in linked}
    pool_items = [(t["_k"], t["_second"]) for t in tickets if t["first_message"]] + [(c["_k"], c["_second"]) for c in convs if not c["_empty"] and c["conversation_id"] not in linked_ids]
    n_items = len(pool_items)
    cat = Counter(REASONS[k][0] for k, _ in pool_items)
    rea = Counter(REASONS[k][1] for k, _ in pool_items)
    tag_stats = {}
    for tag in ["wismo", "shipping", "returns", "refund", "damage", "misc", "vip"]:
        ts_ = [t for t in tickets if tag in t["tags"].split(";") and t["first_message"]]
        c = Counter(REASONS[t["_k"]][1] for t in ts_)
        top, cnt = c.most_common(1)[0]
        tag_stats[tag] = {"tickets": len(ts_), "top_reason": top, "top_share": round(cnt / len(ts_), 2),
                          "expected": "retire" if len(ts_) < 10 else ("maps" if cnt / len(ts_) >= 0.8 else "split")}
    return {
        "window": [W90[0].isoformat(), W90[1].isoformat()], "tickets": len(tickets), "conversations": len(convs),
        "linked_counted_once": len(linked), "dropped_no_customer_text": {"tickets": 12, "conversations": 6, "total": 18},
        "items_after_drop_and_dedupe": n_items, "test_set_approx": n_items // 4, "build_set_approx": n_items - n_items // 4,
        "second_reason_share": round(sum(1 for _, s in pool_items if s) / n_items, 3),
        "planted_reasons": len(REASONS), "planted_categories": len({v[0] for v in REASONS.values()}),
        "category_shares": {k: round(v / n_items, 3) for k, v in cat.most_common()},
        "reason_shares": {k: round(v / n_items, 3) for k, v in rea.most_common()},
        "tags": tag_stats,
    }


# ============================================================== ticket-tagging-audit

TAG_OF = {"track_order": "where_is_my_order", "missing_package": "missing_package", "change_address": "address_change", "cancel_order": "cancel_order",
          "start_return": "return_request", "refund_status": "refund", "exchange_item": "exchange", "damaged_item": "damaged_item",
          "missing_parts": "missing_parts", "product_care": "product_question", "product_dimensions": "product_question",
          "stock_availability": "product_question", "assembly_help": "assembly_help", "promo_code": "promo_code", "dispute_charge": "billing_issue",
          "reset_password": "password_reset", "update_email": "account_change", "shipping_cost": "shipping_cost", "warranty_repair": "warranty_claim",
          "gift_card_balance": None, "price_match": None}
TAG_LIST = [
    ("where_is_my_order", "Customer asks where an order is or when it will arrive", "2023-02-01", "no"),
    ("shipping_delay", "Order is late because of a carrier delay", "2023-11-15", "no"),
    ("missing_package", "Tracking says delivered but the customer doesn't have it", "2023-02-01", "no"),
    ("address_change", "Change the delivery address on an order", "2023-02-01", "no"),
    ("cancel_order", "Cancel an order", "2023-02-01", "no"),
    ("return_request", "Start a return or get a return label", "2023-02-01", "no"),
    ("refund", "Questions about a refund", "2023-02-01", "no"),
    ("refunds", "Refund questions", "2024-06-10", "no"),
    ("exchange", "Exchange an item for another size or color", "2023-02-01", "no"),
    ("damaged_item", "Item arrived damaged or broken", "2023-02-01", "no"),
    ("missing_parts", "Parts or hardware missing from the box", "2023-02-01", "no"),
    ("product_question", "", "2023-02-01", "no"),
    ("assembly_help", "Help assembling furniture", "2023-02-01", "no"),
    ("promo_code", "Promo or discount codes that won't apply", "2023-02-01", "no"),
    ("billing_issue", "Charges, double charges and payment errors", "2023-02-01", "no"),
    ("password_reset", "Can't log in or reset a password", "2023-02-01", "no"),
    ("account_change", "Change account details such as email", "2023-02-01", "no"),
    ("shipping_cost", "Questions about shipping prices", "2023-02-01", "no"),
    ("warranty_claim", "Warranty repairs and claims", "2023-02-01", "no"),
    ("wholesale_inquiry", "Trade and wholesale orders", "2024-01-10", "no"),
    ("covid_delay", "Delivery delayed by COVID-19", "2020-04-01", "no"),
    ("via_whatsapp", "Ticket came in on WhatsApp", "2024-05-01", "yes"),
    ("auto_closed", "Closed by rule after 7 days without a reply", "2023-02-01", "yes"),
    ("csat_sent", "Satisfaction survey sent", "2023-02-01", "yes"),
]


def build_tagging(world):
    rng = world.rng
    out = world.out / "tagging"
    custs = list(world.customers)
    rng.shuffle(custs)
    agents = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
    weights = dict((k, REASONS[k][2]) for k in TAG_OF)
    weights["damaged_item"] = 9
    weights["gift_card_balance"] = 9
    weights["price_match"] = 6
    keys = list(TAG_OF)
    tickets = []
    for i in range(600):
        k = rng.choices(keys, weights=[weights[x] for x in keys])[0]
        second = rng.choice([x for x in keys if x != k and TAG_OF[x]]) if rng.random() < 0.05 else None
        t = phrase(rng, k)
        if second:
            s = phrase(rng, second)
            t = f"{t} Also, {s[0].lower() + s[1:]}"
        agent = rng.choice(agents)
        channel = rng.choice(["email", "email", "web", "chat", "whatsapp"])
        correct = TAG_OF[k]
        applied = []
        r = rng.random()
        if agent == "Ben T." and r < 0.5:
            pass
        elif agent != "Ben T." and r < 0.08:
            pass
        else:
            tag = correct
            if k == "damaged_item" and rng.random() < 0.6:
                tag = "product_question"
            elif k == "track_order":
                x = rng.random()
                if x < 0.08:
                    applied.append("shipping_delay")
                elif x < 0.13:
                    tag = "shipping_delay"
            elif k == "refund_status" and rng.random() < 0.4:
                tag = "refunds"
            elif k in ("gift_card_balance", "price_match"):
                tag = None
            if tag:
                applied.insert(0, tag)
            if second and rng.random() < 0.5:
                applied.append(TAG_OF[second])
        applied = list(dict.fromkeys(applied))
        system = []
        if channel == "whatsapp":
            system.append("via_whatsapp")
        if rng.random() < 0.6:
            system.append("csat_sent")
        if rng.random() < 0.08:
            system.append("auto_closed")
        tickets.append({"ticket_id": "", "created_at": world.ts(rand_day(rng, W90), rng.randint(7 * 60, 20 * 60)), "channel": channel, "assignee": agent,
                        "tags": ";".join(applied + system), "contact_reason_tags": ";".join(applied), "set_by": "agent" if applied else "",
                        "subject": rng.choice(SUBJECTS), "first_message": t + (f" - {rng.choice(custs)['name']}" if rng.random() < 0.08 else ""),
                        "final_reply": REASONS[k][4], "_k": k})
    for i in range(4):
        tickets.append({"ticket_id": "", "created_at": world.ts(rand_day(rng, W90), 600), "channel": "email", "assignee": rng.choice(agents),
                        "tags": "wholesale_inquiry", "contact_reason_tags": "wholesale_inquiry", "set_by": "agent", "subject": "Trade order",
                        "first_message": rng.choice(["We're a design studio and want to order 40 chairs, do you have trade pricing?",
                                                     "Can our hotel buy 60 lamps at wholesale prices?"]), "final_reply": "I've passed this to our trade team.", "_k": "wholesale"})
    tickets.sort(key=lambda t: t["created_at"])
    for i, t in enumerate(tickets):
        t["ticket_id"] = str(30001 + i)
    tf = ["ticket_id", "created_at", "channel", "assignee", "tags", "subject", "first_message", "final_reply"]
    world.write_csv("tickets.csv", [{k: t[k] for k in tf} for t in tickets], tf, out=out)
    world.write_csv("tag_list.csv", [{"value": v, "description": d, "created_at": c, "set_by_automation": a} for v, d, c, a in TAG_LIST],
                    ["value", "description", "created_at", "set_by_automation"], out=out)
    world.write_text(out / "helpdesk_totals.json", json.dumps({"window": [W90[0].isoformat(), W90[1].isoformat()], "tickets_created": len(tickets)}, indent=2) + "\n")

    def cov(ts_):
        c = Counter(len([x for x in t["contact_reason_tags"].split(";") if x]) for t in ts_)
        n_ = len(ts_)
        return {"tickets": n_, "one": round(c[1] / n_, 3), "none": round(c[0] / n_, 3), "two_plus": round(sum(v for k, v in c.items() if k >= 2) / n_, 3)}

    uses = Counter(x for t in tickets for x in t["tags"].split(";") if x)
    agree = {}
    for v in [t[0] for t in TAG_LIST]:
        ts_ = [t for t in tickets if v in t["contact_reason_tags"].split(";")]
        if ts_:
            agree[v] = round(sum(1 for t in ts_ if TAG_OF.get(t["_k"], "wholesale_inquiry" if t["_k"] == "wholesale" else None) == v) / len(ts_), 3)
    tagged = [t for t in tickets if t["contact_reason_tags"]]
    first_ok = sum(1 for t in tagged if TAG_OF.get(t["_k"], "wholesale_inquiry" if t["_k"] == "wholesale" else None) == t["contact_reason_tags"].split(";")[0])
    sd = [t for t in tickets if "shipping_delay" in t["contact_reason_tags"].split(";")]
    none_fits = sum(1 for t in tickets if t["_k"] in ("gift_card_balance", "price_match")) / len(tickets)
    return {
        "window": [W90[0].isoformat(), W90[1].isoformat()], "tickets": len(tickets), "configured_values": len(TAG_LIST),
        "tag_applications": sum(uses.values()), "system_tags": ["via_whatsapp", "auto_closed", "csat_sent"],
        "coverage_team": cov(tickets), "coverage_by_agent": {a: cov([t for t in tickets if t["assignee"] == a]) for a in agents},
        "coverage_by_channel": {c: cov([t for t in tickets if t["channel"] == c]) for c in ["email", "web", "chat", "whatsapp"]},
        "uses": dict(uses.most_common()), "true_agreement_per_value": agree,
        "overall_true_agreement_first_tag": round(first_ok / len(tagged), 3),
        "shipping_delay_cooccur_with_wismo": round(sum(1 for t in sd if "where_is_my_order" in t["contact_reason_tags"]) / len(sd), 3),
        "true_none_fits_share": round(none_fits, 3), "missing_reasons": ["gift card balance", "price match"],
        "expected_verdicts": {"covid_delay": "retire (unused)", "wholesale_inquiry": "low sample (4 uses)", "refunds/refund": "merge (duplicate)",
                              "shipping_delay": "merge into where_is_my_order (overlap and confusion)", "product_question": "redefine (applied to damaged items; most confused with damaged_item)"},
        "flagged_agent": "Ben T.",
    }


def build(world):
    """Each skill's builder gets its own generator drawn from world.rng, so editing one skill's fixture leaves the others unchanged."""
    import random
    import types
    seeds = [world.rng.random() for _ in range(7)]

    def run(i, fn):
        sub = types.SimpleNamespace(**vars(world))
        sub.rng = random.Random(seeds[i])
        return fn(sub)

    return {
        "knowledge-gap-finder": run(0, build_gap),
        "kb-article-writer": run(1, build_writer),
        "kb-staleness-audit": run(2, build_stale),
        "help-center-search-failure-analysis": run(3, build_search),
        "macro-audit": run(4, build_macro),
        "contact-reason-taxonomy": run(5, build_taxonomy),
        "ticket-tagging-audit": run(6, build_tagging),
    }
