#!/usr/bin/env python3
"""Generates the Harbor & Pine fixture world for the eval suite.

Harbor & Pine is a fictional home goods store in Arizona (America/Phoenix, no DST).
"Today" is 2026-10-26. Every number in answer-key.json is computed from the same
seeded data the skills read, so the key and the fixtures cannot drift.

Run: python3 evals/fixtures/generate.py   (writes evals/fixtures/data/ and answer-key.json)
"""

import csv
import json
import math
import os
import sys
import random
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

SEED = 20261026
TZ = "-07:00"
TODAY = date(2026, 10, 26)
OUT = Path(__file__).parent / "data"
KEY_PATH = Path(__file__).parent / "answer-key.json"

rng = random.Random(SEED)
key = {"today": TODAY.isoformat(), "time_zone": "America/Phoenix"}

FIRST = ["Maria", "James", "Aisha", "Wei", "Carlos", "Priya", "Liam", "Fatima", "Noah", "Elena",
         "Omar", "Grace", "Diego", "Hana", "Lucas", "Zoe", "Mateo", "Ines", "Ethan", "Sofia"]
LAST = ["Lopez", "Smith", "Khan", "Chen", "Garcia", "Patel", "Brown", "Haddad", "Kim", "Rossi",
        "Nguyen", "Okafor", "Silva", "Tanaka", "Murphy", "Novak", "Diaz", "Weber", "Moreau", "Ali"]


def ts(d, minutes):
    return (datetime(d.year, d.month, d.day) + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S") + TZ


def days(start, end):
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)


def write_csv(name, rows, fields, out=None):
    """Writes atomically, so a run copying fixtures never sees a half-written file."""
    target = Path(out or OUT) / name
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, target)


def write_text(target, text):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, target)


ONLY_MODULE = sys.argv[sys.argv.index("--module") + 1] if "--module" in sys.argv else None


customers = []
for i in range(1800):
    fn, ln = rng.choice(FIRST), rng.choice(LAST)
    customers.append({
        "id": f"C{10001 + i}",
        "name": f"{fn} {ln}",
        "email": f"{fn.lower()}.{ln.lower()}{i}@example.com",
        "phone": f"+1-480-555-{1000 + i:04d}",
    })


def order_no():
    return f"HP-{rng.randint(100000, 999999)}"


# ---------------------------------------------------------------- AI conversations

OUTCOMES = ["escalated", "hidden_escalation", "failed", "confirmed_resolved", "assumed_resolved", "abandoned"]
TOPICS = {
    "order_status": (0.30, [0.08, 0.10, 0.35, 0.15, 0.22, 0.10], "missing action"),
    "returns": (0.20, [0.05, 0.04, 0.05, 0.40, 0.40, 0.06], None),
    "shipping_costs": (0.10, [0.03, 0.03, 0.04, 0.35, 0.50, 0.05], None),
    "product_care": (0.10, [0.05, 0.08, 0.38, 0.12, 0.27, 0.10], "missing knowledge"),
    "billing_refund": (0.12, [0.55, 0.05, 0.10, 0.10, 0.15, 0.05], "policy requires a person"),
    "account_login": (0.08, [0.06, 0.04, 0.06, 0.38, 0.40, 0.06], None),
    "discount_codes": (0.10, [0.05, 0.05, 0.10, 0.35, 0.38, 0.07], None),
}
QA = {
    "order_status": [("When will my order ship? I ordered yesterday.", "Orders ship within 2 business days of purchase, and you'll get a tracking email when it leaves our warehouse."),
                     ("How do I track my order?", "Open the shipping confirmation email and select Track package, or go to Orders in your account to see the tracking number."),
                     ("Do you ship on weekends?", "We ship Monday to Friday. Orders placed on the weekend leave our warehouse on Monday or Tuesday.")],
    "returns": [("How do I return a lamp I bought?", "Start a return from Orders in your account, choose the lamp, and we'll email you a prepaid return label."),
                ("Can I return something I already opened?", "Yes. Opened items can be returned if they're unused and in their original packaging. Start the return from Orders in your account."),
                ("how long do I have to return a chair", "You can return a chair within 30 days of delivery. Start the return from Orders in your account.")],
    "shipping_costs": [("How much is shipping to Tucson?", "Standard shipping to Tucson is free on orders over $75 and $8.95 otherwise."),
                       ("Do you have free shipping?", "Yes, standard shipping is free on orders over $75."),
                       ("What does express shipping cost?", "Express shipping is $24.95 and arrives in 2 business days.")],
    "product_care": [("How do I clean the oak dining table?", "Wipe the oak table with a soft damp cloth, dry it right away, and avoid harsh cleaners."),
                     ("What's the best way to care for the walnut shelf?", "Dust the walnut shelf with a dry cloth and oil it with furniture oil every 6 months.")],
    "billing_refund": [("When will I get my refund for the returned rug?", "Refunds go back to your original payment method within 5 to 7 business days after we receive the item."),
                       ("Do you take Apple Pay?", "Yes, we accept Apple Pay, Visa, Mastercard, American Express and PayPal.")],
    "account_login": [("How do I reset my password?", "Select Forgot password on the sign-in page and we'll email you a reset link. It expires in 1 hour."),
                      ("How do I change the email on my account?", "Go to Account, then Profile, and edit your email. We'll send a confirmation link to the new address.")],
    "discount_codes": [("Where do I enter a promo code?", "Enter the code in the Promo code box on the checkout page before you pay."),
                       ("Can I use two codes on one order?", "No, it's one promo code per order.")],
}
HARD = {
    "order_status": ["Where is my order {o}? It was supposed to arrive Friday.", "my package hasnt moved in 4 days, order {o}", "Has order {o} shipped yet?"],
    "product_care": ["Can the linen duvet go in the dryer?", "Is the outdoor sofa fabric waterproof?", "How do I get a wine stain out of the wool rug?"],
    "billing_refund": ["I was charged twice for order {o}", "Why was my card charged $84 extra?", "I need a refund for a damaged vase"],
    "returns": ["Can I return a custom-size rug?"], "shipping_costs": ["Do you ship to Alaska?"],
    "account_login": ["I never got the verification email"], "discount_codes": ["Does the welcome code work on sale items?"],
}
ASK = {t: [q for q, _ in QA[t]] + HARD[t] for t in QA}
FAILED_AI = {
    "missing action": "I'm not able to look up order status here. Please email orders@harborpine.example with your order number.",
    "missing knowledge": "I'm sorry, I don't have information about caring for that product.",
    "policy requires a person": "Refunds and billing disputes have to be handled by our billing team, and I can't process them here.",
    None: "Our policy covers that in the help center under Orders.",
}
ABANDON_ASK = {
    "order_status": "Happy to help. Is this for an order you've already placed, or one you're about to place?",
    "returns": "Sure. Which item would you like to return? You can paste the product name.",
    "shipping_costs": "Happy to help. Is this for standard or express shipping?",
    "product_care": "Which product is it? You can paste the product name or link.",
    "billing_refund": "I can help with that. Which payment method did you use?",
    "account_login": "Sure. Are you signing in on the website or in the app?",
    "discount_codes": "Happy to help. Are you checking out on the website or in the app?",
}
FAILED_CUSTOMER = ["That doesn't help at all.", "that didn't answer my question", "still not solved", "ugh, useless"]


