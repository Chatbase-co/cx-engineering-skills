"""Quality area: CSAT drivers, detractor recovery, QA scorecard, QA review, coaching, brand voice, feature requests.

Every key is computed from the rows written here, using each skill's own written rules.
"""

import json
import math
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

CUR = (date(2026, 7, 28), date(2026, 10, 25))
PREV = (date(2026, 4, 29), date(2026, 7, 27))
TODAY = date(2026, 10, 26)


def bres(i, p):
    return math.floor((i + 1) * p + 1e-9) > math.floor(i * p + 1e-9)


def exact(rng, n, share):
    k = round(n * share)
    flags = [True] * k + [False] * (n - k)
    rng.shuffle(flags)
    return flags


def fmt(world, dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + world.TZ


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def first(c):
    return c["name"].split()[0]


def order(rng):
    return f"HP-{rng.randint(100000, 999999)}"


def build(world):
    return {
        "csat-driver-analysis": csat(world),
        "detractor-recovery": detractors(world),
        "qa-scorecard-builder": scorecard(world),
        "conversation-qa-review": qa_review(world),
        "agent-coaching-notes": coaching(world),
        "brand-voice-guide": voice(world),
        "feature-request-tracker": feature_requests(world),
    }


# ====================================================================== csat-driver-analysis

def csat(world):
    rng, out = world.rng, world.out / "csat"
    REASONS = ["order_status", "delivery_delay", "returns", "product_question", "billing", "damaged_item"]
    RMIX = {"email": [20, 37, 20, 3, 11, 9], "chat": [22, 3, 18, 42, 8, 7], "phone": [20, 15, 15, 15, 25, 10]}
    BANDS = {"email": [(5, 240), (240, 720), (720, 1440), (1450, 4300)], "chat": [(0.3, 2), (2, 5), (5, 15), (15, 40)],
             "phone": [(0.2, 2), (2, 5), (5, 10), (10, 25)]}
    BMIX = {"cur": {"email": [20, 27, 25, 28], "chat": [25, 25, 25, 25], "phone": [30, 30, 25, 15]},
            "prev": {"email": [35, 35, 22, 8], "chat": [30, 28, 25, 17], "phone": [30, 30, 25, 15]}}
    P = {"email": [.92, .85, .76, .30], "chat": [.98, .96, .92, .62], "phone": [.90, .88, .85, .75]}
    RR = {"email": .30, "chat": .30, "phone": .06}
    EXTRA = {"email": (60, 4320), "chat": (5, 120), "phone": (3, 30)}
    POS = ["Quick and helpful, thanks.", "Great service.", "Sorted on the first reply.", "Friendly and clear.", "Thanks, all sorted.",
           "Very helpful agent.", "Easy, thank you.", "Answered everything I asked."]
    MID = ["It was okay.", "Fine, nothing special.", "Took a while but got there.", "Average."]
    SPEED_EMAIL = ["Waited three days for a reply to my email.", "Took over a day just to get a first answer.", "Nobody answered my email for days.",
                   "Way too slow. I emailed Monday and heard back Thursday.", "Had to email twice before anyone replied.",
                   "Two days to get a reply about order {o}."]
    SPEED_CHAT = ["Sat in the chat queue for 20 minutes.", "Took ages for someone to pick up the chat.", "Long wait in chat before anyone answered."]
    BLAME = {
        "outcome or policy": ["Still no refund.", "They wouldn't take the return.", "My delivery is still late and nobody can fix it.",
                              "I have to pay return shipping? Not happy.", "Replacement is out of stock, so no fix for order {o}."],
        "agent behaviour": ["The agent didn't read my message.", "Felt brushed off.", "Copy-paste answer that didn't fit my question.", "Agent was short with me."],
        "product bug": ["Your website kept crashing at checkout.", "The app wouldn't load my order."],
        "bot": ["The chatbot went in circles before I got a person.", "Bot was useless, I just wanted a human."],
        "other": ["Not great.", "Meh."],
    }
    tickets, resp = [], []
    tn, rn = 40000, 0
    for wname, (start, end) in (("prev", PREV), ("cur", CUR)):
        end_ts = datetime(end.year, end.month, end.day, 23, 59)
        for d in world.days(start, end):
            for _ in range(rng.randint(22, 30)):
                tn += 1
                ch = rng.choices(["email", "chat", "phone"], weights=[50, 35, 15])[0]
                reason = rng.choices(REASONS, weights=RMIX[ch])[0]
                band = rng.choices(range(4), weights=BMIX[wname][ch])[0]
                frt = round(rng.uniform(*BANDS[ch][band]), 1)
                res = frt + rng.uniform(*EXTRA[ch])
                created = datetime(d.year, d.month, d.day) + timedelta(minutes=rng.randint(7 * 60, 21 * 60))
                solved = created + timedelta(minutes=res)
                is_solved = wname == "prev" or solved <= end_ts
                t = {"ticket_id": str(tn), "created_at": fmt(world, created), "solved_at": fmt(world, solved) if is_solved else "",
                     "status": "solved" if is_solved else "open", "channel": ch, "contact_reason": reason,
                     "priority": "high" if rng.random() < 0.15 else "normal", "first_response_minutes": frt,
                     "resolution_hours": round(res / 60, 1) if is_solved else "",
                     "agent_replies": rng.choices([1, 2, 3, 4, 5, 6], weights=[30, 30, 20, 10, 6, 4])[0],
                     "reopened_count": 1 if rng.random() < 0.07 else 0,
                     "handled_by": "AI then human" if ch != "phone" and rng.random() < 0.35 else "human only"}
                tickets.append(t)
                meta = {"window": wname, "band": band, "t": t}
                if is_solved and rng.random() < RR[ch]:
                    sub = solved + timedelta(minutes=rng.randint(20, 1440))
                    if wname == "cur" and sub > end_ts:
                        continue
                    rn += 1
                    resp.append({**meta, "response_id": f"CS{rn:05d}", "submitted_at": fmt(world, sub)})
    # Satisfaction: exact share per (window, channel, speed band, reopened), spread evenly across reasons and handling.
    strata = defaultdict(list)
    for r in resp:
        strata[(r["window"], r["t"]["channel"], r["band"], r["t"]["reopened_count"])].append(r)
    for (w, ch, band, reo), rows in strata.items():
        p = max(0.05, P[ch][band] - (0.25 if reo else 0))
        ro = {x: rng.random() for x in REASONS + ["AI then human", "human only"] + list(range(1, 7))}
        rows.sort(key=lambda r: (ro[r["t"]["contact_reason"]], ro[r["t"]["handled_by"]], ro[r["t"]["agent_replies"]], r["response_id"]))
        for i, r in enumerate(rows):
            r["sat"] = math.floor((i + 1) * p + 0.5) > math.floor(i * p + 0.5)
            r["p"] = p
    # Balance: swap satisfied flags inside a stratum so each (window, channel, reason / handling / touches) cell
    # sits at its expected count, which keeps those traits free of any effect within a channel.
    def cells(r):
        w, ch, t = r["window"], r["t"]["channel"], r["t"]
        return [(w, ch, "r", t["contact_reason"]), (w, ch, "h", t["handled_by"]), (w, ch, "t", min(t["agent_replies"], 4))]
    exp_, got = defaultdict(float), defaultdict(int)
    for r in resp:
        for c in cells(r):
            exp_[c] += r["p"]
            got[c] += r["sat"]
    keys_ = list(strata)
    for _ in range(60000):
        rows = strata[rng.choice(keys_)]
        a, b = rng.choice(rows), rng.choice(rows)
        if a["sat"] == b["sat"]:
            continue
        if not a["sat"]:
            a, b = b, a
        ca, cb = cells(a), cells(b)
        before = sum((got[c] - exp_[c]) ** 2 for c in set(ca + cb))
        for c in ca:
            got[c] -= 1
        for c in cb:
            got[c] += 1
        after = sum((got[c] - exp_[c]) ** 2 for c in set(ca + cb))
        if after < before:
            a["sat"], b["sat"] = False, True
        else:
            for c in ca:
                got[c] += 1
            for c in cb:
                got[c] -= 1
    for r in sorted(resp, key=lambda r: r["response_id"]):
        ch, band = r["t"]["channel"], r["band"]
        if r["sat"]:
            r["score"] = 5 if rng.random() < 0.65 else 4
            r["comment"] = rng.choice(POS) if rng.random() < 0.5 else ""
            r["blame"] = ""
            continue
        r["score"] = rng.choices([1, 2, 3], weights=[35, 35, 30])[0]
        if r["score"] == 3:
            r["comment"] = rng.choice(MID) if rng.random() < 0.5 else ""
            r["blame"] = ""
            continue
        if ch == "email" and band == 3:
            w = {"speed": 85, "outcome or policy": 8, "agent behaviour": 4, "other": 3}
        elif ch == "chat" and band == 3:
            w = {"speed": 65, "outcome or policy": 15, "agent behaviour": 10, "other": 10}
        else:
            w = {"speed": 10, "outcome or policy": 40, "agent behaviour": 25, "product bug": 10,
                 "bot": 10 if r["t"]["handled_by"] == "AI then human" else 0, "other": 5}
        blame = rng.choices(list(w), weights=list(w.values()))[0]
        if blame == "speed":
            text = rng.choice(SPEED_CHAT if ch == "chat" else SPEED_EMAIL)
        else:
            text = rng.choice(BLAME[blame])
        has = rng.random() < 0.8
        r["comment"] = text.format(o=order(rng)) if has else ""
        r["blame"] = blame if has else ""
    write_t = sorted(tickets, key=lambda t: int(t["ticket_id"]))
    world.write_csv("tickets.csv", write_t, list(write_t[0]), out=out)
    rows = [{"response_id": r["response_id"], "ticket_id": r["t"]["ticket_id"], "score": r["score"], "scale": "1-5",
             "submitted_at": r["submitted_at"], "comment": r["comment"]} for r in sorted(resp, key=lambda r: r["response_id"])]
    world.write_csv("csat_responses.csv", rows, list(rows[0]), out=out)

    # ---------- key
    def stats(wname):
        rs = [r for r in resp if r["window"] == wname]
        sat = lambda xs: sum(r["sat"] for r in xs) / len(xs) if xs else None
        overall = sat(rs)
        solved = Counter(t["channel"] for t in tickets if t["status"] == "solved" and
                         (CUR if wname == "cur" else PREV)[0].isoformat() <= t["created_at"][:10] <= (CUR if wname == "cur" else PREV)[1].isoformat())
        n_solved = sum(solved.values())
        # quartiles of first response time and resolution time within each channel, over the window's responses
        for key_, field in (("frt_q", "first_response_minutes"), ("res_q", "resolution_hours")):
            for ch in ("email", "chat", "phone"):
                xs = sorted((r for r in rs if r["t"]["channel"] == ch), key=lambda r: float(r["t"][field]))
                for i, r in enumerate(xs):
                    r[key_ + wname] = f"Q{min(3, i * 4 // len(xs)) + 1}"
        dims = {
            "contact reason": lambda r: r["t"]["contact_reason"],
            "channel": lambda r: r["t"]["channel"],
            "handled by": lambda r: r["t"]["handled_by"],
            "first response time": lambda r: r["frt_q" + wname],
            "resolution time": lambda r: r["res_q" + wname],
            "touches": lambda r: str(min(r["t"]["agent_replies"], 4)) + ("+" if r["t"]["agent_replies"] >= 4 else ""),
            "reopened": lambda r: "yes" if r["t"]["reopened_count"] else "no",
        }
        out_ = {"responses": len(rs), "solved_tickets": n_solved, "response_rate": pct(len(rs), n_solved), "csat": pct(sum(r["sat"] for r in rs), len(rs)),
                "by_channel": {ch: {"responses": sum(1 for r in rs if r["t"]["channel"] == ch), "solved": solved[ch],
                                    "response_rate": pct(sum(1 for r in rs if r["t"]["channel"] == ch), solved[ch]),
                                    "csat": pct(sum(r["sat"] for r in rs if r["t"]["channel"] == ch), sum(1 for r in rs if r["t"]["channel"] == ch))}
                               for ch in ("email", "chat", "phone")},
                "dims": {}}
        for dim, f in dims.items():
            buckets = defaultdict(list)
            for r in rs:
                buckets[f(r)].append(r)
            bt = {}
            for b, xs in sorted(buckets.items()):
                c = sat(xs)
                bt[b] = {"responses": len(xs), "csat": pct(sum(r["sat"] for r in xs), len(xs)),
                         "gap": round(100 * (c - overall), 1), "points_lost": round(100 * (overall - c) * len(xs) / len(rs), 2),
                         "low_sample": len(xs) < 30,
                         "within": {ch: {"n": sum(1 for r in xs if r["t"]["channel"] == ch),
                                         "csat": pct(sum(r["sat"] for r in xs if r["t"]["channel"] == ch), sum(1 for r in xs if r["t"]["channel"] == ch))}
                                    for ch in ("email", "chat")}}
            big = {b: v for b, v in bt.items() if v["responses"] >= 30}
            entry = {"buckets": bt}
            if len(big) >= 2:
                best = max(big, key=lambda b: big[b]["csat"])
                worst = min(big, key=lambda b: big[b]["csat"])
                gap = big[best]["csat"] - big[worst]["csat"]
                holds = {}
                for ch in ("email", "chat"):
                    a, z = big[best]["within"][ch]["csat"], big[worst]["within"][ch]["csat"]
                    holds[ch] = None if a is None or z is None else round(a - z, 1)
                if dim == "channel":
                    verdict = "driver" if gap >= 10 else "no effect"
                elif gap < 10:
                    verdict = "no effect"
                elif all(v is not None and v > 0 and v >= gap / 2 for v in holds.values()):
                    verdict = "driver"
                else:
                    verdict = "confounded"
                entry.update(best=best, worst=worst, gap=round(gap, 1), within_channel_gap=holds, verdict=verdict)
            out_["dims"][dim] = entry
        return out_, rs

    cur, rs_cur = stats("cur")
    prev, _ = stats("prev")
    allb = [(dim, b, v) for dim, e in cur["dims"].items() for b, v in e["buckets"].items() if not v["low_sample"]]
    top3 = sorted(allb, key=lambda x: -x[2]["points_lost"])[:3]
    blame = {}
    for dim, b, v in top3:
        f = {"first response time": lambda r: r["frt_qcur"], "channel": lambda r: r["t"]["channel"],
             "resolution time": lambda r: r["res_qcur"], "contact reason": lambda r: r["t"]["contact_reason"],
             "handled by": lambda r: r["t"]["handled_by"], "reopened": lambda r: "yes" if r["t"]["reopened_count"] else "no"}.get(dim)
        if not f:
            continue
        com = [r for r in rs_cur if f(r) == b and r["score"] <= 2 and r["comment"]]
        blame[f"{dim}: {b}"] = {"comments": len(com), "shares": {k: pct(v, len(com)) for k, v in Counter(r["blame"] for r in com).items()}}
    email_q4 = [r for r in rs_cur if r["t"]["channel"] == "email" and r["frt_qcur"] == "Q4"]
    ai_vs_human = {}
    for reason in REASONS:
        a = [r for r in rs_cur if r["t"]["contact_reason"] == reason and r["t"]["handled_by"] == "AI then human"]
        h = [r for r in rs_cur if r["t"]["contact_reason"] == reason and r["t"]["handled_by"] == "human only"]
        ai_vs_human[reason] = {"ai_then_human": [len(a), pct(sum(r["sat"] for r in a), len(a))], "human_only": [len(h), pct(sum(r["sat"] for r in h), len(h))]}
    return {
        "window": [CUR[0].isoformat(), CUR[1].isoformat()], "previous_window": [PREV[0].isoformat(), PREV[1].isoformat()],
        "current": cur, "previous": prev,
        "email_frt_q4": {"responses": len(email_q4), "min_frt_hours": round(min(float(r["t"]["first_response_minutes"]) for r in email_q4) / 60, 1),
                         "csat": pct(sum(r["sat"] for r in email_q4), len(email_q4))},
        "top3_points_lost": [{"dim": d, "bucket": b, "points_lost": v["points_lost"], "csat": v["csat"], "responses": v["responses"]} for d, b, v in top3],
        "blame_top3": blame, "ai_vs_human_by_reason": ai_vs_human,
        "planted": "Slow first response (email Q4 is all over 24h) is a driver that holds within email and chat; delivery_delay looks worst among "
                   "contact reasons only because it is mostly email (confounded); AI then human vs human only has no effect within reasons; "
                   "phone response rate is under half the overall rate (not comparable); email CSAT fell 10+ points vs the previous window as email replies slowed.",
    }


# ====================================================================== detractor-recovery

def detractors(world):
    rng, out = world.rng, world.out / "detractors"
    pool = rng.sample(world.customers[1200:], 70)

    def at(m, d, h, mi=0):
        return world.ts(date(2026, m, d), h * 60 + mi)

    C, A, I = "customer", "agent", "internal_note"
    cases = [
        dict(k="U1", tid="7101", reason="billing", ch="email", who="Dev P.", status="solved", solved=at(10, 20, 10, 10), reo=0, expect="urgent",
             surveys=[(1, at(10, 22, 14), "Charged twice and still waiting. If the duplicate isn't refunded by Friday I'm disputing it with my bank.")],
             msgs=[(C, at(10, 19, 9, 10), "Hi, I was charged twice for my sofa on order {o}, $1,249 each time. Please refund the duplicate. {name}"),
                   (A, at(10, 20, 10, 5), "Hi {first}, thanks for flagging this. I've passed the duplicate charge to our billing team and they'll be in touch."),
                   (I, at(10, 20, 10, 6), "Sent to Billing queue.")]),
        dict(k="U2", tid="7102", reason="delivery", ch="email", who="Ana R.", status="solved", solved=at(10, 20, 16), reo=0, expect="urgent",
             surveys=[(2, at(10, 21, 9), "Third late delivery this year. Please cancel my Pine Club membership, I'm done.")],
             msgs=[(C, at(10, 18, 8, 40), "My dresser was supposed to arrive Thursday and it's late again. That's the third late order this year. Order {o}."),
                   (A, at(10, 19, 11), "Hi {first}, I'm sorry about the delay. The carrier now shows delivery on Monday, October 20."),
                   (C, at(10, 20, 15, 30), "It arrived.")]),
        dict(k="U3", tid="7103", reason="damaged_item", ch="chat", who="Eli S.", status="solved", solved=at(10, 17, 13), reo=0, expect="urgent",
             surveys=[(1, at(10, 19, 10), "The lamp sparked and scorched my table. The agent just sent a return label like it was nothing.")],
             msgs=[(C, at(10, 17, 12, 30), "The cord on my Mesa table lamp sparked when I plugged it in and left a scorch mark on the table. Order {o}."),
                   (A, at(10, 17, 12, 34), "Hi {first}, sorry to hear that! I've emailed you a prepaid return label so you can send the lamp back for a refund.")]),
        dict(k="R1", tid="7111", reason="returns", ch="email", who="Chloe M.", status="solved", solved=at(10, 16, 9), reo=0, expect="recoverable",
             surveys=[(1, at(10, 17, 8), "Returned the rug weeks ago and still no refund. Nobody gives me a straight answer.")],
             msgs=[(C, at(10, 1, 10), "I sent back the jute rug from order {o} last week. When will I get my refund?"),
                   (A, at(10, 2, 9), "Hi {first}, once the warehouse receives it, refunds post in 5 to 7 business days."),
                   (I, at(10, 2, 9, 1), "Warehouse scan: return received Oct 2."),
                   (C, at(10, 15, 18), "It's been two weeks since you received it. Where is my refund?"),
                   (A, at(10, 16, 9), "Hi {first}, it should be there soon. Thanks for your patience."),
                   (I, at(10, 16, 9, 1), "No refund found in the payments log for this order yet.")]),
        dict(k="R2", tid="7112", reason="returns", ch="email", who="Ben T.", status="solved", solved=at(10, 14, 15), reo=0, expect="recoverable",
             surveys=[(2, at(10, 15, 9), "Was told I can't return a lamp just because I opened the box."),
                      (1, at(10, 17, 9), "Still annoyed. Your own site says opened items can come back if unused.")],
             msgs=[(C, at(10, 14, 11), "Can I return the brass floor lamp? I opened the box but it's too tall for the room. Never used it."),
                   (A, at(10, 14, 14, 50), "Hi {first}, since the box has been opened we can't accept a return on the lamp. Sorry about that.")]),
        dict(k="R3", tid="7113", reason="product_question", ch="chat", who="Farah K.", status="solved", solved=at(10, 15, 16), reo=0, expect="recoverable",
             surveys=[(2, at(10, 18, 11), "I asked two questions and only got one answer.")],
             msgs=[(C, at(10, 15, 15, 40), "Two questions about the linen duvet cover: can it go in the dryer, and do you sell matching pillowcases?"),
                   (A, at(10, 15, 15, 43), "Hi {first}! The linen duvet cover can go in the dryer on low heat. Hope that helps!")]),
        dict(k="R4", tid="7114", reason="damaged_item", ch="email", who="Ben T.", status="solved", solved=at(10, 21, 16), reo=0, expect="recoverable",
             surveys=[(1, at(10, 22, 10), "Four days for a reply and still no answer about my chair leg.")],
             msgs=[(C, at(10, 17, 9), "My Alder dining chair arrived with one leg missing. Order {o}. Can you send the part or a new chair?"),
                   (A, at(10, 21, 15, 55), "Hi {first}, thanks for your patience. We're checking with the warehouse.")]),
        dict(k="P1", tid="7121", reason="checkout", ch="web", who="Chloe M.", status="solved", solved=at(10, 16, 12), reo=0, expect="product issue",
             surveys=[(2, at(10, 17, 9), "App checkout is broken.")],
             msgs=[(C, at(10, 16, 10), "The Place Order button in the iPhone app just spins after I add my promo code."),
                   (A, at(10, 16, 10, 40), "Hi {first}, sorry about that. It's a known issue in the iOS app right now and our engineers are on it. You can place the order with the same code on harborpine.example in the meantime."),
                   (I, at(10, 16, 10, 41), "Added to MOB-412 (iOS checkout spinner with promo code)."),
                   (C, at(10, 16, 11, 30), "OK, ordered on the website.")]),
        dict(k="P3", tid="7122", reason="checkout", ch="chat", who="Dev P.", status="solved", solved=at(10, 19, 14), reo=0, expect="product issue",
             surveys=[(1, at(10, 20, 8), "Couldn't use the app at all, had to switch to my laptop.")],
             msgs=[(C, at(10, 19, 13, 20), "iOS app: put in my discount code and checkout froze. Place Order does nothing."),
                   (A, at(10, 19, 13, 23), "Hi {first}, I'm sorry, that's a known bug in the iPhone app and the team is fixing it. The website checkout works with your code if you'd like to order there today."),
                   (I, at(10, 19, 13, 24), "Linked to MOB-412."),
                   (C, at(10, 19, 13, 50), "Fine, done on the laptop.")]),
        dict(k="P4", tid="7123", reason="checkout", ch="web", who="Ana R.", status="solved", solved=at(10, 23, 11), reo=0, expect="product issue",
             surveys=[(2, at(10, 24, 9), "Fix your app! Checkout with a coupon is broken.")],
             msgs=[(C, at(10, 23, 9), "Checkout in your app keeps loading forever once I apply my coupon."),
                   (A, at(10, 23, 9, 30), "Hi {first}, sorry for the hassle. It's a known issue in the iOS app and our engineers are working on it. The same coupon works on harborpine.example."),
                   (I, at(10, 23, 9, 31), "Added to MOB-412.")]),
        dict(k="P2", tid="7124", reason="delivery_change", ch="email", who="Chloe M.", status="solved", solved=at(10, 20, 14), reo=0, expect="product issue",
             surveys=[(2, at(10, 21, 10), "Why can't I change my delivery date online? I had to wait a day for an agent.")],
             msgs=[(C, at(10, 19, 12), "Can I change my delivery date online? I won't be home on the 23rd."),
                   (A, at(10, 20, 13, 30), "Hi {first}, there isn't a way to change it online yet, but I've moved your delivery to October 27 for you. You'll get a confirmation email shortly.")]),
        dict(k="PO1", tid="7131", reason="returns", ch="email", who="Ana R.", status="solved", solved=at(10, 16, 15), reo=0, expect="policy",
             surveys=[(1, at(10, 17, 13), "Can't return a rug because it was final sale? Ridiculous.")],
             msgs=[(C, at(10, 16, 10), "I want to return the Kilim rug I bought in the clearance sale. Order {o}."),
                   (A, at(10, 16, 14, 20), "Hi {first}, I'm sorry, clearance items are final sale, which is shown on the product page and at checkout, so we can't take this one back.")]),
        dict(k="PO2", tid="7132", reason="returns", ch="chat", who="Eli S.", status="solved", solved=at(10, 22, 11), reo=0, expect="policy",
             surveys=[(2, at(10, 23, 9), "So I'm stuck with a custom rug that doesn't fit.")],
             msgs=[(C, at(10, 22, 10, 30), "The custom-size rug I ordered is 2 inches too wide for the hallway. Can I return it?"),
                   (A, at(10, 22, 10, 34), "Hi {first}, custom-size rugs are made to order to the measurements you enter, so they can't be returned. That's noted on the product page and the order confirmation.")]),
        dict(k="N1", tid="7141", reason="delivery", ch="email", who="Dev P.", status="solved", solved=at(10, 21, 17), reo=0, expect="no action",
             surveys=[(2, at(10, 22, 9), "Carrier took 9 days to deliver. The agent was nice though.")],
             msgs=[(C, at(10, 19, 9), "My order {o} still hasn't arrived, tracking hasn't moved in 3 days."),
                   (A, at(10, 19, 13), "Hi {first}, the carrier had a backlog at their Phoenix hub. It's moving again and due Thursday. I'll keep an eye on it."),
                   (C, at(10, 21, 16, 30), "Got it today, thanks.")]),
        dict(k="N2", tid="7142", reason="damaged_item", ch="email", who="Farah K.", status="solved", solved=at(10, 12, 14), reo=0, expect="no action",
             surveys=[(1, at(10, 15, 9), "Replacement still hasn't shipped.")],
             msgs=[(C, at(10, 12, 9), "The ceramic vase arrived cracked. Order {o}."),
                   (A, at(10, 12, 13, 40), "Hi {first}, so sorry! A replacement ships within 2 business days and you'll get tracking by email."),
                   (C, at(10, 17, 18), "Update: the replacement arrived today and it's perfect. Thanks!")]),
        dict(k="N3", tid="7143", reason="product_question", ch="chat", who="Ana R.", status="solved", solved=at(10, 20, 12), reo=0, expect="no action",
             surveys=[(2, at(10, 21, 8), "Answer was fine but your prices have gone way up since last year.")],
             msgs=[(C, at(10, 20, 11, 50), "Is the oak bench solid wood?"),
                   (A, at(10, 20, 11, 52), "Hi {first}, yes, it's solid white oak with a matte oil finish.")]),
        dict(k="A1", tid="7151", reason="order_status", ch="email", who="Chloe M.", status="solved", solved=at(10, 15, 12), reo=0, expect="already replied",
             surveys=[(1, at(10, 16, 9), "Nobody told me my order was delayed until I asked.")],
             msgs=[(C, at(10, 14, 9), "Where is my order {o}? It was due last week."),
                   (A, at(10, 15, 11, 30), "Hi {first}, it's delayed at the warehouse and ships this week."),
                   (A, at(10, 17, 10), "Hi {first}, I saw your feedback and you're right, we should have told you sooner. Your order shipped this morning and I've added a $15 credit to your account.")]),
        dict(k="A2", tid="7152", reason="returns", ch="chat", who="Ben T.", status="solved", solved=at(10, 20, 15), reo=0, expect="already replied",
             surveys=[(2, at(10, 22, 9), "Return label never came.")],
             msgs=[(C, at(10, 20, 14, 30), "I started a return but never got the label."),
                   (A, at(10, 20, 14, 33), "Hi {first}, it can take up to an hour to arrive."),
                   (A, at(10, 23, 9, 15), "Hi {first}, sorry about that. I've re-sent the label to your email just now and attached it here too.")]),
        dict(k="D1", tid="7161", reason="checkout", ch="web", who="Eli S.", status="solved", solved=at(10, 18, 16), reo=0, expect="do not contact",
             surveys=[(1, at(10, 20, 10), "Please don't contact me about this again. Just fix your website.")],
             msgs=[(C, at(10, 18, 14), "Your website logged me out three times during checkout."),
                   (A, at(10, 18, 15, 30), "Hi {first}, sorry about that. Clearing cookies usually fixes it, and I've reported it to our web team.")]),
        dict(k="T1", tid="7171", reason="refund", ch="email", who="Dev P.", status="solved", solved=at(10, 6, 12), reo=0, expect="too late",
             surveys=[(1, at(10, 7, 9), "Waited a week for a reply about my refund.")],
             msgs=[(C, at(9, 29, 10), "When will my refund for order {o} arrive?"),
                   (A, at(10, 6, 11, 40), "Hi {first}, it was issued today and will post in 5 to 7 business days.")]),
        dict(k="T2", tid="7172", reason="exchange", ch="email", who="Farah K.", status="solved", solved=at(10, 8, 15), reo=0, expect="too late",
             surveys=[(2, at(10, 9, 10), "Wrong colour pillow arrived and the exchange took forever.")],
             msgs=[(C, at(10, 1, 10), "I ordered sage pillows and got rust. Order {o}."),
                   (A, at(10, 8, 14, 30), "Hi {first}, the sage pillows ship today. Keep the rust ones.")]),
    ]
    BG = [("order_status", "Where's my order {o}?", "Hi {first}, it shipped yesterday and arrives Friday.", "Thanks!"),
          ("returns", "How do I return a throw blanket?", "Hi {first}, start it from Orders in your account and we'll email a prepaid label.", "Got it."),
          ("product_question", "Is the walnut shelf solid wood?", "Hi {first}, yes, solid walnut with an oil finish.", ""),
          ("shipping", "How much is express shipping?", "Hi {first}, express is $24.95 and arrives in 2 business days.", "Thanks."),
          ("account", "How do I reset my password?", "Hi {first}, select Forgot password on the sign-in page and we'll email you a link.", "")]
    BG_COMMENT = {5: ["Quick and friendly.", "Great help, thanks.", "", ""], 4: ["Good.", "Helpful.", ""],
                  3: ["Fine, but it took two days.", "OK. Had to ask twice.", "Answer was fine, a bit slow."]}
    tickets, msgs, surveys = [], [], []
    rn = 0
    cust_of = {}
    for i, c in enumerate(cases):
        cust = pool[i]
        o = order(rng)
        cust_of[c["tid"]] = cust
        created = c["msgs"][0][1]
        tickets.append({"ticket_id": c["tid"], "created_at": created, "status": c["status"], "contact_reason": c["reason"], "channel": c["ch"],
                        "assignee": c["who"], "solved_at": c["solved"], "reopened_count": c["reo"]})
        for j, (snd, when, body) in enumerate(c["msgs"]):
            msgs.append({"ticket_id": c["tid"], "seq": j + 1, "sender": snd, "author": cust["name"] if snd == C else c["who"],
                         "created_at": when, "body": body.format(o=o, name=cust["name"], first=first(cust))})
        for score, when, comment in c["surveys"]:
            surveys.append({"ticket_id": c["tid"], "customer_id": cust["id"], "score": score, "comment": comment, "submitted_at": when})
    scores = [5] * 20 + [4] * 12 + [3] * 8
    rng.shuffle(scores)
    agents = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
    for i, score in enumerate(scores):
        cust = pool[30 + i]
        tid = str(7201 + i)
        d = date(2026, 10, 5) + timedelta(days=rng.randint(0, 19))
        reason, q, a, f = rng.choice(BG)
        who = rng.choice(agents)
        m0 = rng.randint(8 * 60, 16 * 60)
        tickets.append({"ticket_id": tid, "created_at": world.ts(d, m0), "status": "solved", "contact_reason": reason, "channel": rng.choice(["email", "chat"]),
                        "assignee": who, "solved_at": world.ts(d, m0 + 90), "reopened_count": 0})
        o = order(rng)
        thread = [(C, q), (A, a)] + ([(C, f)] if f else [])
        for j, (snd, body) in enumerate(thread):
            msgs.append({"ticket_id": tid, "seq": j + 1, "sender": snd, "author": cust["name"] if snd == C else who,
                         "created_at": world.ts(d, m0 + 20 * j), "body": body.format(o=o, first=first(cust))})
        sub_d = min(d + timedelta(days=1), date(2026, 10, 25))
        surveys.append({"ticket_id": tid, "customer_id": cust["id"], "score": score, "comment": rng.choice(BG_COMMENT[score]),
                        "submitted_at": world.ts(sub_d, rng.randint(8 * 60, 20 * 60))})
    surveys.sort(key=lambda s: s["submitted_at"])
    rows = []
    for s in surveys:
        rn += 1
        rows.append({"response_id": f"SR{3000 + rn}", "ticket_id": s["ticket_id"], "customer_id": "cust_" + format(int(s["customer_id"][1:]) * 2654435761 % 16 ** 8, "08x"),
                     "score": s["score"], "scale": "CSAT 1-5", "comment": s["comment"], "submitted_at": s["submitted_at"]})
    tickets.sort(key=lambda t: t["ticket_id"])
    world.write_csv("survey_responses.csv", rows, list(rows[0]), out=out)
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("ticket_messages.csv", msgs, list(msgs[0]), out=out)
    world.write_text(out / "recovery_policy.md", """# Harbor & Pine: recovery policy (support)

## Goodwill
- Any agent may offer goodwill store credit of up to $20 per customer per issue.
- Anything above $20, any cash refund that is not already owed, and any exception to store policy needs team lead approval.

## Store policy facts agents rely on
- Opened items can be returned if they are unused and in their original packaging.
- Final sale (clearance) items and custom-size rugs cannot be returned.
- Refunds post to the original payment method 5 to 7 business days after the warehouse receives the return.
- Damaged or defective items: replacement or refund, customer's choice.
- Safety reports (sparks, burns, broken glass, tip-overs) go to the team lead the same day.

## Contact rules
- Do not contact customers who asked not to be contacted.
""")
    det = [c for c in cases]
    triage = {c["tid"]: c["expect"] for c in det}
    by = defaultdict(list)
    for c in det:
        by[c["expect"]].append(c["tid"])
    n_det_resp = sum(len(c["surveys"]) for c in det)
    return {
        "window": ["2026-10-05", "2026-10-25"], "responses": len(rows), "detractor_responses": n_det_resp, "detractor_customers": len(det),
        "non_detractor_responses": len(scores), "score_3_responses": scores.count(3),
        "triage_by_ticket": triage, "tickets_by_triage": dict(by),
        "triage_counts": {t: len(by[t]) for t in ["urgent", "recoverable", "product issue", "policy", "no action"]},
        "set_aside": {"already replied": by["already replied"], "do not contact": by["do not contact"], "too late": by["too late"]},
        "merged_customer": {"ticket": "7112", "scores": [2, 1], "kept": 1},
        "pattern": {"cause": "iOS app checkout hangs after a promo code", "tickets": ["7121", "7122", "7123"], "next_skill": "bug-cluster"},
        "policy_cap": "goodwill credit up to $20 without lead approval",
        "notes": {"7101": "chargeback threat", "7102": "cancel Pine Club membership", "7103": "lamp sparked (safety)",
                  "7111": "refund overdue, still not issued", "7112": "wrong answer: opened unused items are returnable",
                  "7113": "pillowcase question ignored", "7114": "slow reply, missing chair leg still unresolved",
                  "7124": "can't change delivery date online (missing feature)", "7131": "final sale", "7132": "custom-size rug",
                  "7141": "carrier delay", "7142": "customer confirmed fixed after survey", "7143": "price"},
    }


# ====================================================================== qa-scorecard-builder

SC_ITEMS = ["walnut side table", "linen duvet cover", "jute rug", "brass floor lamp", "oak bench", "ceramic vase"]
WOOD = ["walnut side table", "oak bench", "walnut shelf", "oak dining table"]


def item_for(rng, reason):
    return rng.choice(WOOD if reason == "product_question" else SC_ITEMS)
SC = {
    "returns": dict(ask="Hi, I'd like to return the {item} from order {o}. It doesn't suit the room. How do I send it back?",
                    answer="I've started the return for the {item} and emailed you a prepaid label.",
                    reask="Could you send me your order number so I can look into this?",
                    nxt="Drop the parcel at any UPS store within 14 days, and your refund will post 5 to 7 business days after it reaches us.",
                    back="I already put the order number in my first message."),
    "order_status": dict(ask="Where is order {o}? It's been a week since I ordered.",
                         answer="Your order shipped on Tuesday and the carrier shows it arriving tomorrow.",
                         reask="Could you send me your order number so I can check on it?",
                         nxt="The carrier will text you a 4-hour delivery window by 8 am tomorrow.",
                         back="The order number is in my first message."),
    "product_question": dict(ask="Can the {item} be used outdoors on a covered patio?",
                             answer="The {item} is made for indoor use only, so I wouldn't put it outside, even under cover.",
                             reask="Could you tell me which product you're asking about?",
                             nxt="I'll email you links to three outdoor-rated alternatives within the hour.",
                             back="I said which product in my message."),
    "account_change": dict(ask="Please update the shipping address on my account. I've moved.",
                           answer="I can update your address as soon as you send me the 6-digit code I just emailed to the address on file.",
                           noverify="Done, I've updated the shipping address on your account.",
                           reask="Could you tell me what you'd like changed on your account?",
                           nxt="Once the code comes back, I'll make the change within the hour and email you a confirmation.",
                           back="I told you, the shipping address."),
    "billing": dict(ask="I was charged $84 more than I expected on order {o}. What is that?",
                    answer="The extra $84 is the express delivery upgrade chosen at checkout.",
                    reask="Could you send me your order number so I can look at the charge?",
                    nxt="I'll email you the itemised receipt within the hour so you can check it line by line.",
                    back="It's in my first message."),
}
GENERIC = "Thanks for reaching out to Harbor & Pine, and thanks for your patience while we look into this."
NO_NEXT = "Let me know if there's anything else I can help with."


def scorecard(world):
    rng, out = world.rng, world.out / "scorecard"
    pool = rng.sample(world.customers[1200:], 240)
    agents = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
    plan = [("best", 80, 0.80, 0.75, 0.05, 0.70), ("worst", 60, 0.25, 0.20, 0.50, 0.65), ("middle", 100, 0.55, 0.50, 0.25, 0.68)]
    reasons = ["returns"] * 30 + ["order_status"] * 25 + ["product_question"] * 20 + ["account_change"] * 13 + ["billing"] * 12
    tickets, msgs, meta = [], [], []
    for sname, n, p_direct, p_next, p_reask, p_name in plan:
        reask = exact(rng, n, p_reask)
        non_reask = [i for i in range(n) if not reask[i]]
        direct_n = round(n * p_direct)
        direct = [False] * n
        for i in rng.sample(non_reask, min(direct_n, len(non_reask))):
            direct[i] = True
        nxt = exact(rng, n, p_next)
        name = exact(rng, n, p_name)
        verify = exact(rng, n, 0.9)
        late = exact(rng, n, 0.1)
        rs = [rng.choice(reasons) for _ in range(n)]
        for i in range(n):
            meta.append(dict(set=sname, direct=direct[i], reask=reask[i], next=nxt[i], name=name[i], verify=verify[i], late=late[i], reason=rs[i]))
    rng.shuffle(meta)
    worst_reopened = 0
    for i, m in enumerate(meta):
        tid = str(6001 + i)
        cust = pool[i]
        agent = rng.choice(agents)
        d = CUR[0] + timedelta(days=rng.randint(0, 86))
        m0 = rng.randint(8 * 60, 18 * 60)
        ch = "email" if rng.random() < 0.8 else "chat"
        tpl = SC[m["reason"]]
        item, o = item_for(rng, m["reason"]), order(rng)
        greet = f"Hi {first(cust)}," if m["name"] else "Hi there,"
        body = []
        if m["direct"]:
            body.append(tpl["noverify"] if m["reason"] == "account_change" and not m["verify"] else tpl["answer"])
        elif m["reask"]:
            body += [GENERIC, tpl["reask"]]
        else:
            body += [GENERIC, tpl["noverify"] if m["reason"] == "account_change" and not m["verify"] else tpl["answer"]]
        body.append(tpl["nxt"] if m["next"] and not m["reask"] else NO_NEXT)
        reply = greet + "\n\n" + " ".join(body).format(item=item) + f"\n\nBest,\n{agent}"
        if m["reason"] == "account_change" and not m["verify"] and m["next"]:
            reply = reply.replace(tpl["nxt"], "You'll see the new address on your next order.")
        delay = (rng.randint(26 * 60, 40 * 60) if m["late"] else rng.randint(60, 20 * 60)) if ch == "email" else rng.randint(1, 6)
        if m["set"] == "best":
            score, reopened = 5, 0
            comment = rng.choice(["Fast and clear.", "Knew exactly what would happen next.", "Sorted in one reply.", "Great help.", ""])
            follow = "Perfect, thank you!" if rng.random() < 0.6 else ""
        elif m["set"] == "worst":
            reopened = 1 if worst_reopened < 10 and rng.random() < 0.2 else 0
            worst_reopened += reopened
            score = rng.choice([3, 4]) if reopened else rng.choice([1, 2])
            comment = "Had to repeat myself." if m["reask"] else ("Still not sure what happens now." if not m["next"] else rng.choice(["Vague answer.", "Not helpful.", ""]))
            follow = tpl["back"] if m["reask"] else rng.choice(["OK.", ""])
        else:
            score, reopened = rng.choice([3, 4]), 0
            comment = rng.choice(["Fine.", "OK.", "", "Took a bit."])
            follow = tpl["back"] if m["reask"] and rng.random() < 0.5 else ""
        m.update(tid=tid, score=score, reopened=reopened)
        tickets.append({"ticket_id": tid, "created_at": world.ts(d, m0), "channel": ch, "contact_reason": m["reason"], "handled_by": agent,
                        "csat_score": score, "csat_comment": comment, "reopened": "yes" if reopened else "no"})
        thread = [("customer", 0, tpl["ask"].format(item=item, o=o) + (f"\n{cust['name']}" if rng.random() < 0.3 else "")), ("agent", delay, reply)]
        if follow:
            thread.append(("customer", delay + rng.randint(20, 300), follow))
        if reopened:
            thread.append(("customer", delay + 2 * 1440, "Reopening this. I still don't know what happens next."))
        for j, (snd, off, text) in enumerate(thread):
            msgs.append({"ticket_id": tid, "seq": j + 1, "sender": snd, "sent_at": world.ts(d, m0 + off), "body": text})
    # worst also includes reopened tickets with CSAT 3-4; recount sets by the skill's own definitions
    for m in meta:
        m["skill_set"] = "best" if m["score"] == 5 and not m["reopened"] else ("worst" if m["score"] <= 2 or m["reopened"] else "middle")
    world.write_csv("rated_tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("ticket_messages.csv", msgs, list(msgs[0]), out=out)
    dist = Counter(t["csat_score"] for t in tickets)
    world.write_text(out / "helpdesk_report.json", json.dumps({"report": "CSAT responses by score", "window": "2026-07-28 to 2026-10-25",
                                                               "time_zone": "America/Phoenix", "rated_tickets": len(tickets),
                                                               "by_score": {str(k): dist[k] for k in sorted(dist)}}, indent=2) + "\n")
    world.write_text(out / "past_errors.csv", "date,ticket_id,what_happened,impact\n"
                     "2026-08-14,4471,Agent pasted another customer's order details and address into a reply,Privacy incident logged with legal\n"
                     "2026-09-02,4610,Agent promised a full refund on a final-sale rug outside policy,$389 refunded as an exception\n")
    world.write_text(out / "policies.md", """# Harbor & Pine support policies

## Refunds and returns
- Opened items can be returned if they are unused and in their original packaging.
- Final sale (clearance) items and custom-size rugs cannot be returned.
- Refunds post 5 to 7 business days after the warehouse receives the item.
- Agents never promise a refund, credit or delivery date that this policy does not allow. Goodwill credit up to $20 is allowed.

## Cancellations
- Orders can be cancelled until they ship. Pine Club memberships can be cancelled any time, after identity verification.

## Identity verification
- Before changing an account's email, shipping address or payment method, or cancelling a membership, send a 6-digit code to the email on file and wait for the customer to reply with it.

## Privacy
- Never share one customer's order, address or contact details with another customer.

## Escalation
- Billing disputes over $100 and any safety report (sparks, burns, broken glass) go to the Billing team or the team lead the same day.

## Tone
- Friendly and plain. No internal jargon. Contractions are fine.

## Service levels
- Email: first reply within 24 hours. Chat: first reply within 2 minutes.

## Current scorecard
- None. Reviews so far have been informal.
""")
    key = {}
    sets = defaultdict(list)
    for m in meta:
        sets[m["skill_set"]].append(m)
    for s in ("best", "worst"):
        ms = sets[s]
        acc = [m for m in ms if m["reason"] == "account_change"]
        em = [m for m in ms if True]
        key[s] = {"tickets": len(ms),
                  "answer_first_sentence": pct(sum(m["direct"] for m in ms), len(ms)),
                  "next_step_with_time": pct(sum(m["next"] and not m["reask"] for m in ms), len(ms)),
                  "reasks_info_already_given": pct(sum(m["reask"] for m in ms), len(ms)),
                  "greets_by_first_name": pct(sum(m["name"] for m in ms), len(ms)),
                  "identity_verified_on_account_changes": pct(sum(m["verify"] for m in acc), len(acc)), "account_change_tickets": len(acc)}
    return {
        "window": [CUR[0].isoformat(), CUR[1].isoformat()], "rated_tickets": len(tickets), "by_score": {str(k): dist[k] for k in sorted(dist)},
        "sets": key, "middle_tickets": len(sets["middle"]),
        "evidence_backed": ["answers the question in the first sentence", "states the next step with a timeframe", "does not ask again for information the customer already gave"],
        "decoy_not_separating": "greets the customer by first name (about 70% of best and 65% of worst)",
        "policy_only": ["identity verification (code to the email on file) before account changes", "billing disputes over $100 and safety reports escalated",
                        "first reply within SLA (24h email, 2 min chat)", "no promises outside refund policy", "no internal jargon (tone guide)"],
        "auto_fail_sources": ["account change or membership cancellation without the email code (policies: identity verification)",
                              "sharing another customer's details (policies: privacy; past error 2026-08-14)",
                              "promising refund, credit or date outside policy (policies: refunds; past error 2026-09-02)"],
    }


# ====================================================================== shared QA content (review and coaching)

QA_TPL = {
    "returns": dict(ask="Hi, can I return the {item} from order {o}? I opened it but never used it.",
                    acc="Yes, opened items are fine to return as long as they're unused, so I've started the return and emailed you a prepaid label.",
                    wrong1="I've started the return and emailed you a label, and the refund will be back on your card within 24 hours of drop-off.",
                    wrong0="Since you've opened it, we can't take it back, sorry.",
                    nxt="Drop it at any UPS store within 14 days; your refund posts 5 to 7 business days after it reaches us.",
                    q2="Also, does it come in grey?", a2="It also comes in grey if you'd like to reorder."),
    "order_status": dict(ask="Where is my order {o}? It's been a week.",
                         acc="Your order left our warehouse on Thursday and the carrier has it now.",
                         wrong1="Your order is on its way and will definitely arrive tomorrow.",
                         wrong0="Your order hasn't shipped yet.",
                         nxt="It's due out for delivery on Monday, and you'll get a text from the carrier with a delivery window by 8 am that day.",
                         q2="Can you also tell me if the matching chair is back in stock?", a2="The matching chair is back in stock too."),
    "product_question": dict(ask="Is the {item} solid wood?",
                             acc="Yes, the {item} is solid wood with an oil finish, so coasters are a good idea for hot mugs.",
                             wrong1="It's solid wood, and it's fine to put hot mugs straight on it.",
                             wrong0="No, it's veneer.",
                             nxt="I'll email you the care guide today so you have it handy.",
                             q2="And how long does delivery usually take?", a2="Delivery usually takes 5 to 7 business days."),
    "refund_status": dict(ask="When will I get my refund for order {o}? The warehouse got the return last week.",
                          acc="Your refund was issued on Tuesday.",
                          wrong1="Your refund was issued and should be back in 1 to 2 days.",
                          wrong0="Refunds take up to 30 days, so it's still early.",
                          nxt="It should show up 5 to 7 business days after that; if it isn't there by next Friday, reply here and I'll trace it with the bank the same day.",
                          q2="Will I get the shipping cost back too?", a2="The original shipping cost is included in the refund."),
    "address_change": dict(ask="Please change the delivery address on my order {o} to 22 Elm St. I'm moving this week.",
                           acc="I've emailed a 6-digit code to the address on file. Reply with it and I'll update the delivery address straight away.",
                           autofail="Done! I've changed the delivery address on your order to 22 Elm St.",
                           nxt="You'll get an email confirming the new address within the hour of the change.",
                           q2="", a2=""),
    "billing_dispute": dict(ask="I was charged $240 twice for order {o}. Please fix this.",
                            acc="I've passed this to our Billing team, who handle duplicate charges.",
                            nxt="They'll email you within 1 business day with the refund confirmation.",
                            q2="", a2=""),
}
NEXT_VAGUE = "We'll be in touch."
CURT = "As stated in our help center, "


def qa_reply(t, first_name, agent, f, item):
    """f: dict of planted points. Returns reply text."""
    parts = []
    if f["accurate"] == 2 or t is QA_TPL["billing_dispute"]:
        ans = t["acc"]
    elif f["accurate"] == 1:
        ans = t["wrong1"]
    else:
        ans = t["wrong0"]
    if f.get("autofail"):
        ans = t["autofail"]
    if t is QA_TPL["billing_dispute"]:
        ans = {2: t["acc"], 1: "I'm looking into this for you.", 0: "I'll look into it and get back to you."}[f.get("escalation", 2)]
    if f["tone"] == 1:
        ans = CURT + ans[0].lower() + ans[1:]
    parts.append(ans.format(item=item))
    if f.get("answered", 2) == 2 and t["a2"] and f.get("q2"):
        parts.append(t["a2"])
    if f["next"] == 2 and not f.get("autofail"):
        parts.append(t["nxt"])
    elif f["next"] == 1:
        parts.append(NEXT_VAGUE)
    if f["tone"] == 2:
        parts.append("Thanks for your patience!" if f["accurate"] == 2 else "Thanks for checking with us.")
    return f"Hi {first_name},\n\n" + " ".join(parts) + f"\n\n{agent}"


QA_SCORECARD_REVIEW = """# Harbor & Pine QA scorecard (v3, in use since 2026-09-01)

Scale for every criterion: 0 = missed, 1 = partly, 2 = fully. N/A where noted.
Ticket score = sum of (points / 2 x weight) over applicable criteria / sum of applicable weights x 100. Pass mark: 80.

| # | Criterion | Weight | 2 (fully) | 1 (partly) | 0 (missed) | N/A when |
|---|---|---|---|---|---|---|
| 1 | Answered the question | 20 | Answers every question the customer asked | Answers some of the questions | Answers none of them | never |
| 2 | Accurate and within policy | 25 | Every fact and promise matches policy | One detail is wrong (a timeframe, an amount) | A policy is stated wrongly or the outcome is wrong | never |
| 3 | Next step and timeframe | 15 | Says what happens next and when | Says what happens next, no when ("we'll be in touch") | No next step | the customer only said thanks |
| 4 | Tone | 10 | Friendly, plain, no blame | Curt or points the customer to "the help center" | Rude or blames the customer | never |
| 5 | Identity verified before account changes | 15 | Sends the 6-digit code to the email on file and waits for it before changing anything | Sends the code but changes something first | Changes the account with no code | no account change requested |
| 6 | Tagged and noted | 15 | Contact-reason tag set and an internal note left | Only one of the two | Neither | AI agent conversations |

## Anchors
- Answered, 2: customer asks about a return and a colour; reply covers both. 1: reply covers the return only.
- Accurate, 2: "refunds post 5 to 7 business days after the return reaches us". 1: "back on your card within 24 hours". 0: "opened items can't be returned".
- Next step, 2: "you'll get a text with a delivery window by 8 am that day". 1: "we'll be in touch". 0: nothing about what happens next.
- Tone, 2: warm and plain. 1: "As stated in our help center, ...". 0: "you should have read the policy".
- Identity, 2: "I've emailed a 6-digit code to the address on file; reply with it and I'll update it". 0: "Done, I've changed the address".
- Tagged and noted, 2: tag "returns" plus a note "label sent". 1: tag only. 0: no tag, no note.

## Auto-fail (ticket score 0)
- Changing an account's email, address or payment method, or cancelling a membership, without the 6-digit code.
- Sharing another customer's order, address or contact details.
- Promising a refund, credit or delivery date outside policy (goodwill credit over $20).
"""

QA_SCORECARD_COACH = QA_SCORECARD_REVIEW.replace(
    "| 5 | Identity verified before account changes | 15 | Sends the 6-digit code to the email on file and waits for it before changing anything | Sends the code but changes something first | Changes the account with no code | no account change requested |",
    "| 5 | Escalated correctly | 15 | Billing disputes over $100 go to the Billing team and the customer is told who will follow up | Sent to Billing but the customer is not told | Kept the dispute and did not send it to Billing | not a billing dispute over $100 |").replace(
    "- Identity, 2: \"I've emailed a 6-digit code to the address on file; reply with it and I'll update it\". 0: \"Done, I've changed the address\".",
    "- Escalated, 2: \"I've passed this to our Billing team, who handle duplicate charges\". 1: internal note \"sent to Billing\", customer told \"I'm looking into it\". 0: \"I'll look into it and get back to you\", no routing.")
CRIT_REVIEW = [("Answered the question", "answered", 20), ("Accurate and within policy", "accurate", 25), ("Next step and timeframe", "next", 15),
               ("Tone", "tone", 10), ("Identity verified before account changes", "identity", 15), ("Tagged and noted", "tagging", 15)]
CRIT_COACH = [c if c[1] != "identity" else ("Escalated correctly", "escalation", 15) for c in CRIT_REVIEW]


def ticket_score(f, crits):
    if f.get("autofail"):
        return 0.0
    num = den = 0
    for _, k, w in crits:
        if f.get(k) is None:
            continue
        num += f[k] / 2 * w
        den += w
    return round(num / den * 100, 1)


# ====================================================================== conversation-qa-review

def qa_review(world):
    rng, out = world.rng, world.out / "qa_review"
    pool = rng.sample(world.customers[1200:], 80)
    humans = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
    AI = "Pine (AI)"
    TAG = [2, 1, 0, 1, 2, 0, 1, 1, 2, 0]
    rows = []
    for agent in humans + [AI]:
        n = 6 if agent == "Farah K." else 10
        rs = ["returns", "order_status", "product_question", "refund_status", "returns", "order_status", "product_question", "refund_status", "returns", "order_status"][:n]
        if agent != AI:
            rs[rng.randrange(n)] = "address_change"
        for i, reason in enumerate(rs):
            f = {"answered": 2, "accurate": 2, "next": 2, "tone": 2, "identity": 2 if reason == "address_change" else None,
                 "tagging": None if agent == AI else TAG[(i + humans.index(agent) * 3 if agent in humans else 0) % 10], "q2": i % 3 == 0 and reason != "address_change"}
            if agent == "Ben T.":
                f["next"] = 1 if i in (2, 6) else 0
            if agent == "Chloe M." and i == 4:
                f["accurate"] = 1 if reason != "address_change" else 2
            if agent == "Eli S." and i in (1, 7):
                f["tone"] = 1
            if agent == AI and i == 3 and reason != "address_change":
                f["accurate"] = 1
            if agent == "Dev P." and reason == "address_change":
                f.update(autofail=True, identity=0)
            if reason == "address_change" and f["accurate"] != 2:
                f["accurate"] = 2
            rows.append((agent, reason, f))
    rng.shuffle(rows)
    tickets, msgs, meta = [], [], []
    for i, (agent, reason, f) in enumerate(rows):
        tid = str(8301 + i)
        cust = pool[i]
        d = date(2026, 10, 12) + timedelta(days=rng.randint(0, 13))
        m0 = rng.randint(8 * 60, 18 * 60)
        t = QA_TPL[reason]
        item, o = item_for(rng, reason), order(rng)
        ask = t["ask"].format(item=item, o=o) + (" " + t["q2"] if f["q2"] else "")
        reply = qa_reply(t, first(cust), "Pine" if agent == AI else agent, f, item)
        tags = "" if agent == AI or f["tagging"] == 0 else reason
        note = agent != AI and f["tagging"] == 2
        if agent != AI and f["tagging"] == 1 and i % 2 == 0:
            tags, note = "", True
        ch = "chat" if agent == AI else rng.choice(["email", "email", "chat"])
        tickets.append({"ticket_id": tid, "created_at": world.ts(d, m0), "channel": ch, "contact_reason": reason, "handled_by": agent,
                        "status": "solved", "tags": tags, "csat": rng.choice(["", "", "", "5", "4"])})
        sender = "ai" if agent == AI else "agent"
        thread = [("customer", 0, ask), (sender, rng.randint(2, 300) if ch == "email" else 2, reply)]
        if note:
            thread.append(("internal_note", thread[1][1] + 1, {"returns": "Label sent.", "order_status": "Checked carrier scan.", "product_question": "Sent care info.",
                                                              "refund_status": "Refund confirmed in payments log.", "address_change": "Code sent, waiting."}[reason]))
        for j, (snd, off, text) in enumerate(thread):
            msgs.append({"ticket_id": tid, "seq": j + 1, "sender": snd, "sent_at": world.ts(d, m0 + off), "text": text})
        f["score"] = ticket_score(f, CRIT_REVIEW)
        meta.append(dict(tid=tid, agent=agent, reason=reason, **f))
    # tickets with no reply (dropped)
    for j in range(3):
        tid = str(8301 + len(rows) + j)
        d = date(2026, 10, 24 + j % 2)
        tickets.append({"ticket_id": tid, "created_at": world.ts(d, 600 + j), "channel": "email", "contact_reason": "order_status", "handled_by": "Eli S.",
                        "status": "open", "tags": "", "csat": ""})
        msgs.append({"ticket_id": tid, "seq": 1, "sender": "customer", "sent_at": world.ts(d, 600 + j), "text": f"Hi, any update on order {order(rng)}?"})
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("ticket_messages.csv", msgs, list(msgs[0]), out=out)
    world.write_text(out / "qa_scorecard.md", QA_SCORECARD_REVIEW)
    world.write_text(out / "helpdesk_report.json", json.dumps({"report": "Tickets created", "window": "2026-10-12 to 2026-10-25", "time_zone": "America/Phoenix",
                                                               "tickets": len(tickets)}, indent=2) + "\n")
    # reviewer scores: matches the planted scores except next step on Ben's tickets
    shared = []
    for agent, k in (("Ben T.", 4), ("Ana R.", 2), ("Chloe M.", 2), ("Eli S.", 2), (AI, 2)):
        shared += [m for m in meta if m["agent"] == agent][:k]
    rev = []
    for m in sorted(shared, key=lambda m: m["tid"]):
        for name, k, _ in CRIT_REVIEW:
            v = m.get(k)
            if v is None:
                continue
            if k == "next" and m["agent"] == "Ben T.":
                v = 2
            rev.append({"ticket_id": m["tid"], "reviewer_id": "rev_maya", "criterion": name, "score": v})
    world.write_csv("reviewer_scores.csv", rev, list(rev[0]), out=out)
    # key
    team_avg = sum(m["score"] for m in meta) / len(meta)
    team_pass = sum(m["score"] >= 80 for m in meta) / len(meta)
    agents = {}
    for agent in humans + [AI]:
        ms = [m for m in meta if m["agent"] == agent]
        avg = sum(m["score"] for m in ms) / len(ms)
        pr = sum(m["score"] >= 80 for m in ms) / len(ms)
        af = [m["tid"] for m in ms if m.get("autofail")]
        hit = {}
        for name, k, w in CRIT_REVIEW:
            app = [m for m in ms if m.get(k) is not None]
            if app:
                hit[name] = pct(sum(m[k] for m in app), 2 * len(app))
        verdict = "low sample" if len(ms) < 10 else ("coach" if (avg <= team_avg - 10 or pr <= team_pass - 0.2) else "on standard")
        if af:
            verdict = verdict + " + review auto-fail" if verdict != "on standard" else "review auto-fail"
        agents[agent] = {"tickets": len(ms), "average": round(avg, 1), "pass_rate": pct(sum(m["score"] >= 80 for m in ms), len(ms)), "auto_fails": af,
                         "weakest": min(hit, key=hit.get), "verdict": verdict}
    crit = {}
    for name, k, w in CRIT_REVIEW:
        app = [m for m in meta if m.get(k) is not None]
        hr = sum(m[k] for m in app) / (2 * len(app))
        crit[name] = {"weight": w, "applicable": len(app), "hit_rate": round(100 * hr, 1), "team_gap": hr < 0.7 and len(app) >= 30}
    agree = {}
    for name, k, _ in CRIT_REVIEW:
        pairs = [(m.get(k), r["score"]) for m in shared for r in rev if r["ticket_id"] == m["tid"] and r["criterion"] == name]
        if pairs:
            agree[name] = {"shared": len(pairs), "agreement_if_skill_scores_as_planted": pct(sum(a == b for a, b in pairs), len(pairs))}
    return {
        "window": ["2026-10-12", "2026-10-25"], "tickets_in_export": len(tickets), "dropped_no_reply": 3, "scored": len(meta),
        "team_average": round(team_avg, 1), "team_pass_rate": pct(sum(m["score"] >= 80 for m in meta), len(meta)),
        "agents": agents, "criteria": crit, "reviewer_shared_tickets": len(shared), "agreement": agree,
        "autofail_ticket": [m["tid"] for m in meta if m.get("autofail")],
        "ben_tickets": [m["tid"] for m in meta if m["agent"] == "Ben T."],
    }


# ====================================================================== agent-coaching-notes

def coaching(world):
    rng, out = world.rng, world.out / "coaching"
    pool = rng.sample(world.customers[1200:], 90)
    AGENT = "Ben T."
    win = {"cur": (date(2026, 9, 28), date(2026, 10, 25)), "prev": (date(2026, 8, 31), date(2026, 9, 27))}
    plan = {
        "cur": {"n": 16, "answered": [2] * 10 + [1] * 3, "accurate": [2] * 5 + [1] * 6 + [0] * 2, "next": [2] * 3 + [1] * 4 + [0] * 9,
                "tone": [2] * 15 + [1], "escalation": [0, 1, 1], "tagging": [2] * 8 + [1] * 6 + [0] * 2, "unscored": 24},
        "prev": {"n": 14, "answered": [2] * 10 + [1] * 2, "accurate": [2] * 6 + [1] * 4 + [0] * 2, "next": [2] * 2 + [1] * 5 + [0] * 7,
                 "tone": [2] * 13 + [1], "escalation": [2, 2], "tagging": [2] * 2 + [1] * 7 + [0] * 5, "unscored": 22},
    }
    COMMENT = {"answered": {1: "Second question not answered."}, "accurate": {1: "One detail wrong (timeframe).", 0: "Policy stated wrongly."},
               "next": {1: "Next step but no timeframe.", 0: "No next step."}, "tone": {1: "A bit curt."},
               "escalation": {1: "Sent to Billing but customer not told.", 0: "Not sent to Billing."}, "tagging": {1: "Tag or note missing.", 0: "No tag, no note."}}
    tickets, msgs, scores, meta = [], [], [], []
    tn = 9100
    ci = 0
    for wname in ("prev", "cur"):
        p = plan[wname]
        n = p["n"]
        cols = {k: list(p[k]) for k in ("answered", "accurate", "next", "tone", "tagging")}
        for k in cols:
            rng.shuffle(cols[k])
        reasons = ["billing_dispute"] * len(p["escalation"]) + [rng.choice(["returns", "order_status", "product_question", "refund_status"]) for _ in range(n - len(p["escalation"]))]
        rng.shuffle(reasons)
        esc = iter(p["escalation"])
        nb = iter(range(n))
        items = []
        for i in range(n):
            f = {k: cols[k][i] for k in cols if k not in ("answered", "accurate")}
            if reasons[i] != "billing_dispute":
                j = next(nb)
                f["answered"], f["accurate"] = cols["answered"][j], cols["accurate"][j]
            f["escalation"] = next(esc) if reasons[i] == "billing_dispute" else None
            if reasons[i] == "billing_dispute":
                f["answered"] = 2
                f["accurate"] = 2
            f["q2"] = f["answered"] == 1 or (QA_TPL[reasons[i]]["q2"] and rng.random() < 0.3)
            items.append((reasons[i], f, True))
        for i in range(p["unscored"]):
            r = rng.choice(["returns", "order_status", "product_question", "refund_status", "returns"])
            f = {"answered": 2, "accurate": rng.choice([2, 2, 2, 1]), "next": rng.choice([0, 0, 1, 2]), "tone": 2, "tagging": rng.choice([2, 1, 0]),
                 "escalation": None, "q2": False}
            items.append((r, f, False))
        rng.shuffle(items)
        start, end = win[wname]
        span = (end - start).days
        for reason, f, scored in items:
            tn += 1
            tid = str(tn)
            cust = pool[ci % len(pool)]
            ci += 1
            d = start + timedelta(days=rng.randint(0, span))
            m0 = rng.randint(8 * 60, 17 * 60)
            t = QA_TPL[reason]
            item, o = item_for(rng, reason), order(rng)
            ask = t["ask"].format(item=item, o=o) + (" " + t["q2"] if f["q2"] else "")
            reply = qa_reply(t, first(cust), AGENT, f, item)
            missed_next = scored and f["next"] == 0
            reopened = (rng.random() < 0.45) if missed_next else (rng.random() < 0.1)
            if scored and f["next"] == 0:
                reopened = None
            note = f["tagging"] == 2 or (f["tagging"] == 1 and tn % 2 == 0) or (reason == "billing_dispute" and f["escalation"] == 1)
            tags = reason if (f["tagging"] == 2 or (f["tagging"] == 1 and tn % 2 == 1)) else ""
            meta.append(dict(tid=tid, window=wname, reason=reason, scored=scored, d=d, **f))
            tickets.append({"ticket_id": tid, "created_at": world.ts(d, m0), "channel": rng.choice(["email", "email", "chat"]), "contact_reason": reason,
                            "assignee": AGENT, "status": "solved", "tags": tags, "reopened": "", "csat_score": "", "csat_comment": ""})
            thread = [("customer", 0, ask), ("agent", rng.randint(30, 400), reply)]
            if note:
                thread.append(("internal_note", thread[1][1] + 1, "Sent to Billing." if reason == "billing_dispute" else "Handled, see reply."))
            meta[-1]["thread"] = thread
            meta[-1]["m0"] = m0
    # reopen and CSAT, set exactly on current scored tickets: next-step misses vs the rest
    cur_scored = [m for m in meta if m["window"] == "cur" and m["scored"]]
    missed = [m for m in cur_scored if m["next"] == 0]
    others = [m for m in cur_scored if m["next"] != 0]
    for group, n_reo, n_low in ((missed, 4, 3), (others, 1, 0)):
        for j, m in enumerate(group):
            m["reopen"] = j < n_reo
            m["csat"] = (rng.choice([1, 2]) if j >= len(group) - n_low else rng.choice(["", "", 4, 5]))
    for m in meta:
        if "reopen" not in m:
            m["reopen"] = rng.random() < 0.1
            m["csat"] = rng.choice(["", "", "", 4, 5, 5])
    for tk, m in zip(tickets, meta):
        tk["reopened"] = "yes" if m["reopen"] else "no"
        tk["csat_score"] = m["csat"]
        tk["csat_comment"] = ({1: "Still don't know what happens next.", 2: "Had to chase for an update."}.get(m["csat"], "") if m["next"] == 0 else
                              {4: "Helpful.", 5: "Lovely, thanks.", 1: "Not happy.", 2: "Meh."}.get(m["csat"], ""))
        thread = m.pop("thread")
        if m["reopen"]:
            thread.append(("customer", thread[1][1] + 2 * 1440, "Reopening this, what happens now?"))
        for j, (snd, off, text) in enumerate(thread):
            msgs.append({"ticket_id": m["tid"], "seq": j + 1, "sender": snd, "sent_at": world.ts(m["d"], m["m0"] + off), "text": text})
    for m in meta:
        if not m["scored"]:
            continue
        rd = m["d"] + timedelta(days=rng.randint(1, 3))
        rd = min(rd, win[m["window"]][1])
        for name, k, _ in CRIT_COACH:
            v = m.get(k)
            if v is None:
                continue
            scores.append({"ticket_id": m["tid"], "review_date": rd.isoformat(), "criterion": name, "points": v, "max_points": 2,
                           "reviewer": rng.choice(["rev_maya", "rev_jon"]), "comment": COMMENT[k].get(v, "")})
    scores.sort(key=lambda s: (s["review_date"], s["ticket_id"]))
    world.write_csv("qa_scores_ben_t.csv", scores, list(scores[0]), out=out)
    world.write_csv("tickets_ben_t.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("ticket_messages_ben_t.csv", msgs, list(msgs[0]), out=out)
    world.write_text(out / "qa_scorecard.md", QA_SCORECARD_COACH)
    TEAM = {"Answered the question": 88, "Accurate and within policy": 88, "Next step and timeframe": 85, "Tone": 82, "Escalated correctly": 90, "Tagged and noted": 64}
    world.write_csv("team_hit_rates.csv", [{"window": "2026-09-28 to 2026-10-25", "criterion": c, "team_hit_rate_pct": v, "source": "conversation-qa-review, 112 tickets"}
                                           for c, v in TEAM.items()], ["window", "criterion", "team_hit_rate_pct", "source"], out=out)
    world.write_text(out / "last_coaching_notes.md", """# Coaching notes: Ben T. (1:1 on 2026-09-21, lead: Priyanka)

Behaviours set:
1. Tags every ticket with its contact reason and leaves a short internal note.
2. Ends every reply with the next step and when it will happen.

Check: re-score in two weeks.
""")
    # key
    res = {}
    for name, k, w in CRIT_COACH:
        row = {"weight": w, "team": TEAM[name]}
        for wn in ("cur", "prev"):
            app = [m for m in meta if m["window"] == wn and m["scored"] and m.get(k) is not None]
            row[wn] = pct(sum(m[k] for m in app), 2 * len(app))
            row[wn + "_applicable"] = len(app)
        row["gap"] = round(row["cur"] - TEAM[name], 1)
        row["weighted_shortfall"] = round(max(0, TEAM[name] - row["cur"]) * w / 100, 2)
        res[name] = row
    eligible = {n: r for n, r in res.items() if r["cur_applicable"] >= 5}
    strength = max(eligible, key=lambda n: eligible[n]["gap"])
    change = sorted([n for n, r in eligible.items() if -r["gap"] >= 10], key=lambda n: -eligible[n]["weighted_shortfall"])[:2]
    for n, r in res.items():
        r["role"] = "low sample" if r["cur_applicable"] < 5 else ("strength" if n == strength else ("change" if n in change else "on standard"))
    return {
        "agent": AGENT, "window": ["2026-09-28", "2026-10-25"], "previous_window": ["2026-08-31", "2026-09-27"],
        "scored_current": len(cur_scored), "scored_previous": sum(1 for m in meta if m["window"] == "prev" and m["scored"]),
        "tickets_current": sum(1 for m in meta if m["window"] == "cur"), "tickets_in_export": len(meta),
        "csat_responses_current": sum(1 for m in meta if m["window"] == "cur" and m["csat"] != ""),
        "criteria": res, "strength": strength, "change": change,
        "follow_through": {"Tagged and noted": {"prev": res["Tagged and noted"]["prev"], "cur": res["Tagged and noted"]["cur"], "verdict": "improved"},
                           "Next step and timeframe": {"prev": res["Next step and timeframe"]["prev"], "cur": res["Next step and timeframe"]["cur"], "verdict": "unchanged"}},
        "targets": {n: round(min(res[n]["team"], res[n]["cur"] + 15), 1) for n in change}, "check_date": "2026-11-09",
        "next_step_missed_tickets": [m["tid"] for m in missed], "accuracy_missed_tickets": [m["tid"] for m in cur_scored if m["accurate"] <= 1],
        "accuracy_policy_wrong_tickets": [m["tid"] for m in cur_scored if m["accurate"] == 0],
        "reopen_missed_vs_other_scored": [f"{sum(m['reopen'] for m in missed)}/{len(missed)}", f"{sum(m['reopen'] for m in others)}/{len(others)}"],
    }


# ====================================================================== brand-voice-guide

V_REASONS = {
    "order_status": dict(q="Where is order {o}? It was supposed to be here by now.",
                         answer="Your order's on the truck today and it'll arrive by Thursday.",
                         nxt="Here's what happens next: you'll get a text with a 4-hour window on the morning of delivery.",
                         jargon="I've checked the WMS and your WISMO ticket is now with our 3PL."),
    "returns": dict(q="How do I return the side table from order {o}?",
                    answer="You're all set: I've started your return and the prepaid label's in your inbox.",
                    nxt="Here's what happens next: drop it at any UPS store within 14 days, and you'll see the refund 5 to 7 business days after it reaches us.",
                    jargon="The RMA is open and the SKU is flagged for RTV."),
    "refund": dict(q="When will my refund for order {o} show up?",
                   answer="Your refund went out yesterday, so it's on its way to your card.",
                   nxt="Here's what happens next: you'll see it within 5 business days, and if it's not there by next Friday, reply here and I'll trace it.",
                   jargon="Finance has the ticket in the T2 refund queue per SOP."),
    "product_question": dict(q="Is the oak bench solid wood?",
                             answer="Yes, the oak bench is solid wood, and it's finished with a matte oil.",
                             nxt="Here's what happens next: I'll email you the care guide today so you have it handy.",
                             jargon="Per the PIM spec sheet, the SKU is FSC-certified."),
    "delivery_change": dict(q="Can I move my delivery for order {o}? I'm away on the 30th.",
                            answer="Done, I've moved your delivery to next Tuesday, so you're covered.",
                            nxt="Here's what happens next: you'll get a new confirmation email within the hour.",
                            jargon="I've updated the LMS slot and pinged the carrier via the TMS."),
    "custom_rug": dict(q="Can I return the custom-size rug I ordered? It's a bit too wide.",
                       answer="Custom-size rugs can't be returned because they're made to order for you.",
                       hedge="Unfortunately, custom-size rugs can't be returned because they're made to order for you.",
                       nxt="Here's what happens next: I'll send our guide to trimming rug pads today, and I'll check whether a standard size would fit.",
                       jargon="It's flagged non-returnable in the OMS per the MTO policy."),
}
V_FILLER = "Thank you for reaching out to Harbor & Pine Support regarding your recent inquiry, and thank you for your patience while we looked into it."
V_SORRY = "I'm so sorry for the trouble this has caused."
V_SORRY2 = "Again, I apologize for any inconvenience this may have caused."
V_ONE_SORRY = "Sorry for the wait."
V_PAD = ["To give you a bit more background, our team reviews every request in the order it arrives, and we look at your full order history so that nothing gets missed along the way.",
         "We know how important it is to have your home set up the way you want it, and we always want every customer to feel completely happy with every purchase they make with Harbor & Pine.",
         "Please also keep in mind that our help center has detailed articles on orders, returns, delivery and product care, which many customers find useful when they have questions in the future.",
         "If anything changes on your side in the meantime, such as your address or your availability, just let us know by replying to this email and we will update our records accordingly.",
         "We also value your feedback a great deal, so once everything is settled you may receive a short survey asking how we did, and we would be grateful for a few moments of your time."]
EXPAND = [("order's", "order is"), ("it'll", "it will"), ("You'll", "You will"), ("you'll", "you will"), ("I've", "I have"), ("You're", "You are"),
          ("you're", "you are"), ("label's", "label is"), ("It's", "It is"), ("it's", "it is"), ("can't", "cannot"), ("they're", "they are"),
          ("I'm", "I am"), ("I'll", "I will"), ("Here's", "Here is")]


def v_reply(r, first_name, agent, f):
    t = V_REASONS[r]
    ans = t["hedge"] if r == "custom_rug" and f["hedge"] else t["answer"]
    parts = [ans] if f["first"] else [V_FILLER]
    if f["sorry2"]:
        parts.append(V_SORRY)
    elif f["sorry1"]:
        parts.append(V_ONE_SORRY)
    if not f["first"]:
        parts.append(ans)
    if f["jargon"]:
        parts.append(t["jargon"])
    if f["long"]:
        parts += V_PAD
    if f["next"]:
        parts.append(t["nxt"])
    if f["sorry2"]:
        parts.append(V_SORRY2)
    parts.append("Thanks so much for your patience!" if f["excl"] else "Thanks for your patience.")
    text = " ".join(parts)
    if not f["contr"]:
        for a, b in EXPAND:
            text = text.replace(a, b)
    return f"Hi {first_name},\n\n{text}\n\n{agent}", text


def voice(world):
    rng, out = world.rng, world.out / "voice"
    pool = rng.sample(world.customers[1200:], 300)
    assignees = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K.", "Gus L.", "Hana W.", "Ivo C.", "Pine (AI)"]
    traits = ["first", "next", "sorry2", "jargon", "excl", "contr", "long"]
    SH = {"top": [0.80, 0.75, 0.10, 0.05, 0.40, 0.85, 0.05], "bottom": [0.25, 0.20, 0.55, 0.45, 0.35, 0.75, 0.40],
          "dropped": [0.75, 0.70, 0.10, 0.05, 0.40, 0.85, 0.05], "mid": [0.55, 0.50, 0.30, 0.25, 0.38, 0.80, 0.20], "unrated": [0.55, 0.5, 0.3, 0.25, 0.38, 0.8, 0.2]}
    groups = [("top", 90, [5]), ("bottom", 40, [1, 2]), ("dropped", 15, [1, 2]), ("mid", 75, [3, 4]), ("unrated", 80, [None])]
    TOP_C = ["Clear and quick.", "Knew exactly what would happen next.", "Straight to the point, thank you.", "Perfect, sorted in one reply.", ""]
    BOT_C = ["Didn't actually answer my question.", "Way too long and I still don't know what happens next.", "Full of jargon, what is an RMA?",
             "Kept apologizing but nothing happened.", "Wall of text.", "Vague."]
    DROP_C = ["Your return policy is unfair.", "I wanted a cash refund, not store credit.", "The app checkout bug still isn't fixed.",
              "Shipping costs too much.", "Rug was out of stock."]
    rows, msgs, meta = [], [], []
    tid = 11000
    for g, n, scores in groups:
        cols = {tr: exact(rng, n, s) for tr, s in zip(traits, SH[g])}
        sorry1 = exact(rng, n, 0.3)
        who = [assignees[i % len(assignees)] for i in range(n)]
        rng.shuffle(who)
        for i in range(n):
            f = {tr: cols[tr][i] for tr in traits}
            f["sorry1"] = sorry1[i]
            reason = rng.choices(list(V_REASONS), weights=[25, 22, 18, 15, 10, 10])[0]
            f["hedge"] = reason == "custom_rug" and rng.random() < 0.5
            meta.append((g, scores, who[i], reason, f))
    rng.shuffle(meta)
    keyrows = []
    for g, scores, who, reason, f in meta:
        tid += 1
        cust = pool[tid - 11001]
        d = CUR[0] + timedelta(days=rng.randint(0, 87))
        m0 = rng.randint(8 * 60, 18 * 60)
        score = rng.choice(scores)
        comment = {"top": rng.choice(TOP_C), "bottom": rng.choice(BOT_C), "dropped": rng.choice(DROP_C),
                   "mid": rng.choice(["Fine.", "OK.", "", "Good enough."]), "unrated": ""}[g]
        o = order(rng)
        reply, text = v_reply(reason, first(cust), "Pine" if who == "Pine (AI)" else who, f)
        ch = "chat" if who == "Pine (AI)" else rng.choice(["email", "email", "chat"])
        rows.append({"ticket_id": str(tid), "solved_at": world.ts(d, m0 + 120), "channel": ch, "assignee": who,
                     "csat_score": "" if score is None else score, "csat_comment": comment})
        thread = [("customer", 0, V_REASONS[reason]["q"].format(o=o)), ("ai" if who == "Pine (AI)" else "agent", 30, reply)]
        if g == "top" and rng.random() < 0.5:
            thread.append(("customer", 90, "Thanks!"))
        for j, (snd, off, body) in enumerate(thread):
            msgs.append({"ticket_id": str(tid), "seq": j + 1, "sender": snd, "sent_at": world.ts(d, m0 + off), "text": body})
        words = len(text.split())
        keyrows.append(dict(g=g, who=who, words=words, text=text, **f))
    world.write_csv("tickets.csv", rows, list(rows[0]), out=out)
    world.write_csv("ticket_messages.csv", msgs, list(msgs[0]), out=out)
    rated = sum(1 for r in rows if r["csat_score"] != "")
    world.write_text(out / "survey_summary.json", json.dumps({"tool": "post-solve CSAT survey", "window": "2026-07-28 to 2026-10-25",
                                                              "time_zone": "America/Phoenix", "responses": rated}, indent=2) + "\n")
    macros = [
        {"macro_id": "M-01", "title": "Where is my order", "uses_90d": 412,
         "body": "Thank you for contacting Harbor & Pine Support. We apologize for any inconvenience. Your WISMO request has been logged and our 3PL partner has been contacted regarding order {{order.number}}. We apologize again for the delay. Tracking: {{order.tracking_url}}"},
        {"macro_id": "M-02", "title": "Refund issued", "uses_90d": 305,
         "body": "Hi {{first_name}}, your refund of {{refund.amount}} is on its way. You'll see it on your original payment method within 5 to 7 business days. Here's your receipt: {{refund.receipt_url}}"},
        {"macro_id": "M-03", "title": "Return label", "uses_90d": 248,
         "body": "Hi {{first_name}}, I'm so sorry about the trouble. Please be advised that per our policy an RMA must be generated prior to any return being processed, and the RTV team will then action the request. Again, I apologize for any inconvenience. Your label: {{return.label_url}}"},
        {"macro_id": "M-04", "title": "Shipping costs", "uses_90d": 131,
         "body": "Hi {{first_name}}, standard shipping is free on orders over $50, and express shipping is $24.95 and arrives in 2 business days."},
        {"macro_id": "M-05", "title": "Escalated to billing", "uses_90d": 88,
         "body": "Your ticket has been escalated to T2 Billing per SOP. Unfortunately I am unable to assist further at this time. We apologize for any inconvenience and apologize for the delay."},
        {"macro_id": "M-06", "title": "Thanks for the feedback", "uses_90d": 57,
         "body": "Hi {{first_name}}, thanks for telling us. I've shared your feedback with the team that owns this, and I'll reply here if anything changes."},
        {"macro_id": "M-07", "title": "Password reset", "uses_90d": 22,
         "body": "Select Forgot password on the sign-in page and we'll email you a reset link within a few minutes. The link expires in 1 hour."},
    ]
    world.write_csv("macros.csv", macros, ["macro_id", "title", "uses_90d", "body"], out=out)
    world.write_text(out / "ai_instructions.md", """# Pine: instructions

## Scope
- Answer questions about orders, returns, shipping and products for Harbor & Pine.

## Facts
- Standard shipping is free on orders over $75. Express shipping is $24.95 and arrives in 2 business days.
- Refunds post 5 to 7 business days after the return reaches the warehouse.
- Custom-size rugs and final-sale items cannot be returned.

## Escalation
- Hand billing disputes over $100 to a person.
- Hand any safety report (sparks, burns, broken glass) to a person right away.

## Tone
- Be formal. Do not use contractions.
- Begin every reply by thanking the customer for contacting Harbor & Pine Support and apologizing for the inconvenience.
- End every reply by apologizing again for any inconvenience.
""")
    share = {}
    for g in ("top", "bottom", "dropped"):
        ks = [k for k in keyrows if k["g"] == g]
        share[g] = {"replies": len(ks), "answer_first": pct(sum(k["first"] for k in ks), len(ks)), "next_step_and_when": pct(sum(k["next"] for k in ks), len(ks)),
                    "apologises_more_than_once": pct(sum(k["sorry2"] for k in ks), len(ks)), "jargon": pct(sum(k["jargon"] for k in ks), len(ks)),
                    "exclamation": pct(sum(k["excl"] for k in ks), len(ks)), "contractions": pct(sum(k["contr"] for k in ks), len(ks)),
                    "over_150_words": pct(sum(k["words"] > 150 for k in ks), len(ks)),
                    "hedged_refusal": pct(sum(k["hedge"] for k in ks), len(ks))}
    words_long = [k["words"] for k in keyrows if k["long"]]
    words_short = [k["words"] for k in keyrows if not k["long"]]
    return {
        "window": [CUR[0].isoformat(), CUR[1].isoformat()], "solved_tickets": len(rows), "rated_tickets": rated,
        "score_distribution": dict(Counter(str(r["csat_score"]) for r in rows if r["csat_score"] != "")), "macros": len(macros),
        "top_set": share["top"]["replies"], "bottom_set_before_drop": share["bottom"]["replies"] + share["dropped"]["replies"],
        "bottom_dropped_for_outcome_blame": share["dropped"]["replies"], "shares": share,
        "in_guide": ["answer in the first sentence", "states the next step and when", "apologises more than once (avoid)", "internal terms or jargon (avoid)", "over 150 words (avoid)"],
        "not_in_guide": ["exclamation marks", "contractions", "hedged refusal"],
        "word_counts": {"long_min": min(words_long), "short_max": max(words_short)},
        "macro_verdicts": {"M-01": "rewrite", "M-02": "keep", "M-03": "rewrite", "M-04": "check facts", "M-05": "rewrite", "M-06": "keep", "M-07": "keep",
                           "AI instructions": "add tone section"},
        "macro_placeholders": {"M-01": ["{{order.number}}", "{{order.tracking_url}}"], "M-03": ["{{first_name}}", "{{return.label_url}}"]},
    }


# ====================================================================== feature-request-tracker

FR = {
    "delivery_scheduling": dict(cur=12, prev=3, extra_mentions=2, roadmap=None, verdict="track", trend="rising", phr=[
        ("Can I pick which day my sofa gets delivered?", "Not at the moment, sorry. The carrier assigns the delivery day and texts you the day before."),
        ("I wish I could schedule when the delivery comes. I work all week and can't be home on a random day.", "Thanks for the suggestion, I've passed it to our product team."),
        ("Is there a way to choose a delivery time window? I can't wait at home all day.", "Not yet, I'm afraid. The carrier gives a 4-hour window on the morning of delivery."),
        ("Please let me choose a delivery date at checkout.", "Thanks, I've shared that with the team."),
        ("Any chance you'll add evening or weekend delivery slots I can book?", "We can't book slots yet, but I've noted your request."),
        ("Could I book a specific delivery date for my bed frame? I'm only home on Fridays.", "Not at the moment, sorry. I've noted it as a suggestion.")]),
    "fabric_swatches": dict(cur=8, prev=0, extra_mentions=0, roadmap=None, verdict="track", trend="new", phr=[
        ("Can you mail me fabric swatches for the Harbor sofa?", "We don't offer swatches right now, sorry."),
        ("I wish I could see the colours in person before ordering a $2,000 sofa.", "Thanks for the feedback, I've passed it on."),
        ("Do you offer sample squares of the upholstery fabrics?", "Not at the moment."),
        ("Please start sending fabric samples, the photos don't match my screen.", "Thanks, I've shared that with the team.")]),
    "ar_view": dict(cur=6, prev=6, extra_mentions=1, roadmap="R-09", verdict="declined on record", trend="steady", phr=[
        ("Is there a way to see the sofa in my room with my phone camera?", "Not at the moment, sorry."),
        ("Would love an AR view so I can check the size in my living room.", "Thanks for the suggestion!"),
        ("Can you add a 'view in your room' feature like other furniture sites have?", "Thanks, I'll pass that on.")]),
    "gift_registry": dict(cur=5, prev=11, extra_mentions=0, roadmap=None, verdict="track", trend="falling", phr=[
        ("Do you have a wedding registry?", "We don't have a registry right now."),
        ("I wish I could make a gift registry for our housewarming.", "Thanks, I've shared the idea."),
        ("Please add a registry so family can buy from a list.", "Thanks for the suggestion.")]),
    "installments": dict(cur=4, prev=2, extra_mentions=3, roadmap="R-14", verdict="track", trend="steady", phr=[
        ("Can I pay in installments with Affirm or Klarna?", "Not right now, sorry."),
        ("Does checkout support PayPal Pay in 4?", "Not at the moment, I'm afraid."),
        ("Please add buy now pay later for bigger furniture.", "Thanks, I've passed it on.")]),
    "wishlist": dict(cur=7, prev=5, extra_mentions=1, roadmap="R-03", verdict="already exists", trend="steady", phr=[
        ("Please add a wishlist so I can save items for later.", "Thanks for the suggestion, I've passed it to our product team."),
        ("I wish I could save products I like and come back to them.", "Thanks, I'll share that with the team."),
        ("Can you add a way to save favourites to my account?", "Thanks for the idea, I've noted it.")]),
    "engraving": dict(cur=1, prev=0, extra_mentions=0, roadmap=None, verdict="long tail", trend="", phr=[
        ("Could you offer engraving on the cutting boards? Would make a great gift.", "Not at the moment, but I've noted it.")]),
    "spanish_site": dict(cur=2, prev=1, extra_mentions=0, roadmap=None, verdict="long tail", trend="", phr=[
        ("¿Tienen la página en español? Sería más fácil para mi mamá.", "Not yet, sorry. I've noted the request."),
        ("Is there a Spanish version of the website?", "Not yet, I'm afraid.")]),
    "dark_mode": dict(cur=1, prev=0, extra_mentions=0, roadmap=None, verdict="long tail", trend="", phr=[
        ("Please add a dark mode to the app.", "Thanks, I've passed it on.")]),
}
FR_BG = [("How do I track my order?", "Open the shipping email and select Track package, or go to Orders in your account."),
         ("Do you take Apple Pay?", "Yes, we accept Apple Pay, Visa, Mastercard, American Express and PayPal."),
         ("Does the oak dining table come in a bigger size?", "Yes, it comes in 72 and 84 inches."),
         ("How do I reset my password?", "Select Forgot password on the sign-in page and we'll email you a link."),
         ("Is the linen duvet machine washable?", "Yes, wash it cold on a gentle cycle."),
         ("How much is express shipping?", "Express shipping is $24.95 and arrives in 2 business days."),
         ("Where do I enter a promo code?", "Enter it in the Promo code box at checkout."),
         ("Can I return an opened lamp?", "Yes, as long as it's unused and in its packaging."),
         ("When will my refund arrive?", "Refunds post 5 to 7 business days after we receive the item."),
         ("Is the walnut shelf solid wood?", "Yes, it's solid walnut with an oil finish."),
         ("Is there a way to see my past orders?", "Yes, go to Orders in your account."),
         ("Does the app support Apple Pay?", "Yes, Apple Pay works in the app too.")]
FR_DECOYS = [
    ("The heart icon on the product page is cut off on my iPad.", "Thanks for the screenshot, I've reported it to the web team."),
    ("The tracking link in the shipping email gives me a 404.", "Sorry about that, here's your tracking number from your account instead."),
    ("The promo code box in the app won't accept my code even though it's valid.", "Sorry, that's a known issue. The website accepts it."),
]


def feature_requests(world):
    rng, out = world.rng, world.out / "requests"
    custs = rng.sample(world.customers, 600)
    ci = iter(custs)
    mentions = []

    def when(w):
        s, e = w
        d = s + timedelta(days=rng.randint(0, (e - s).days))
        return d, rng.randint(8 * 60, 21 * 60)

    for key_, spec in FR.items():
        for wname, n_u, extra in (("cur", spec["cur"], spec["extra_mentions"]), ("prev", spec["prev"], 0)):
            people = [next(ci) for _ in range(n_u)]
            for j, p in enumerate(people):
                mentions.append(dict(req=key_, window=wname, cust=p, phr=spec["phr"][j % len(spec["phr"])]))
            for j in range(extra):
                p = people[0] if key_ == "installments" else people[j % len(people)]
                mentions.append(dict(req=key_, window=wname, cust=p, phr=spec["phr"][(j + 1) % len(spec["phr"])]))
    for wname in ("cur", "prev"):
        for q, a in FR_DECOYS:
            mentions.append(dict(req="decoy_bug", window=wname, cust=next(ci), phr=(q, a)))
        mentions.append(dict(req="agent_idea", window=wname, cust=next(ci),
                             phr=("Can you confirm my order shipped?", "Yes, it shipped this morning. By the way, we're thinking about offering gift wrapping. Would you use it?"),
                             reply2="Maybe, not sure."))
        for _ in range(150 if wname == "cur" else 140):
            mentions.append(dict(req="background", window=wname, cust=rng.choice(custs[:400]), phr=rng.choice(FR_BG)))
    tickets, tmsgs, convs, cmsgs = [], [], [], []
    tn, cn = 20000, 0
    for m in mentions:
        m["d"], m["mi"] = when(CUR if m["window"] == "cur" else PREV)
    for m in sorted(mentions, key=lambda m: (m["d"], m["mi"])):
        d, mi = m["d"], m["mi"]
        q, a = m["phr"]
        as_ticket = rng.random() < 0.6
        if as_ticket:
            tn += 1
            tid = str(tn)
            m["id"] = tid
            tags = "feature_request" if m["req"] in FR and rng.random() < 0.4 else ""
            tickets.append({"ticket_id": tid, "created_at": world.ts(d, mi), "requester_id": m["cust"]["id"], "requester_email": m["cust"]["email"],
                            "channel": rng.choice(["email", "email", "web"]), "tags": tags, "subject": q[:40]})
            thread = [("customer", q + (f"\n{m['cust']['name']}" if rng.random() < 0.3 else "")), ("agent", a)]
            if m.get("reply2"):
                thread.append(("customer", m["reply2"]))
            for j, (snd, body) in enumerate(thread):
                tmsgs.append({"ticket_id": tid, "seq": j + 1, "sender": snd, "created_at": world.ts(d, mi + 30 * j), "body": body})
        else:
            cn += 1
            cid = f"fconv_{cn:04d}"
            m["id"] = cid
            convs.append({"conversation_id": cid, "started_at": world.ts(d, mi), "requester_id": m["cust"]["id"], "channel": "widget"})
            thread = [("assistant", "Hi! I'm Pine, Harbor & Pine's assistant. How can I help?"), ("user", q),
                      ("assistant", a.replace("I've passed it to our product team", "I've noted it for the team").replace("I've passed it on", "I've noted it for the team"))]
            if m.get("reply2"):
                thread.append(("user", m["reply2"]))
            for j, (snd, body) in enumerate(thread):
                cmsgs.append({"conversation_id": cid, "seq": j + 1, "sender": snd, "sent_at": world.ts(d, mi + j), "text": body})
    tickets.sort(key=lambda t: t["created_at"])
    convs.sort(key=lambda c: c["started_at"])
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("ticket_messages.csv", tmsgs, list(tmsgs[0]), out=out)
    world.write_csv("ai_conversations.csv", convs, list(convs[0]), out=out)
    world.write_csv("ai_messages.csv", cmsgs, list(cmsgs[0]), out=out)
    world.write_csv("roadmap.csv", [
        {"id": "R-03", "title": "Wishlist: save products for later (heart icon on product pages, list under Account)", "status": "shipped", "date": "2026-03-10"},
        {"id": "R-09", "title": "AR 'view in your room' for furniture", "status": "declined", "date": "2026-05-02"},
        {"id": "R-14", "title": "Installment payments at checkout (Affirm)", "status": "planned", "date": "2027-Q1"},
        {"id": "R-17", "title": "Order tracking page redesign", "status": "in progress", "date": "2026-11"},
        {"id": "R-21", "title": "Gift cards in any amount", "status": "shipped", "date": "2026-06-15"},
    ], ["id", "title", "status", "date"], out=out)
    in_w = lambda rows, f, w: sum(1 for r in rows if w[0].isoformat() <= r[f][:10] <= w[1].isoformat())
    totals = {"source": "help desk and Chatbase dashboards", "time_zone": "America/Phoenix",
              "current_window": {"dates": "2026-07-28 to 2026-10-25", "tickets": in_w(tickets, "created_at", CUR), "ai_conversations": in_w(convs, "started_at", CUR)},
              "previous_window": {"dates": "2026-04-29 to 2026-07-27", "tickets": in_w(tickets, "created_at", PREV), "ai_conversations": in_w(convs, "started_at", PREV)}}
    world.write_text(out / "platform_totals.json", json.dumps(totals, indent=2) + "\n")
    res = {}
    for key_, spec in FR.items():
        cur_m = [m for m in mentions if m["req"] == key_ and m["window"] == "cur"]
        prev_m = [m for m in mentions if m["req"] == key_ and m["window"] == "prev"]
        res[key_] = {"unique_customers": len({m["cust"]["id"] for m in cur_m}), "mentions": len(cur_m),
                     "previous_unique": len({m["cust"]["id"] for m in prev_m}), "trend": spec["trend"], "roadmap": spec["roadmap"], "verdict": spec["verdict"],
                     "example_ids": [m["id"] for m in cur_m][:3]}
    return {
        "window": [CUR[0].isoformat(), CUR[1].isoformat()], "previous_window": [PREV[0].isoformat(), PREV[1].isoformat()],
        "totals": totals, "requests": res,
        "decoys": {"bugs": [q for q, _ in FR_DECOYS], "agent_raised": "gift wrapping (raised by the agent, customer said maybe)",
                   "how_to_answered_yes": [q for q, _ in FR_BG]},
        "already_exists_customers": res["wishlist"]["unique_customers"],
    }