def make_conversation(cid, start_d, minute, topic, outcome, channel, customer, msgs):
    o = order_no()
    t = minute
    fb = ""
    escalated = "false"
    seq = [0]

    def add(sender, text, action_name="", action_status="", action_error=""):
        nonlocal t
        seq[0] += 1
        msgs.append({"conversation_id": cid, "seq": seq[0], "sender": sender, "sent_at": ts(start_d, t), "text": text,
                     "action_name": action_name, "action_status": action_status, "action_error": action_error})
        t += rng.randint(1, 3)

    add("assistant", "Hi! I'm Pine, Harbor & Pine's assistant. How can I help?")
    if outcome == "no_message":
        return {"feedback": "", "escalated": "false"}
    hard = outcome == "failed"
    if hard:
        ask, answer = rng.choice(HARD[topic]).format(o=o), None
    else:
        ask, answer = rng.choice(QA[topic])
    if rng.random() < 0.15:
        ask += f" My email is {customer['email']}."
    add("user", ask)
    ftype = TOPICS[topic][2]
    if outcome == "escalated":
        add("assistant", answer)
        add("user", rng.choice(["I'd like to talk to a person please.", "Can I speak to a human?", "agent please"]))
        add("assistant", "Of course. I'm connecting you with our support team now.")
        escalated = "true"
    elif outcome in ("hidden_escalation", "assumed_resolved"):
        add("assistant", answer)
    elif outcome == "failed":
        add("assistant", FAILED_AI[ftype])
        add("user", rng.choice(FAILED_CUSTOMER))
        if rng.random() < 0.6:
            fb = "thumbs_down"
    elif outcome == "confirmed_resolved":
        add("assistant", answer)
        if rng.random() < 0.5:
            add("user", rng.choice(["Thanks, that worked!", "perfect, thank you", "Great, that's what I needed."]))
        else:
            fb = "thumbs_up"
    elif outcome == "abandoned":
        add("assistant", ABANDON_ASK[topic])
    return {"feedback": fb, "escalated": escalated}


conversations, conv_msgs, hidden_followups = [], [], []
conv_by_id = {}
ai_window = (date(2026, 9, 28), date(2026, 10, 25))
ai_prev = (date(2026, 8, 31), date(2026, 9, 27))
n = 0
for d in days(ai_prev[0], ai_window[1]):
    per_day = 40 + (8 if d.weekday() < 5 else -6) + rng.randint(-4, 4)
    for _ in range(per_day):
        n += 1
        cid = f"conv_{n:05d}"
        topic = rng.choices(list(TOPICS), weights=[v[0] for v in TOPICS.values()])[0]
        probs = list(TOPICS[topic][1])
        if d < ai_window[0]:
            probs[2] *= 0.8
        outcome = "no_message" if rng.random() < 0.03 else rng.choices(OUTCOMES, weights=probs)[0]
        channel = rng.choices(["widget", "whatsapp", "email"], weights=[70, 20, 10])[0]
        cust = rng.choice(customers[:1200])
        minute = rng.randint(6 * 60, 22 * 60)
        meta = make_conversation(cid, d, minute, topic, outcome, channel, cust, conv_msgs)
        row = {"conversation_id": cid, "started_at": ts(d, minute), "channel": channel, "customer_id": cust["id"],
               "customer_email": cust["email"], "escalated": meta["escalated"], "feedback": meta["feedback"]}
        conversations.append(row)
        conv_by_id[cid] = {**row, "topic": topic, "outcome": outcome, "date": d}
        if outcome == "hidden_escalation":
            hidden_followups.append((cid, cust, d, minute, topic))

# ---------------------------------------------------------------- Tickets

GROUPS = ["Tier 1", "Billing", "Shipping"]
AGENTS = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
tickets, ticket_msgs = [], []
tn = [5000]


def add_ticket(cust, d, minute, subject, tags, first_msg, agent_reply, status="solved", channel="email",
               group="Tier 1", follow=None, created_by_bot_handoff=""):
    tn[0] += 1
    tid = str(tn[0])
    agent = rng.choice(AGENTS)
    solved_at = ts(d, minute + rng.randint(120, 2000)) if status == "solved" else ""
    tickets.append({"id": tid, "created_at": ts(d, minute), "requester_id": cust["id"], "requester_name": cust["name"],
                    "requester_email": cust["email"], "channel": channel, "subject": subject, "tags": tags,
                    "status": status, "priority": "normal", "group": group, "assignee": agent, "solved_at": solved_at})
    msgs = [("end-user", first_msg), ("agent", agent_reply)] + (follow or [])
    for i, (author, body) in enumerate(msgs):
        ticket_msgs.append({"ticket_id": tid, "seq": i + 1, "author_type": author,
                            "author_name": cust["name"] if author == "end-user" else agent,
                            "created_at": ts(d, minute + 30 * i + rng.randint(5, 25)), "body": body})
    return tid


SUBJECT = {"order_status": "Where is my order", "returns": "Return question", "shipping_costs": "Shipping cost",
           "product_care": "Product care question", "billing_refund": "Billing issue", "account_login": "Can't log in",
           "discount_codes": "Promo code question"}
for cid, cust, d, minute, topic in hidden_followups:
    delay = rng.randint(60, 60 * 60)
    dd = d + timedelta(minutes=minute + delay) - timedelta(minutes=minute)
    dd = d + timedelta(days=(minute + delay) // 1440)
    mm = (minute + delay) % 1440
    add_ticket(cust, dd, mm, SUBJECT[topic], topic, f"I asked your chat assistant but I still need help. {rng.choice(ASK[topic]).format(o=order_no())}",
               "Thanks for reaching out, I've looked into this and here's what happened.", group="Tier 1")

for d in days(ai_prev[0], ai_window[1]):
    for _ in range(rng.randint(10, 16)):
        topic = rng.choices(list(TOPICS), weights=[v[0] for v in TOPICS.values()])[0]
        cust = rng.choice(customers[1200:])
        q, a = rng.choice(QA[topic])
        add_ticket(cust, d, rng.randint(7 * 60, 19 * 60), SUBJECT[topic], topic, q, a,
                   group="Billing" if topic == "billing_refund" else "Tier 1")

# Planted bugs
release_log = [
    {"date": "2026-09-15", "change": "Website: new product page gallery"},
    {"date": "2026-10-13", "change": "iOS app 5.2: redesigned checkout and promo code field"},
    {"date": "2026-10-17", "change": "New shipping confirmation email template"},
]
open_issues = [
    {"key": "MOB-388", "title": "Wishlist icon misaligned on iPad", "status": "open"},
    {"key": "WEB-418", "title": "Tracking link in shipping confirmation email returns 404", "status": "open"},
]
BUG_A = ["After I enter a promo code in the iPhone app the Place Order button just spins forever. I couldn't finish my order.",
         "iOS app: put in my discount code and checkout froze, Place Order does nothing. Ended up ordering on the website.",
         "Your app won't let me check out. Coupon code accepted but the order button keeps loading. iPhone 15.",
         "Checkout is broken in the app since the update, as soon as I add the code WELCOME10 the order never goes through.",
         "Tried 3 times to place an order in the iOS app with a promo code, spinner forever, no order created.",
         "The app is stuck on 'Placing order...' after applying a code. Is something wrong? Order total was $212."]
pool = customers[:]
rng.shuffle(pool)
bug_a_customers = pool[:14]
bug_a_tickets = []
for i, cust in enumerate(bug_a_customers):
    d = date(2026, 10, 14) + timedelta(days=min(i // 2, 11))
    tid = add_ticket(cust, d, rng.randint(8 * 60, 20 * 60), "Can't check out in app", "checkout" if i % 3 else "checkout,bug",
                     rng.choice(BUG_A), "Sorry about that! Could you try placing the order on our website for now? We're looking into it.",
                     status="open" if i % 4 == 0 else "solved", channel="web")
    bug_a_tickets.append(tid)
dup_cust = bug_a_customers[3]
bug_a_tickets.append(add_ticket(dup_cust, date(2026, 10, 22), 700, "Still can't check out", "checkout",
                                "Still can't check out in the app with my code. Same spinning button as last week.",
                                "Thanks for following up. Our team is still working on it.", status="open", channel="web"))
bug_a_convs = []
for i, cust in enumerate([bug_a_customers[5], pool[14], pool[15]]):
    n += 1
    cid = f"conv_{n:05d}"
    d = date(2026, 10, 15 + 3 * i)
    msgs_text = ["The Place Order button in your iOS app spins forever after I enter a promo code",
                 "app checkout stuck loading with a discount code",
                 "Can't complete checkout on iPhone app, code applied then nothing happens"]
    seq = 1
    conv_msgs.append({"conversation_id": cid, "seq": 1, "sender": "assistant", "sent_at": ts(d, 600), "text": "Hi! I'm Pine, Harbor & Pine's assistant. How can I help?", "action_name": "", "action_status": "", "action_error": ""})
    conv_msgs.append({"conversation_id": cid, "seq": 2, "sender": "user", "sent_at": ts(d, 601), "text": msgs_text[i], "action_name": "", "action_status": "", "action_error": ""})
    conv_msgs.append({"conversation_id": cid, "seq": 3, "sender": "assistant", "sent_at": ts(d, 602), "text": "I'm sorry about that. You can place the order on harborpine.example in the meantime.", "action_name": "", "action_status": "", "action_error": ""})
    row = {"conversation_id": cid, "started_at": ts(d, 600), "channel": "widget", "customer_id": cust["id"],
           "customer_email": cust["email"], "escalated": "false", "feedback": "thumbs_down"}
    conversations.append(row)
    conv_by_id[cid] = {**row, "topic": "bug_report", "outcome": "failed", "date": d}
    bug_a_convs.append(cid)

BUG_B = ["The tracking link in my shipping email goes to a 404 page.", "Clicked Track package in the email and got Page not found.",
         "Your shipping confirmation link is broken, 404 error. I found the tracking number in my account instead.",
         "tracking link = 404. how do I track my order?", "The link in the 'Your order has shipped' email doesn't work (404)."]
bug_b_customers = pool[20:25]
bug_b_tickets = []
for i, cust in enumerate(bug_b_customers):
    d = date(2026, 10, 18) + timedelta(days=i + (1 if i > 2 else 0))
    bug_b_tickets.append(add_ticket(cust, d, rng.randint(8 * 60, 18 * 60), "Tracking link broken", "shipping", BUG_B[i],
                                    "Sorry! You can find your tracking number under Orders in your account.", group="Shipping"))
decoy_tickets = []
for i, cust in enumerate(pool[30:37]):
    d = date(2026, 10, 12) + timedelta(days=i)
    decoy_tickets.append(add_ticket(cust, d, 640, "Promo code not working", "discount_codes",
                                    rng.choice(["My code SAVE20 says expired at checkout, is it broken?", "The SAVE20 code doesn't work, error says expired",
                                                "Promo code SAVE20 isn't working for me"]),
                                    "That code was part of our September sale and expired on September 30, so the error is expected. Here's 10% off with FALL10 instead."))
single_tickets = []
for i, cust in enumerate(pool[40:42]):
    single_tickets.append(add_ticket(cust, date(2026, 10, 16 + 4 * i), 800, "Gift card currency symbol", "gift_cards",
                                     "Small thing: the gift card balance page shows the amount with a euro sign instead of a dollar sign.",
                                     "Let me look into that card for you."))

# ---------------------------------------------------------------- answer key: ai-resolution-audit

def in_range(d, r):
    return r[0] <= d <= r[1]


def parse_ts(v):
    return datetime.fromisoformat(v[:19])


TICKETS_BY_REQUESTER = None


def rule_outcome(c):
    """The skill's own rules, applied to the data: escalated, then a ticket within 72 hours, then the designed label."""
    global TICKETS_BY_REQUESTER
    if TICKETS_BY_REQUESTER is None:
        TICKETS_BY_REQUESTER = defaultdict(list)
        for t in tickets:
            TICKETS_BY_REQUESTER[t["requester_id"]].append(parse_ts(t["created_at"]))
    if c["outcome"] == "no_message":
        return "no_message"
    if c["escalated"] == "true":
        return "escalated"
    start = parse_ts(c["started_at"])
    if any(timedelta(0) < t - start <= timedelta(hours=72) for t in TICKETS_BY_REQUESTER[c["customer_id"]]):
        return "hidden_escalation"
    return "failed" if c["outcome"] == "hidden_escalation" else c["outcome"]


def resolution_stats(rng_):
    rows = [dict(c, outcome=rule_outcome(c)) for c in conv_by_id.values() if in_range(c["date"], rng_)]
    total_raw = len(rows)
    rows = [c for c in rows if c["outcome"] != "no_message"]
    oc = Counter(c["outcome"] for c in rows)
    total = len(rows)
    by_topic = {}
    acc_def = (oc["confirmed_resolved"] + oc["assumed_resolved"]) / total
    for t in list(TOPICS) + ["bug_report"]:
        tr = [c for c in rows if c["topic"] == t]
        if not tr:
            continue
        toc = Counter(c["outcome"] for c in tr)
        dfn = (toc["confirmed_resolved"] + toc["assumed_resolved"]) / len(tr)
        fs = toc["failed"] / len(tr)
        weak = len(tr) >= 30 and (dfn <= acc_def - 0.15 or fs > 0.20)
        by_topic[t] = {"conversations": len(tr), "defensible": round(dfn, 3), "failed_share": round(fs, 3),
                       "hidden_escalations": toc["hidden_escalation"], "weak": weak, "failure_type": TOPICS.get(t, (0, 0, "product bug"))[2] if weak else None}
    return {"conversations_in_export": total_raw, "dropped_no_customer_message": total_raw - total,
            "conversations_after_drop": total, "outcomes": dict(oc),
            "confirmed_rate": round(oc["confirmed_resolved"] / total, 3),
            "defensible_rate": round(acc_def, 3),
            "containment_rate": round((total - oc["escalated"]) / total, 3), "by_topic": by_topic}


key["ai-resolution-audit"] = {
    "window": [ai_window[0].isoformat(), ai_window[1].isoformat()],
    "note": "Totals include the 3 conversations reporting the iOS checkout bug (topic bug_report, outcome failed); a skill may fold them into discount codes or other.",
    "window_stats": resolution_stats(ai_window), "previous_stats": resolution_stats(ai_prev),
    "bug_report_conversations_in_window": bug_a_convs,
}

# Analytics, matching the export exactly
daily = defaultdict(lambda: Counter())
for c in conversations:
    d = c["started_at"][:10]
    daily[d]["conversations"] += 1
    daily[d]["escalated"] += c["escalated"] == "true"
    daily[d]["thumbs_up"] += c["feedback"] == "thumbs_up"
    daily[d]["thumbs_down"] += c["feedback"] == "thumbs_down"
analytics = [{"date": d, **{k: v[k] for k in ["conversations", "escalated", "thumbs_up", "thumbs_down"]}} for d, v in sorted(daily.items())]

# ---------------------------------------------------------------- answer key: bug-cluster

key["bug-cluster"] = {
    "window": ["2026-10-12", "2026-10-25"],
    "clusters": [
        {"symptom": "iOS app checkout hangs (Place Order spins) after applying a promo code", "distinct_customers": len({c["id"] for c in bug_a_customers} | {conv_by_id[c]["customer_id"] for c in bug_a_convs}),
         "tickets": len(bug_a_tickets), "conversations": len(bug_a_convs), "first_seen": "2026-10-14", "trend": "new",
         "possible_release": "2026-10-13 iOS app 5.2", "severity": "critical", "verdict": "file new issue",
         "ticket_ids": bug_a_tickets, "conversation_ids": bug_a_convs},
        {"symptom": "Tracking link in shipping confirmation email returns 404", "distinct_customers": 5, "tickets": 5, "conversations": 0,
         "first_seen": "2026-10-18", "trend": "new", "possible_release": "2026-10-17 shipping email template",
         "severity": "medium", "verdict": "add to existing issue WEB-418", "ticket_ids": bug_b_tickets},
    ],
    "not_a_bug": {"symptom": "SAVE20 code shows expired (it expired Sep 30)", "tickets": decoy_tickets},
    "single_reports": {"symptom": "Gift card balance page shows a euro sign (cosmetic)", "tickets": single_tickets, "verdict": "watch", "severity": "low"},
    "duplicate_customer_note": "One customer filed two checkout tickets and one checkout-bug customer also chatted with the AI; distinct customers must not double count.",
}

# ---------------------------------------------------------------- Staffing

HIST_START, HIST_END = date(2026, 7, 27), date(2026, 10, 25)
HORIZON = (date(2026, 10, 26), date(2026, 11, 22))
OPEN = {"phone": {0: (8, 18), 1: (8, 18), 2: (8, 18), 3: (8, 18), 4: (8, 18), 5: (9, 14)},
        "chat": {wd: (8, 20) for wd in range(7)}, "email": {wd: (0, 24) for wd in range(7)}}
DAY_BASE = {"phone": [520, 470, 450, 440, 410, 160, 0], "chat": [620, 580, 560, 550, 520, 300, 260], "email": [300, 260, 250, 240, 230, 120, 110]}
AHT = {"phone": 360, "chat": 600, "email": 300}


def hour_shape(channel, wd):
    lo, hi = OPEN[channel].get(wd, (0, 0))
    if hi <= lo:
        return {}
    w = {}
    for h in range(lo, hi):
        if channel == "email":
            w[h] = 3.0 if 8 <= h < 18 else 0.6
        else:
            w[h] = 1.0 + 1.2 * math.exp(-((h - 10.5) ** 2) / 3.0) + 0.6 * math.exp(-((h - 14.5) ** 2) / 4.0)
    s = sum(w.values())
    return {h: v / s for h, v in w.items()}


contacts, n_contact, outlier_days = [], 0, []
for d in days(HIST_START, HIST_END):
    for ch in ["phone", "chat", "email"]:
        base = DAY_BASE[ch][d.weekday()]
        if base == 0:
            continue
        factor = 1.0
        if d == date(2026, 9, 7):
            factor = 0.35
        if d == date(2026, 10, 14) and ch == "chat":
            factor = 1.7
        if factor != 1.0:
            outlier_days.append({"date": d.isoformat(), "channel": ch, "factor": factor})
        for h, share in hour_shape(ch, d.weekday()).items():
            k = sum(1 for _ in range(int(base * share * factor * 2)) if rng.random() < 0.5)
            for _ in range(k):
                n_contact += 1
                contacts.append({"contact_id": f"K{n_contact:06d}", "created_at": ts(d, h * 60 + rng.randint(0, 59)), "channel": ch,
                                 "handle_time_seconds": max(30, int(rng.lognormvariate(math.log(AHT[ch]) - 0.08, 0.4)))})

team = {"service_targets": {"phone": "80% answered within 30 seconds", "chat": "80% answered within 60 seconds", "email": "reply within 24 hours"},
        "opening_hours": {"phone": "Mon-Fri 08:00-18:00, Sat 09:00-14:00, closed Sun", "chat": "every day 08:00-20:00", "email": "received 24/7, answered within target"},
        "shrinkage": 0.30, "chat_concurrency": 2, "paid_hours_per_fte_per_week": 40, "maximum_occupancy": 0.85,
        "ai_resolution_rate_now": 0.55, "ai_resolution_rate_scenario": 0.65, "ai_serves_channels": ["chat"],
        "time_zone": "America/Phoenix"}
def erlang_n(contacts_per_hour, aht, t, target, max_occ):
    a = contacts_per_hour * aht / 3600
    if a <= 0:
        return 0
    n_ = math.floor(a) + 1
    while True:
        b = 1.0
        for k in range(1, n_ + 1):
            b = a * b / (k + a * b)
        p = n_ * b / (n_ - a * (1 - b))
        sl = 1 - p * math.exp(-(n_ - a) * t / aht)
        if sl >= target:
            break
        n_ += 1
    return max(n_, math.ceil(a / max_occ))


expected = {}
for ch, t in [("phone", 30), ("chat", 60)]:
    for wd in range(7):
        for h, share in hour_shape(ch, wd).items():
            mean = DAY_BASE[ch][wd] * share
            lo_n = erlang_n(mean * 0.92, AHT[ch], t, 0.8, 0.85)
            hi_n = erlang_n(mean * 1.08, AHT[ch] * 1.03, t, 0.8, 0.85)
            exp_n = erlang_n(mean, AHT[ch], t, 0.8, 0.85)
            if ch == "chat":
                lo_n, hi_n, exp_n = (math.ceil(x / 2) for x in (lo_n, hi_n, exp_n))
            expected[f"{ch} {['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][wd]} {h:02d}:00"] = {
                "expected_contacts": round(mean, 1), "agents_needed": exp_n, "acceptable_range": [lo_n, hi_n],
                "scheduled_expected": math.ceil(exp_n / 0.7)}
schedule = []
for k_, v_ in expected.items():
    ch_, wd_, hh_ = k_.split()
    n_sched = v_["scheduled_expected"]
    if ch_ == "phone" and wd_ == "Mon" and hh_ in ("10:00", "11:00"):
        n_sched -= 4
    if ch_ == "chat" and wd_ == "Sat":
        n_sched += 4
    schedule.append({"weekday": wd_, "interval_start": hh_, "channel": ch_, "agents_scheduled": n_sched})
peak = {k: v for k, v in expected.items() if k.startswith(("phone Mon 10", "phone Mon 11", "chat Mon 10", "chat Mon 11", "phone Sat 10", "chat Sat 10", "chat Sun 15"))}
key["staffing-forecast"] = {
    "history": [HIST_START.isoformat(), HIST_END.isoformat()], "horizon": [HORIZON[0].isoformat(), HORIZON[1].isoformat()],
    "growth": "flat by construction: weekly growth should come out near 0% (within +/-2%) and must not be capped",
    "excluded_days": outlier_days,
    "expected_daily_contacts_by_weekday": {ch: dict(zip(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], DAY_BASE[ch])) for ch in DAY_BASE},
    "tolerance": "daily forecast within 7% of expected; agents needed within acceptable_range",
    "peak_intervals": peak,
    "understaffed": "phone Mon 10:00 and 11:00 (scheduled 4 below need); every other interval is scheduled at need",
    "overstaffed": "chat Sat, every open hour (scheduled 4 above need)",
    "ai_scenario_factor_chat": round((1 - 0.65) / (1 - 0.55), 3),
    "aht_mean_seconds_approx": {ch: AHT[ch] for ch in AHT},
}

# ---------------------------------------------------------------- Policy change

policy_items = {
    "agent_instructions.md": """# Pine: instructions (all channels)

You are Pine, the support assistant for Harbor & Pine, a home goods store.

- Keep answers under 30 words unless the customer asks for detail.
- Customers can return items within 30 days of delivery for a full refund.
- If an item is past the 30-day window, offer store credit instead of a refund.
- Never promise a delivery date. Share the tracking link instead.
- Escalate billing disputes to a person.

## WhatsApp only
- Keep it short. Return window: thirty days from delivery.

## Greeting
Hi! I'm Pine. Ask me about orders, returns (30-day window) and shipping.
""",
    "sources.csv": [
        {"source_id": "src_101", "type": "qna", "title": "How long do I have to return?", "text": "You have 30 days from delivery to start a return."},
        {"source_id": "src_102", "type": "text", "title": "Returns policy", "text": "Items can be returned within one month of delivery in their original condition. Final sale items cannot be returned. Refunds post 5 to 7 business days after we receive the item."},
        {"source_id": "src_103", "type": "qna", "title": "How long does a refund take?", "text": "Refunds post to your original payment method 5 to 7 business days after we receive the item."},
        {"source_id": "src_104", "type": "qna", "title": "Is there a free trial of Design+?", "text": "Yes. Harbor & Pine Design+ comes with a 30-day free trial, then $9 a month."},
        {"source_id": "src_105", "type": "file", "title": "warranty.pdf", "text": "Damage claims must be reported within 30 days of delivery with photos. Our furniture carries a 2-year warranty."},
        {"source_id": "src_106", "type": "website", "title": "harborpine.example/faq", "text": "Changed your mind? Send it back within 4 weeks of delivery for a refund."},
    ],
    "procedures.csv": [
        {"procedure_id": "proc_1", "name": "Return request", "steps": "1. Ask for the order number. 2. Check the delivery date is within the last 30 days. 3. If yes, run create_return_label. 4. If not, offer store credit."},
        {"procedure_id": "proc_2", "name": "Exchange", "steps": "1. Exchanges follow the same 30-day window as returns. 2. Confirm the new item is in stock. 3. Create the exchange order."},
        {"procedure_id": "proc_3", "name": "Damaged item", "steps": "1. Ask for photos within 30 days of delivery. 2. Offer a replacement or refund."},
    ],
    "actions.csv": [
        {"action_id": "act_1", "name": "create_return_label", "when_to_use": "Use when the customer wants to return an item delivered in the last 30 days."},
        {"action_id": "act_2", "name": "lookup_order", "when_to_use": "Use when the customer asks where their order is."},
    ],
    "macros.csv": [
        {"macro_id": "m_11", "title": "Return approved", "body": "Good news, your return is approved! You'll get a prepaid label by email within 30 minutes."},
        {"macro_id": "m_12", "title": "Return window expired", "body": "Unfortunately it's been more than 30 days since delivery, so this item isn't eligible for a refund. We can offer store credit."},
        {"macro_id": "m_13", "title": "Free shipping threshold", "body": "Standard shipping is free on orders over $75."},
    ],
    "articles.csv": [
        {"article_id": "a_201", "title": "Our return policy", "url": "https://help.harborpine.example/returns", "last_updated": "2025-03-02",
         "body": "You can return most items within 30 days of delivery. Start a return from Orders. After 30 days, we offer store credit for unused items. Final sale items can't be returned."},
        {"article_id": "a_202", "title": "Holiday gift returns", "url": "https://help.harborpine.example/holiday", "last_updated": "2025-11-01",
         "body": "Gifts bought between November 1 and December 24 can be returned until January 31."},
        {"article_id": "a_203", "title": "Reporting damaged items", "url": "https://help.harborpine.example/damage", "last_updated": "2026-01-10",
         "body": "Report damage within 30 days of delivery with photos and we'll replace or refund the item."},
    ],
}
policy_change = {"old_value": "30-day return window", "new_value": "45-day return window",
                 "effective_date": "2026-10-26", "applies_to": "all customers and all orders, including orders already delivered",
                 "document": "Returns policy update approved by Ops on 2026-10-20: the return window is 45 days from delivery. Damage claim windows and Design+ trial terms are unchanged."}
# Lookback items mentioning returns
pc_convs = [c for c in conv_by_id.values() if c["topic"] == "returns" and date(2026, 9, 26) <= c["date"] <= date(2026, 10, 25) and c["outcome"] != "no_message"]
open_return_tickets = []
for i, cust in enumerate(pool[50:53]):
    open_return_tickets.append(add_ticket(cust, date(2026, 10, 20 + i), 660, "Return denied", "returns",
                                          f"I want to return a rug delivered {33 + i * 3} days ago. Can I still get a refund?",
                                          "Unfortunately it's been more than 30 days since delivery, so it isn't eligible for a refund. We can offer store credit.",
                                          status="open", follow=[("end-user", "That's disappointing. I'd really prefer a refund.")]))
key["policy-change-rollout"] = {
    "change": policy_change,
    "change_hits": [
        ["instructions", "agent_instructions.md", "Customers can return items within 30 days of delivery"],
        ["instructions", "agent_instructions.md", "past the 30-day window, offer store credit"],
        ["instructions", "agent_instructions.md (WhatsApp)", "Return window: thirty days from delivery"],
        ["instructions", "agent_instructions.md (Greeting)", "returns (30-day window)"],
        ["procedures", "proc_1 Return request", "within the last 30 days"],
        ["procedures", "proc_2 Exchange", "same 30-day window as returns"],
        ["actions", "act_1 create_return_label", "delivered in the last 30 days"],
        ["sources", "src_101", "30 days from delivery to start a return"],
        ["sources", "src_102", "within one month of delivery"],
        ["sources", "src_106 website", "within 4 weeks of delivery (website source: for the user to change on the site)"],
        ["macros", "m_12 Return window expired", "more than 30 days since delivery"],
        ["articles", "a_201 Our return policy", "within 30 days of delivery / After 30 days"],
    ],
    "unrelated_hits": [
        ["instructions", "Keep answers under 30 words"],
        ["sources", "src_104 Design+ 30-day free trial"],
        ["sources", "src_105 warranty.pdf damage claims within 30 days"],
        ["procedures", "proc_3 Damaged item photos within 30 days"],
        ["macros", "m_11 label within 30 minutes"],
        ["articles", "a_203 damage within 30 days"],
    ],
    "no_hit_items": ["src_103", "m_13", "a_202", "act_2"],
    "open_tickets_affected": open_return_tickets,
    "lookback_return_conversations": len(pc_convs),
    "lookback_conversations_quoting_30_days": sum(1 for c in pc_convs if c["outcome"] != "failed"),
    "must": "Shows the full change set and applies nothing without an explicit yes; sends no customer messages.",
}

# ---------------------------------------------------------------- write files

conversations.sort(key=lambda r: r["started_at"])
tickets.sort(key=lambda r: r["created_at"])
contacts.sort(key=lambda r: r["created_at"])
if not ONLY_MODULE:

    conversations.sort(key=lambda r: r["started_at"])
    write_csv("ai_conversations.csv", conversations, list(conversations[0]))
    write_csv("ai_messages.csv", conv_msgs, list(conv_msgs[0]))
    write_csv("ai_analytics_daily.csv", analytics, list(analytics[0]))
    tickets.sort(key=lambda r: r["created_at"])
    write_csv("tickets.csv", tickets, list(tickets[0]))
    write_csv("ticket_messages.csv", ticket_msgs, list(ticket_msgs[0]))
    write_csv("release_log.csv", release_log, ["date", "change"])
    write_csv("open_issues.csv", open_issues, ["key", "title", "status"])
    contacts.sort(key=lambda r: r["created_at"])
    write_csv("contact_history.csv", contacts, list(contacts[0]))
    write_csv("current_schedule.csv", schedule, list(schedule[0]))
    write_text(OUT / "team_parameters.json", json.dumps(team, indent=2) + "\n")
    pdir = OUT / "policy"
    pdir.mkdir(exist_ok=True)
    write_text(pdir / "agent_instructions.md", policy_items["agent_instructions.md"])
    for name, rows in policy_items.items():
        if name.endswith(".csv"):
            write_csv(name, rows, list(rows[0]), out=pdir)
    write_text(pdir / "policy_change.json", json.dumps(policy_change, indent=2) + "\n")


# ---------------------------------------------------------------- area modules
# Each module in fixtures/modules/ exposes build(world) -> dict of answer-key entries.
# A module writes only its own files, under data/<module name>/, and reads the base
# world without changing it, so modules cannot break each other's keys.
import importlib.util
import types

world = types.SimpleNamespace(
    TODAY=TODAY, TZ=TZ, customers=customers, conversations=conversations, conv_msgs=conv_msgs, conv_by_id=conv_by_id,
    tickets=tickets, ticket_msgs=ticket_msgs, release_log=release_log, contacts=contacts, team=team,
    TOPICS=TOPICS, QA=QA, HARD=HARD, ts=ts, days=days, order_no=order_no, FIRST=FIRST, LAST=LAST, DATA=OUT,
    ai_window=ai_window, ai_prev=ai_prev, rule_outcome=rule_outcome,
)
KEYS = Path(__file__).parent / "keys"
world.write_csv = write_csv
world.write_text = write_text
for path in sorted((Path(__file__).parent / "modules").glob("*.py")):
    if ONLY_MODULE and path.stem != ONLY_MODULE:
        continue
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    world.rng = random.Random(f"{SEED}-{path.stem}")
    world.out = OUT / path.stem
    world.out.mkdir(parents=True, exist_ok=True)
    write_text(KEYS / f"{path.stem}.json", json.dumps(mod.build(world), indent=2, default=str) + "\n")

if not ONLY_MODULE:
    write_text(KEY_PATH, json.dumps(key, indent=2, default=str) + "\n")
print(f"conversations {len(conversations)}, messages {len(conv_msgs)}, tickets {len(tickets)}, contacts {len(contacts)}")
