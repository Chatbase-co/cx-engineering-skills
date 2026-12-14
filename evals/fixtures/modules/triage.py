"""Triage area fixtures: routing, SLA, backlog, handoff, reopen and escalation data for Harbor & Pine.

Each builder writes its own folder under data/triage/<skill>/ and returns the answer key for that
skill, computed from the written rows with the skill's own rules.
"""

import json
import statistics
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

TZ = "-07:00"
NOW = datetime(2026, 10, 26, 14, 0)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + TZ


def P(s):
    return datetime.fromisoformat(s[:19])


def bh_add(start, hours, oh=8, ch=18):
    t, rem = start, timedelta(hours=hours)
    while True:
        if t.weekday() >= 5:
            t = datetime(t.year, t.month, t.day, oh) + timedelta(days=7 - t.weekday())
            continue
        o, c = t.replace(hour=oh, minute=0, second=0), t.replace(hour=ch, minute=0, second=0)
        if t < o:
            t = o
        if t >= c:
            t = o + timedelta(days=1)
            continue
        if rem <= c - t:
            return t + rem
        rem -= c - t
        t = o + timedelta(days=1)


def bh_between(a, b, oh=8, ch=18):
    if b <= a:
        return 0.0
    total, d = 0.0, a.date()
    while d <= b.date():
        if d.weekday() < 5:
            o, c = datetime(d.year, d.month, d.day, oh), datetime(d.year, d.month, d.day, ch)
            lo, hi = max(a, o), min(b, c)
            if hi > lo:
                total += (hi - lo).total_seconds() / 3600
        d += timedelta(days=1)
    return total


def med(xs):
    return round(statistics.median(xs), 2) if xs else None


def p90(xs):
    if not xs:
        return None
    s = sorted(xs)
    return round(s[max(0, int(0.9 * len(s) + 0.999999) - 1)], 2)


ITEMS = ["oak dining table", "linen duvet", "walnut shelf", "wool rug", "ceramic lamp", "rattan chair", "glass side table", "bar stool"]


# ====================================================================== auto-triage-rules-builder

ATR_EN = {
    "order_status": (["Where is my order?", "Order hasn't arrived", "Tracking not updating", "When will my order arrive?", "Package status"],
                     ["Hi, I ordered a {item} last week and the tracking hasn't updated in 4 days. Can you tell me where my order is?",
                      "My order was supposed to arrive Friday and it still hasn't shown up. Tracking says in transit.",
                      "When will my order ship? I placed it on Monday and haven't received a shipping confirmation.",
                      "The tracking number you sent me shows no updates. Where is my package?"]),
    "returns": (["Return request", "How do I return this?", "Return label", "Send back an item"],
                ["I'd like to return the {item}, it doesn't fit our space. How do I get a return label?",
                 "Can I send back the {item}? It's unused and still in the box.",
                 "I started a return but never got the return label email.",
                 "What's the return window for the {item}? I'd like to send it back."]),
    "billing_refund": (["Charged twice", "Billing question", "Refund not received", "Unexpected charge"],
                       ["I was charged twice for the same order. Please fix the duplicate charge on my card.",
                        "My refund still hasn't shown up on my card, it's been two weeks since you received the return.",
                        "There's a charge on my statement from Harbor & Pine that I don't recognise.",
                        "Can you send me an invoice for my last purchase? I need it for my records."]),
    "damaged_item": (["Item arrived damaged", "Broken on arrival", "Damaged delivery", "Cracked {item}"],
                     ["The {item} arrived with a cracked leg. I have photos of the damage.",
                      "My {item} came broken, the box was crushed. What can you do?",
                      "The glass top was shattered when I opened the package. Photos attached.",
                      "The {item} arrived scratched and dented on one side."]),
    "account_login": (["Can't log in", "Password reset not working", "Locked out of my account", "Sign in problem"],
                      ["I can't log in to my account. The password reset link says it has expired.",
                       "I'm locked out after too many sign in attempts. Can you unlock my account?",
                       "I never receive the password reset email, I've checked spam.",
                       "Sign in keeps failing on the app even with the right password."]),
    "discount_codes": (["Promo code not working", "Discount code question", "Coupon didn't apply", "Forgot to use my code"],
                       ["My promo code FALL10 says invalid at checkout.",
                        "I forgot to apply my discount code to my order yesterday. Can you add it?",
                        "Does the coupon from your newsletter work on sale items?",
                        "The welcome discount code didn't apply to my order total."]),
    "product_question": (["Product question", "Question about the {item}", "Dimensions?", "Available in other colors?"],
                         ["Does the {item} come in white or only natural oak?",
                          "What are the dimensions of the {item}? I want to make sure it fits.",
                          "Is the {item} suitable for outdoor use?",
                          "Will the {item} be back in stock soon?"]),
    "other": (["Question", "Hello", "Feedback", "Quick question", "Help"],
              ["Hi, I have a question, can someone call me back?",
               "Just wanted to say your showroom in Scottsdale was lovely.",
               "Do you have a printed catalog you can mail out?",
               "Are you hiring for the holiday season?",
               "Can I change my email preferences?"]),
    "gift_cards": (["Gift card", "Gift card balance", "Gift card not working"],
                   ["How do I check my gift card balance?",
                    "My gift card says invalid when I try to use it.",
                    "Can I use two gift cards on one order?"]),
}
ATR_ES = {
    "order_status": ("Mi pedido", "Hola, mi pedido no ha llegado y el seguimiento no se actualiza."),
    "returns": ("Devolución", "Hola, quiero devolver el producto, ¿cómo consigo la etiqueta de devolución?"),
    "billing_refund": ("Cobro doble", "Hola, me cobraron dos veces por el mismo pedido."),
    "damaged_item": ("Producto dañado", "Hola, el producto llegó roto, tengo fotos."),
    "account_login": ("No puedo entrar", "Hola, no puedo iniciar sesión, el enlace para cambiar la contraseña no funciona."),
    "discount_codes": ("Código de descuento", "Hola, mi código de descuento no funciona en el pago."),
    "product_question": ("Pregunta", "Hola, ¿este producto viene en color blanco?"),
    "other": ("Consulta", "Hola, tengo una pregunta, ¿me pueden llamar?"),
    "gift_cards": ("Tarjeta de regalo", "Hola, ¿cómo consulto el saldo de mi tarjeta de regalo?"),
}
ATR_TEAM = {"order_status": "Shipping", "damaged_item": "Shipping", "returns": "Returns", "billing_refund": "Billing",
            "account_login": "Tier 1", "discount_codes": "Tier 1", "product_question": "Tier 1", "other": "Tier 1", "gift_cards": "Tier 1"}


def build_atr(w):
    rng, out = w.rng, w.out / "auto-triage-rules-builder"
    cats = [("order_status", .22), ("returns", .15), ("billing_refund", .12), ("damaged_item", .10), ("account_login", .08),
            ("discount_codes", .08), ("product_question", .15), ("other", .07), ("gift_cards", .03)]
    rows, n = [], 60000
    for d in w.days(date(2026, 7, 28), date(2026, 10, 25)):
        for _ in range(rng.randint(13, 17)):
            n += 1
            cat = rng.choices([c for c, _ in cats], weights=[p for _, p in cats])[0]
            spanish = rng.random() < 0.07
            channel = rng.choices(["email", "web", "chat"], weights=[50, 30, 20])[0]
            wholesale = rng.random() < 0.10
            item = rng.choice(ITEMS)
            if spanish:
                subj, msg = ATR_ES[cat]
            else:
                subj = rng.choice(ATR_EN[cat][0]).format(item=item)
                msg = rng.choice(ATR_EN[cat][1]).format(item=item)
                if cat in ("order_status", "returns", "billing_refund", "damaged_item") and rng.random() < 0.3:
                    msg += f" Order {w.order_no()}."
            label = cat
            if rng.random() < 0.02:
                label = rng.choice([c for c, _ in cats if c != cat])
            rows.append({"ticket_id": str(n), "created_at": iso(datetime(d.year, d.month, d.day) + timedelta(minutes=rng.randint(6 * 60, 22 * 60))),
                         "channel": channel, "form": "Wholesale" if wholesale else ("Contact us" if channel == "web" else ""),
                         "plan": "Design+" if rng.random() < 0.15 else "Standard",
                         "subject": subj, "first_message": msg,
                         "category": label, "team": "Wholesale" if wholesale else ATR_TEAM[label], "language": "es" if spanish else "en",
                         "category_changes": "1" if rng.random() < 0.17 else "0", "team_changes": "1" if rng.random() < 0.12 else "0",
                         "language_changes": "0"})
    rows.sort(key=lambda r: r["created_at"])
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    no_msg, unstable = set(idx[:23]), set(idx[23:64])
    for i in no_msg:
        rows[i]["first_message"] = ""
    for i in unstable:
        rows[i]["category_changes"] = str(rng.choice([2, 2, 3]))
    fields = list(rows[0])
    w.write_csv("labelled_tickets.csv", rows, fields, out=out)
    live = [
        {"name": "Wholesale form to Wholesale team", "order": 1, "conditions": "form is Wholesale", "actions": "team = Wholesale", "active": "yes"},
        {"name": "Design+ chat priority", "order": 2, "conditions": "plan is Design+ AND channel is chat", "actions": "priority = high", "active": "yes"},
        {"name": "Summer sale tag", "order": 3, "conditions": "subject contains 'summer sale'", "actions": "category = discount_codes", "active": "no"},
    ]
    w.write_csv("live_triage_rules.csv", live, list(live[0]), out=out)
    w.write_text(out / "helpdesk_report.json", json.dumps({"report": "Solved tickets created 2026-07-28 to 2026-10-25 (America/Phoenix)", "count": len(rows)}, indent=2) + "\n")

    kept = [r for r in rows if r["first_message"] and int(r["category_changes"]) < 2 and int(r["team_changes"]) < 2]
    n_train = int(round(0.7 * len(kept)))
    train, held = kept[:n_train], kept[n_train:]

    def counts(field):
        return {v: {"train": sum(r[field] == v for r in train), "held_out": sum(r[field] == v for r in held)} for v in sorted({r[field] for r in kept})}

    def metric(rule, field, value, data):
        m = [r for r in data if rule(r)]
        correct = sum(r[field] == value for r in m)
        lab = sum(r[field] == value for r in data)
        return {"matches": len(m), "precision": round(correct / len(m), 3) if m else None, "recall": round(correct / lab, 3) if lab else None}

    login = lambda r: any(k in (r["subject"] + " " + r["first_message"]).lower() for k in ["password", "log in", "sign in", "locked out"])
    es = lambda r: (r["subject"] + " " + r["first_message"]).lower().startswith("hola") or "hola" in r["first_message"].lower()
    cat_counts = counts("category")
    return {
        "window": ["2026-07-28", "2026-10-25"],
        "exported": len(rows), "dropped_no_first_message": len(no_msg),
        "dropped_unstable_label": len([i for i in unstable if rows[i]["first_message"]]),
        "dropped_unstable_label_any": len(unstable), "kept": len(kept), "train": len(train), "held_out": len(held),
        "split_date": held[0]["created_at"],
        "category_counts": cat_counts, "team_counts": counts("team"), "language_counts": counts("language"),
        "low_sample_categories": [v for v, c in cat_counts.items() if c["train"] < 50 or c["held_out"] < 20],
        "wholesale_rule_held_out": metric(lambda r: r["form"] == "Wholesale", "team", "Wholesale", held),
        "spanish_rule_held_out": metric(es, "language", "es", held),
        "login_reference_rule_held_out": metric(login, "category", "account_login", held),
        "login_reference_rule_train": metric(login, "category", "account_login", train),
        "live_rule_duplicated": "Wholesale form to Wholesale team",
    }


# ====================================================================== routing-rules-audit

RR_TEXT = {
    "order_status": [("Where is my order", "The tracking for my {item} hasn't moved in 5 days."),
                     ("Order not here yet", "My package was due Thursday and the tracking still says in transit."),
                     ("Shipping update?", "Has my {item} shipped yet? I haven't had a tracking email.")],
    "order_lost": [("Package never arrived", "Tracking says delivered but the package never arrived. I think it's lost."),
                   ("Lost package", "My {item} package is lost, the carrier has had no updates for 10 days.")],
    "returns_refund": [("Return and refund", "I'd like to return the {item} and get a refund to my card."),
                       ("Refund for a return", "How do I return the {item}? I want a refund, it's the wrong size."),
                       ("Return for refund please", "The {item} doesn't match our room. Can I return it for a refund?")],
    "returns_plain": [("Return label", "I started a return for the {item} but never got the label."),
                      ("Exchange request", "Can I exchange the {item} for the bigger size?"),
                      ("How do I return this", "What's the return window for the {item}?")],
    "billing": [("Charged twice", "I was charged twice for one order."),
                ("Refund not received", "My refund hasn't reached my card after two weeks."),
                ("Invoice request", "Can you send an invoice for my last order?"),
                ("Unexpected charge", "There's a charge I don't recognise on my statement.")],
    "damaged_item": [("Arrived damaged", "The {item} arrived with a cracked leg, photos attached."),
                     ("Broken on arrival", "The {item} came broken. What are my options?"),
                     ("Damaged box", "The box was crushed and the {item} inside is dented.")],
    "account_login": [("Can't log in", "My password reset link expired."), ("Locked out", "I'm locked out after too many sign in attempts.")],
    "product_question": [("Product question", "Does the {item} come in white?"), ("Dimensions", "How tall is the {item}?"),
                         ("Assembly", "Does the {item} come assembled?"), ("Assembly service", "Is assembly offered for the {item}?")],
    "technical": [("App keeps crashing", "The app crashes when I open my wishlist."), ("Checkout error", "I get an error 500 when I try to pay on the website."),
                  ("Site won't load", "Your website shows a blank page on my laptop.")],
}
RR_REASON = {"order_status": "order_status", "order_lost": "order_status", "returns_refund": "returns", "returns_plain": "returns",
             "billing": "billing", "damaged_item": "damaged_item", "account_login": "account_login", "product_question": "product_question",
             "technical": "technical"}
RR_CORRECT = {"order_status": "Shipping", "order_lost": "Priority Desk", "returns_refund": "Returns", "returns_plain": "Returns",
              "billing": "Billing", "damaged_item": "Tier 1", "account_login": "Tier 1", "product_question": "Tier 1", "technical": "Tier 1"}
RR_RULES = [
    ("R1 Account access", ["password", "log in", "sign in", "locked out"], "Tier 1", True),
    ("R2 Billing keywords", ["refund", "charge", "charged", "invoice"], "Billing", True),
    ("R3 Shipping keywords", ["tracking", "delivery", "shipped", "package"], "Shipping", True),
    ("R4 Returns and exchanges", ["return", "exchange"], "Returns", True),
    ("R5 Lost package to Priority Desk", ["lost", "never arrived"], "Priority Desk", False),
    ("R6 Catch-all", None, "Tier 1", True),
    ("R7 Gift wrap requests", ["gift wrap"], "Gifting", False),
]
RR_AGENTS = {"Tier 1": ["Ana R.", "Chloe M.", "Gus L.", "Jo B."], "Tier 2": ["Dev P.", "Max H."], "Billing": ["Farah K.", "Lena V."],
             "Returns": ["Ivy N.", "Omar Q."], "Shipping": ["Eli S.", "Ben T."], "Priority Desk": ["Kai O."]}


def build_rr(w):
    rng, out = w.rng, w.out / "routing-rules-audit"
    kinds = [("order_status", 19), ("order_lost", 5), ("returns_refund", 10), ("returns_plain", 10), ("billing", 15), ("damaged_item", 8),
             ("account_login", 10), ("product_question", 13), ("technical", 11)]
    tickets, hist, n = [], [], 71000
    meta = {}

    def next_open(t):
        return bh_add(t, 0)

    for d in w.days(date(2026, 9, 28), date(2026, 10, 25)):
        for _ in range(rng.randint(23, 29) if d.weekday() < 5 else rng.randint(8, 12)):
            n += 1
            tid = str(n)
            kind = rng.choices([k for k, _ in kinds], weights=[x for _, x in kinds])[0]
            subj, desc = rng.choice(RR_TEXT[kind])
            item = rng.choice(ITEMS)
            subj, desc = subj.format(item=item), desc.format(item=item)
            if kind == "product_question" and "delivery" not in desc.lower() and rng.random() < 0.0:
                pass
            created = datetime(d.year, d.month, d.day) + timedelta(minutes=rng.randint(6 * 60, 21 * 60))
            channel = rng.choices(["email", "web", "chat", "phone"], weights=[45, 30, 17, 8])[0]
            text = (subj + " " + desc).lower()
            events = []  # (time, field, old, new, who)
            team = None
            if channel == "phone":
                team = RR_CORRECT[kind] if rng.random() < 0.9 else "Tier 1"
                events.append((created, "team", "", team, rng.choice(RR_AGENTS["Tier 1"])))
            else:
                t = created + timedelta(seconds=rng.randint(5, 40))
                for name, kws, tteam, guard in RR_RULES:
                    if guard and team is not None:
                        continue
                    if kws is None or any(k in text for k in kws):
                        if team != tteam:
                            events.append((t, "team", team or "", tteam, name))
                            team = tteam
                        t += timedelta(seconds=rng.randint(10, 50))
            first_team = team
            correct = RR_CORRECT[kind]
            cur = created + timedelta(minutes=1)
            path = [team]

            def arrive(at, team_):
                nonlocal cur
                base = next_open(at)
                if team_ == "Returns":
                    wait = rng.lognormvariate(2.0, 0.6)
                    who = "Ivy N." if rng.random() < 0.5 else "Omar Q."
                    who_by = who
                else:
                    wait = rng.uniform(0.05, 0.4)
                    who = rng.choice(RR_AGENTS[team_])
                    who_by = "round robin"
                t = bh_add(base, wait) + timedelta(minutes=3)
                events.append((t, "assignee", "", who, who_by))
                cur = t
                return who

            assignee = arrive(created, team)
            if team != correct and rng.random() < 0.92:
                mt = bh_add(cur, rng.uniform(2.0, 9.0))
                events.append((mt, "team", team, correct, assignee))
                team = correct
                path.append(team)
                assignee = arrive(mt, team)
                if kind == "returns_refund" and rng.random() < 0.15:
                    mt = bh_add(cur, rng.uniform(0.5, 2.0))
                    events.append((mt, "team", team, "Billing", assignee))
                    team = "Billing"
                    path.append(team)
                    assignee = arrive(mt, team)
            if kind == "technical" and rng.random() < 0.6:
                mt = bh_add(cur, rng.uniform(0.5, 3.0))
                events.append((mt, "team", team, "Tier 2", assignee))
                team = "Tier 2"
                path.append(team)
                assignee = arrive(mt, team)
            work = rng.lognormvariate(1.8, 0.6)
            solved = cur + timedelta(hours=work)
            status = "solved"
            if solved > datetime(2026, 10, 26, 0, 0) or rng.random() < 0.04:
                status, solved = "open", None
            tickets.append({"ticket_id": tid, "created_at": iso(created), "channel": channel, "priority": rng.choice(["normal"] * 8 + ["high", "low"]),
                            "contact_reason": RR_REASON[kind], "subject": subj, "final_team": team, "final_assignee": assignee, "status": status,
                            "solved_at": iso(solved) if solved else ""})
            for t, field, old, new, who in events:
                hist.append({"ticket_id": tid, "changed_at": iso(t), "field": field, "old_value": old, "new_value": new, "changed_by": who})
            meta[tid] = {"kind": kind, "events": events, "created": created, "solved": solved, "channel": channel}
    hist.sort(key=lambda r: (r["changed_at"], r["ticket_id"]))
    w.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    w.write_csv("assignment_history.csv", hist, list(hist[0]), out=out)
    rules = [{"name": name, "order": i + 1,
              "conditions": ("team is not set AND " if guard else "") + ("subject or description contains any of: " + ", ".join(kws) if kws else "team is not set").replace("team is not set AND team is not set", "team is not set"),
              "actions": f"team = {tteam}", "active": "yes"} for i, (name, kws, tteam, guard) in enumerate(RR_RULES)]
    rules[5]["conditions"] = "team is not set"
    rules.append({"name": "R8 Spanish queue (old)", "order": 8, "conditions": "language is Spanish", "actions": "team = Spanish Desk", "active": "no"})
    w.write_csv("routing_rules.csv", rules, list(rules[0]), out=out)
    w.write_text(out / "teams_and_escalations.md",
                 "# Teams\n\nAll teams work Monday to Friday, 08:00 to 18:00 America/Phoenix. No holidays in October.\n\n"
                 "Teams: Tier 1, Tier 2, Billing, Returns, Shipping, Priority Desk, Gifting.\n\n"
                 "Round robin assignment is on for every team except Returns, whose agents pick tickets from the queue by hand.\n\n"
                 "# Planned escalation paths\n\n- Tier 1 to Tier 2 (technical issues that need a specialist)\n")

    # ---- key, by the skill's rules
    by_t = defaultdict(list)
    for r in hist:
        by_t[r["ticket_id"]].append(r)
    planned = {("Tier 1", "Tier 2")}
    rule_names = [r[0] for r in RR_RULES]
    stats = {"rule_routed": 0, "misrouted": 0, "bounces": 0, "team_hops": [], "two_plus": 0}
    per_rule = defaultdict(lambda: {"routed": 0, "misrouted": 0, "moved_to": Counter()})
    fires, overwritten = Counter(), Counter()
    arrivals = defaultdict(list)
    mis_ids, mis_by_reason, cor_by_reason = set(), defaultdict(list), defaultdict(list)
    tk = {t["ticket_id"]: t for t in tickets}
    for tid, rows_ in by_t.items():
        rows_.sort(key=lambda r: r["changed_at"])
        team_rows = [r for r in rows_ if r["field"] == "team"]
        for i, r in enumerate(team_rows):
            if r["changed_by"] in rule_names:
                fires[r["changed_by"]] += 1
                if i + 1 < len(team_rows) and (P(team_rows[i + 1]["changed_at"]) - P(r["changed_at"])) <= timedelta(minutes=2):
                    overwritten[r["changed_by"]] += 1
        col = []
        for r in team_rows:
            if col and P(r["changed_at"]) - P(col[-1]["changed_at"]) <= timedelta(minutes=2):
                col[-1] = dict(r, old_value=col[-1]["old_value"])
            else:
                col.append(r)
        first = col[0]
        hops = len(col) - 1
        stats["team_hops"].append(hops)
        stats["two_plus"] += hops >= 2
        seen, bounced = {first["new_value"]}, False
        for r in col[1:]:
            if r["new_value"] in seen:
                bounced = True
            seen.add(r["new_value"])
        stats["bounces"] += bounced
        by_rule = first["changed_by"] in rule_names
        mis = False
        if by_rule:
            stats["rule_routed"] += 1
            per_rule[first["changed_by"]]["routed"] += 1
            if len(col) > 1 and col[1]["changed_by"] not in rule_names and (first["new_value"], col[1]["new_value"]) not in planned:
                mis = True
                stats["misrouted"] += 1
                mis_ids.add(tid)
                per_rule[first["changed_by"]]["misrouted"] += 1
                per_rule[first["changed_by"]]["moved_to"][col[1]["new_value"]] += 1
        t = tk[tid]
        if by_rule and t["solved_at"]:
            hrs = (P(t["solved_at"]) - P(t["created_at"])).total_seconds() / 3600
            (mis_by_reason if mis else cor_by_reason)[t["contact_reason"]].append(hrs)
        assignee_rows = [r for r in rows_ if r["field"] == "assignee"]
        for j, r in enumerate(col):
            arr = P(r["changed_at"])
            nxt = P(col[j + 1]["changed_at"]) if j + 1 < len(col) else datetime(2099, 1, 1)
            a = next((P(x["changed_at"]) for x in assignee_rows if arr <= P(x["changed_at"]) < nxt), None)
            if a:
                arrivals[r["new_value"]].append({"bh": bh_between(arr, a), "cal": (a - arr).total_seconds() / 3600, "misroute": j == 1 and mis})
    acc_rate = stats["misrouted"] / stats["rule_routed"]
    rule_table = {}
    for name in rule_names:
        pr = per_rule.get(name, {"routed": 0, "misrouted": 0, "moved_to": Counter()})
        rate = pr["misrouted"] / pr["routed"] if pr["routed"] else 0
        ow = overwritten[name] / fires[name] if fires[name] else 0
        if fires[name] == 0:
            verdict = "remove rule"
        elif ow >= 0.10:
            verdict = "reorder rules"
        elif pr["routed"] < 30:
            verdict = "low sample"
        elif rate >= 0.15 or rate >= 2 * acc_rate:
            verdict = "fix conditions"
        else:
            verdict = "healthy"
        rule_table[name] = {"routed": pr["routed"], "misrouted": pr["misrouted"], "misroute_rate": round(rate, 3),
                            "top_moved_to": pr["moved_to"].most_common(1)[0][0] if pr["moved_to"] else None,
                            "fires_raw": fires[name], "overwritten_share": round(ow, 3), "verdict": verdict}
    all_bh = [x["bh"] for v in arrivals.values() for x in v]
    team_meds = {tm: med([x["bh"] for x in v]) for tm, v in arrivals.items()}
    med_of_meds = statistics.median([m for tm, m in team_meds.items() if len(arrivals[tm]) >= 20])
    team_table = {}
    for tm, v in arrivals.items():
        bhs = [x["bh"] for x in v]
        long_ = sum(x["bh"] >= 24 for x in v)
        long_cal = sum(x["cal"] >= 24 for x in v)
        idle = len(v) >= 20 and (statistics.median(bhs) >= 2 * statistics.median(all_bh) or long_ / len(v) >= 0.10)
        team_table[tm] = {"arrivals": len(v), "arrived_by_misroute": sum(x["misroute"] for x in v), "median_wait_bh": med(bhs), "p90_wait_bh": p90(bhs),
                          "waited_24bh_plus": long_, "waited_24_calendar_h_plus": long_cal, "idle_queue": idle}
    cost = {}
    extra = 0.0
    for reason in sorted(set(mis_by_reason) | set(cor_by_reason)):
        m_, c_ = mis_by_reason.get(reason, []), cor_by_reason.get(reason, [])
        if len(m_) >= 30 and len(c_) >= 30:
            e = (statistics.median(m_) - statistics.median(c_)) * len(m_)
            cost[reason] = {"misrouted": len(m_), "correct": len(c_), "median_misrouted_h": med(m_), "median_correct_h": med(c_), "extra_hours": round(e, 1)}
            extra += e
    example = next(tid for tid, rows_ in by_t.items() if any(r["changed_by"] == "R5 Lost package to Priority Desk" for r in rows_) and any(r["changed_by"] == "R3 Shipping keywords" for r in rows_))
    return {
        "window": ["2026-09-28", "2026-10-25"], "tickets": len(tickets), "history_rows": len(hist),
        "first_team_by_rule": stats["rule_routed"], "first_team_by_person": len(tickets) - stats["rule_routed"],
        "misrouted": stats["misrouted"], "misroute_rate": round(acc_rate, 3),
        "median_team_hops": statistics.median(stats["team_hops"]), "share_2plus_hops": round(stats["two_plus"] / len(tickets), 3),
        "bounces": stats["bounces"], "planned_escalations_tier1_to_tier2": sum(1 for r in hist if r["field"] == "team" and r["old_value"] == "Tier 1" and r["new_value"] == "Tier 2"),
        "rules": rule_table, "teams": team_table, "median_wait_all_arrivals_bh": med(all_bh), "median_of_team_medians_bh": round(med_of_meds, 2),
        "cost": cost, "extra_resolution_hours": round(extra, 1), "r3_r5_example_ticket": example,
    }


# ====================================================================== sla-breach-risk

SLA = {"urgent": (1, 8, False), "high": (2, 24, False), "normal": (8, 40, True), "low": (24, 80, True)}


def sla_due(created, prio):
    fr, res, bh = SLA[prio]
    if bh:
        return bh_add(created, fr), bh_add(created, res)
    return created + timedelta(hours=fr), created + timedelta(hours=res)


def build_sla(w):
    rng, out = w.rng, w.out / "sla-breach-risk"
    roster = [("Ana R.", "Tier 1", "08:00", "18:00", "en, es"), ("Chloe M.", "Tier 1", "08:00", "16:00", "en"), ("Gus L.", "Tier 1", "12:00", "20:00", "en"),
              ("Farah K.", "Billing", "08:00", "16:00", "en"), ("Eli S.", "Shipping", "10:00", "18:00", "en"), ("Ivy N.", "Shipping", "11:00", "19:00", "en")]
    D = lambda m, d, hh, mm: datetime(2026, m, d, hh, mm)
    # key, created, priority, status, team, assignee, subject, replied(bool), customer_after_agent(bool)
    plants = [
        ("C1", D(10, 26, 13, 20), "urgent", "new", "Tier 1", "Chloe M.", "Charged but order not confirmed", False, False),
        ("C2", D(10, 26, 12, 35), "high", "new", "Shipping", "Ben T.", "Delivery driver left sofa outside", False, False),
        ("C3", D(10, 23, 16, 50), "normal", "new", "Billing", "Farah K.", "Invoice shows wrong billing address", False, False),
        ("C4", D(10, 25, 14, 40), "high", "pending", "Tier 1", "Ana R.", "Replacement part still not received", True, True),
        ("C5", D(10, 26, 13, 5), "urgent", "new", "Shipping", "", "Order {o} delivered to wrong house", False, False),
        ("A1", D(10, 26, 13, 10), "high", "new", "Billing", "Farah K.", "Card declined but money taken", False, False),
        ("A2", D(10, 23, 17, 30), "normal", "new", "Billing", "Farah K.", "Need receipt for tax purposes", False, False),
        ("A3", D(10, 25, 16, 45), "high", "open", "Billing", "Lena V.", "Refund amount is less than expected", True, False),
        ("A4", D(10, 26, 9, 30), "normal", "new", "Billing", "", "Gift card charged twice", False, False),
        ("A5", D(10, 25, 17, 20), "high", "open", "Billing", "Lena V.", "Promo discount missing from refund", True, False),
        ("A6", D(10, 25, 15, 30), "high", "open", "Billing", "Farah K.", "Duplicate charge on order {o}", True, False),
        ("A7", D(10, 25, 15, 50), "high", "open", "Billing", "Farah K.", "Klarna payment not showing", True, False),
        ("A8", D(10, 26, 8, 45), "normal", "new", "Tier 1", "Chloe M.", "Can't change delivery date online", False, False),
        ("A9", D(10, 26, 13, 40), "high", "new", "Tier 1", "", "Hola, mi pedido llegó incompleto", False, False),
        ("A10", D(10, 22, 15, 0), "low", "new", "Tier 1", "Gus L.", "Question about lamp bulb type", False, False),
        ("A11", D(10, 26, 9, 10), "normal", "new", "Shipping", "Eli S.", "Order {o} missing a chair leg", False, False),
        ("A12", D(10, 26, 8, 20), "normal", "new", "Shipping", "Ivy N.", "Tracking shows delivered, nothing here", False, False),
        ("A13", D(10, 25, 16, 10), "high", "open", "Shipping", "Ben T.", "Rug delivery rescheduled twice", True, False),
        ("F2", D(10, 25, 17, 0), "high", "pending", "Shipping", "Eli S.", "Wrong color rug delivered", True, True),
        ("B1", D(10, 26, 11, 30), "urgent", "new", "Shipping", "Eli S.", "Glass table arrived shattered", False, False),
        ("B2", D(10, 23, 9, 0), "normal", "new", "Tier 1", "Gus L.", "Account email change request", False, False),
        ("B3", D(10, 25, 13, 0), "high", "open", "Billing", "Farah K.", "Charged after cancelling order", True, False),
    ]
    rows, n = [], 88000
    keyed = {}

    def mk(created, prio, status, team, assignee, subject, replied, cust_after, channel=None):
        nonlocal n
        n += 1
        fr_due, res_due = sla_due(created, prio)
        first_reply = created + timedelta(minutes=rng.randint(20, 90)) if replied else None
        last_agent = first_reply + timedelta(minutes=rng.randint(30, 300)) if replied else None
        if last_agent and last_agent > NOW - timedelta(minutes=30):
            last_agent = NOW - timedelta(minutes=rng.randint(40, 90))
            first_reply = min(first_reply, last_agent)
        if cust_after:
            last_cust = last_agent + timedelta(minutes=rng.randint(20, 120))
            last_cust = min(last_cust, NOW - timedelta(minutes=15))
        elif replied and status in ("pending", "hold"):
            last_cust = first_reply - timedelta(minutes=rng.randint(5, 15))
        elif replied:
            last_cust = last_agent + timedelta(minutes=rng.randint(10, 60))
            last_cust = min(last_cust, NOW - timedelta(minutes=10))
        else:
            last_cust = created
        paused = status in ("pending", "hold")
        r = {"ticket_id": str(n), "created_at": iso(created), "channel": channel or rng.choice(["email", "email", "web", "chat"]), "priority": prio,
             "status": status, "team": team, "assignee": assignee, "subject": subject.format(o=w.order_no()),
             "first_agent_reply_at": iso(first_reply) if first_reply else "", "last_customer_message_at": iso(last_cust),
             "last_agent_reply_at": iso(last_agent) if last_agent else "",
             "first_response_due_at": "" if (replied or paused) else iso(fr_due), "resolution_due_at": "" if paused else iso(res_due)}
        rows.append(r)
        return r

    for p in plants:
        keyed[p[0]] = mk(*p[1:])
    BG_SUBJ = ["Question about assembly", "Change shipping address", "Can I add an item to my order", "Return label request", "Lamp shade size",
               "Discount code expired", "Sofa fabric samples", "Delivery window options", "Order confirmation not received", "Duvet care question",
               "Exchange for a different size", "Payment plan question", "Store pickup availability", "Warranty question", "Missing assembly screws"]
    teams_agents = {"Tier 1": ["Ana R.", "Chloe M.", "Gus L.", "Dev P."], "Billing": ["Farah K."], "Shipping": ["Eli S.", "Ivy N.", "Ben T."]}
    while len(rows) < 118:
        team = rng.choices(list(teams_agents), weights=[50, 15, 35])[0]
        prio = rng.choices(["normal", "low", "high"], weights=[70, 25, 5])[0]
        kind = rng.random()
        if kind < 0.15:
            created = NOW - timedelta(days=rng.uniform(1, 6), minutes=rng.randint(0, 600))
            status = rng.choice(["pending", "pending", "hold"])
            r = mk(created, prio, status, team, rng.choice(teams_agents[team]), rng.choice(BG_SUBJ), True, False)
            continue
        if kind < 0.25:
            created = NOW.replace(hour=10, minute=30) + timedelta(minutes=rng.randint(0, 200))
            replied = False
            prio = "normal"
        else:
            created = NOW - timedelta(days=rng.uniform(0, 3), hours=rng.uniform(0, 6))
            replied = True
        fr_due, res_due = sla_due(created, prio)
        earliest = res_due if replied else min(fr_due, res_due)
        if earliest <= NOW + timedelta(hours=4, minutes=15) or created >= NOW - timedelta(minutes=20):
            continue
        mk(created, prio, "open" if replied else "new", team, rng.choice(teams_agents[team]) if rng.random() < 0.9 else "", rng.choice(BG_SUBJ), replied, False)
    rows.sort(key=lambda r: r["created_at"])
    w.write_csv("open_tickets.csv", rows, list(rows[0]), out=out)
    held = Counter(r["assignee"] for r in rows)
    ros = [{"agent": a, "team": t, "shift_start": s, "shift_end": e, "open_tickets_held": held[a], "languages": l} for a, t, s, e, l in roster]
    w.write_csv("on_shift_today.csv", ros, list(ros[0]), out=out)
    w.write_text(out / "sla_policy.md",
                 "# Harbor & Pine SLA policy\n\nTime zone: America/Phoenix. Business hours: Monday to Friday, 08:00 to 18:00. Holidays: 2026-11-26, 2026-12-25.\n\n"
                 "| Priority | First response | Resolution | Clock |\n|---|---|---|---|\n"
                 "| Urgent | 1 hour | 8 hours | calendar hours, 24/7 |\n| High | 2 hours | 24 hours | calendar hours, 24/7 |\n"
                 "| Normal | 8 hours | 40 hours | business hours |\n| Low | 24 hours | 80 hours | business hours |\n\n"
                 "Targets are the same on every channel. Both clocks start when the ticket is created. The first-response clock stops at the first public agent reply.\n"
                 "Statuses pending and hold pause both clocks; the help desk leaves due times empty while a ticket is paused.\n")
    w.write_text(out / "queue_view.json", json.dumps({"view": "All unsolved tickets", "as_of": iso(NOW), "count": len(rows)}, indent=2) + "\n")

    # ---- key
    horizon = NOW + timedelta(hours=4)
    rost = {a: {"team": t, "end": datetime(2026, 10, 26, int(e[:2]), int(e[3:])), "langs": l} for a, t, s, e, l in roster}
    items, paused, fix = [], 0, []
    for r in rows:
        paused_status = r["status"] in ("pending", "hold")
        if paused_status:
            if r["last_customer_message_at"] > r["last_agent_reply_at"]:
                fr_due, res_due = sla_due(P(r["created_at"]), r["priority"])
                fix.append(r["ticket_id"])
                items.append((res_due, "resolution", r, True))
            else:
                paused += 1
            continue
        cands = []
        if r["first_response_due_at"]:
            cands.append((P(r["first_response_due_at"]), "first response"))
        cands.append((P(r["resolution_due_at"]), "resolution"))
        due, typ = min(cands)
        items.append((due, typ, r, False))
    buckets = Counter()
    by_type = defaultdict(Counter)
    lst = []
    for due, typ, r, f in items:
        left = (due - NOW).total_seconds() / 60
        b = "breached" if left <= 0 else "critical" if left <= 60 else "at risk" if due <= horizon else "safe"
        buckets[b] += 1
        by_type[b][typ] += 1
        if b in ("critical", "at risk", "breached"):
            lst.append({"ticket": r["ticket_id"], "plant": next((k for k, v in keyed.items() if v is r), None), "bucket": b, "type": typ,
                        "due": iso(due), "minutes_left": round(left), "priority": r["priority"], "team": r["team"], "assignee": r["assignee"], "fix_status": f})
    pr = {"urgent": 0, "high": 1, "normal": 2, "low": 3}
    active = sorted([x for x in lst if x["bucket"] != "breached"], key=lambda x: (x["minutes_left"], pr[x["priority"]], x["ticket"]))
    count_list = Counter(x["assignee"] for x in active)
    open_held = dict(held)
    for x in active:
        due = P(x["due"])
        a = x["assignee"]
        hours_left_shift = (rost[a]["end"] - NOW).total_seconds() / 3600 if a in rost else 0
        if a in rost and rost[a]["end"] > due and count_list[a] < 3 * hours_left_shift + 1e-9:
            x["owner"], x["verdict"] = a, ("fix status" if x["fix_status"] else "keep owner")
            continue
        es = "Hola" in next(r for r in rows if r["ticket_id"] == x["ticket"])["subject"]
        cands = [b for b, v in rost.items() if v["team"] == x["team"] and v["end"] > due and (not es or "es" in v["langs"])]
        if not cands:
            x["owner"], x["verdict"] = "lead", "escalate to lead"
            continue
        best = min(cands, key=lambda b: (count_list[b], open_held.get(b, 0)))
        if a:
            count_list[a] -= 1
        count_list[best] += 1
        x["owner"], x["verdict"] = best, ("fix status" if x["fix_status"] else "reassign")
        x["acceptable_owners"] = cands
    cap = {}
    for tm in ["Tier 1", "Billing", "Shipping"]:
        c = sum(max(0, (min(v["end"], horizon) - NOW).total_seconds() / 3600) * 3 for v in rost.values() if v["team"] == tm)
        need = sum(1 for x in active if x["team"] == tm)
        cap[tm] = {"critical": sum(1 for x in active if x["team"] == tm and x["bucket"] == "critical"),
                   "at_risk": sum(1 for x in active if x["team"] == tm and x["bucket"] == "at risk"),
                   "agents_on_shift": sum(1 for v in rost.values() if v["team"] == tm), "capacity": round(c, 1), "over_capacity": max(0, round(need - c, 1))}
    breached = sorted([x for x in lst if x["bucket"] == "breached"], key=lambda x: x["due"])
    return {"now": iso(NOW), "horizon_end": iso(horizon), "open_tickets": len(rows), "by_status": dict(Counter(r["status"] for r in rows)),
            "buckets": dict(buckets), "buckets_by_type": {k: dict(v) for k, v in by_type.items()}, "paused_set_aside": paused, "fix_status": fix,
            "pick_up_list": active, "breached": breached, "teams": cap}


# ====================================================================== backlog-burndown

BB_Q = {
    "order_status": ["Hi, can you tell me where my order is? Tracking hasn't changed since Tuesday.", "My order was meant to arrive last week, any news?",
                     "The tracking link says label created, has it actually shipped?", "Can you confirm the delivery date for my order?",
                     "I got two tracking numbers but only one box arrived. Where is the other one?", "The carrier says the address is incomplete, can you check it?"],
    "returns": ["I mailed the return a week ago, when will you process it?", "Can I exchange the chair instead of returning it?",
                "The return label you sent has the wrong address on it.", "Do I have to pay for return shipping on a sale item?",
                "Can I return the lamp in store instead of mailing it?", "I lost the packaging, can I still return the rug?"],
    "billing": ["I was charged twice for my order, can you refund one?", "Why is my refund less than what I paid?",
                "Can you send me a VAT invoice?", "My card was charged before the order shipped, is that normal?",
                "Can I switch the payment to a different card?", "The Klarna installment amount looks wrong."],
    "damaged_item": ["The table leg arrived cracked, photos attached. What happens next?", "The lamp shade was dented in the box.",
                     "Two of the four chairs have scratches on the seat.", "The mirror arrived shattered, I can't use it.",
                     "The duvet cover has a tear along the seam.", "The rug arrived with a stain in the corner."],
    "product_question": ["Does the oak table come in white?", "What size bulb does the ceramic lamp take?",
                         "Is the rattan chair suitable for outdoors?", "How tall is the walnut shelf?",
                         "Will the linen duvet be back in stock in king size?", "Do you sell replacement cushions for the bench?"],
}
BB_DELAY_Q = ["Hi, my order has been stuck on 'processing' for days. When will it ship?",
              "My order still says processing and hasn't shipped. When is it going to ship?",
              "Order placed on the 18th still hasn't shipped, it just says processing. When will it go out?",
              "Why is my order still processing? When will it actually ship?",
              "My order from last weekend hasn't shipped, status is still processing. Any idea when it will?"]
BB_THANKS = ["Thanks so much, that sorted it!", "Perfect, thank you!", "Got it, thanks for your help.", "Great, all good now. Thank you!", "Thank you, that's everything."]
BB_THANKS_ASK = ["Thanks! One more thing, can I change the delivery address?", "Thank you! Also, do you have the matching chairs in stock?",
                 "Thanks for that. Can you tell me when the refund will show up?"]
BB_RESOLVE = ["I've sent a replacement and you'll get a tracking email today.", "Your refund has been issued and should reach your card in 5 to 7 business days.",
              "I've updated the delivery address on your order.", "I've resent the return label to your email."]
# A pending ticket waits on the customer, so our last message asks something that fits its contact reason.
BB_ASK = {
    "order_status": ["Could you confirm the order number so I can check with the carrier?", "Can you confirm the delivery address on the order so I can check it with the carrier?",
                     "Could you tell me what the tracking page shows right now?", "Could you confirm the order number so I can check with the carrier?"],
    "returns": ["Could you confirm which item you'd like to return?", "Could you confirm which item you'd like to exchange?",
                "Could you send your order number so I can create the return label?", "Could you confirm whether the item has been used?"],
    "billing": ["Could you send the last 4 digits of the card that was charged?", "Could you confirm the order number for the charge?",
                "Could you send the billing address you'd like on the invoice?", "Could you confirm the date of the charge on your statement?"],
    "damaged_item": ["Could you send us a photo of the item so we can sort this out?", "Could you send a photo of the box and the damage?",
                     "Could you confirm which part arrived damaged?", "Could you send us a photo of the item so we can sort this out?"],
    "product_question": ["Could you confirm which product you're asking about?", "Could you send the link to the product you mean?",
                         "Could you tell me the size of the space you're measuring for?", "Could you confirm which colour you're interested in?"],
    "shipping_delay": ["Could you confirm the order number so I can check with the warehouse?"] * 4,
}
BB_AGENT = ["Thanks for getting in touch, let me look into this for you.", "I've checked this for you, details below.",
            "Could you send us a photo so we can take a look?", "Could you confirm the order number so I can check?"]


def build_bb(w):
    rng, out = w.rng, w.out / "backlog-burndown"
    snap = datetime(2026, 10, 26, 8, 0)
    custs = w.customers[200:1700]
    rng.shuffle(custs)
    ci = iter(custs)
    rows, n = [], 52000
    used_req = set()

    def nid():
        nonlocal n
        n += rng.randint(1, 9)
        return str(n)

    def mk(age_days, status, reason, last_cust_text, req=None, agent_text=None, agent_gap=None, prio="normal"):
        created = snap - timedelta(days=age_days)
        cust = req or next(ci)
        if status == "open":
            last_agent = created + timedelta(hours=rng.uniform(1, max(1.5, age_days * 24 * 0.4))) if age_days > 0.3 else None
            last_cust = (last_agent or created) + timedelta(hours=rng.uniform(0.2, max(0.5, (snap - (last_agent or created)).total_seconds() / 3600 * 0.6)))
            if last_agent:
                m1 = ("agent", agent_text or rng.choice(BB_AGENT))
            else:
                m1 = ("", "")
            m2 = ("customer", last_cust_text)
            lc, la = last_cust, last_agent
        else:
            lc = created + timedelta(minutes=rng.randint(5, 60))
            la = snap - timedelta(days=agent_gap) if agent_gap is not None else lc + timedelta(hours=rng.uniform(1, 30))
            if la <= lc:
                la = lc + timedelta(hours=1)
            m1 = ("customer", last_cust_text)
            m2 = ("agent", agent_text or rng.choice(BB_ASK[reason]))
        r = {"ticket_id": nid(), "created_at": iso(created), "status": status, "priority": prio,
             "team": {"order_status": "Shipping", "shipping_delay": "Shipping", "returns": "Returns", "billing": "Billing", "damaged_item": "Returns", "product_question": "Tier 1"}[reason],
             "assignee": rng.choice(["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K.", "Ivy N.", ""]),
             "contact_reason": reason, "requester_id": cust["id"], "requester_name": cust["name"],
             "last_customer_message_at": iso(lc), "last_agent_reply_at": iso(la) if la else "",
             "message_1_from": m1[0], "message_1_text": m1[1], "message_2_from": m2[0], "message_2_text": m2[1]}
        rows.append(r)
        return r

    ages = [(0, 1, 26), (1, 3, 30), (3, 7, 40), (7, 14, 90), (14, 30, 95), (30, 45, 34)]
    reasons = [("order_status", 30), ("returns", 22), ("billing", 18), ("damaged_item", 12), ("product_question", 18)]
    key_ids = {"thanks": [], "thanks_ask": [], "merge_keep": [], "merge_away": [], "merge_decoy": [], "delay": [], "stale_wait": [], "fresh_wait": []}
    # planted team-owed
    for i in range(22):
        r = mk(rng.uniform(1, 20), "open", rng.choice([x for x, _ in reasons]), rng.choice(BB_THANKS), agent_text=rng.choice(BB_RESOLVE))
        key_ids["thanks"].append(r["ticket_id"])
    for i in range(3):
        r = mk(rng.uniform(1, 10), "open", "order_status", BB_THANKS_ASK[i], agent_text=rng.choice(BB_RESOLVE))
        key_ids["thanks_ask"].append(r["ticket_id"])
    for i in range(18):
        r = mk(rng.uniform(4, 7.5), "open", "shipping_delay", rng.choice(BB_DELAY_Q))
        key_ids["delay"].append(r["ticket_id"])
    for g in range(10):
        cust = next(ci)
        reason = rng.choice(["order_status", "returns", "billing", "damaged_item"])
        k = 3 if g < 2 else 2
        base = rng.uniform(3, 25)
        grp = []
        for j in range(k):
            grp.append(mk(base - j * rng.uniform(0.5, 2.5), "open", reason, rng.choice(BB_Q[reason]), req=cust))
        grp.sort(key=lambda r: r["created_at"])
        key_ids["merge_keep"].append(grp[0]["ticket_id"])
        key_ids["merge_away"] += [r["ticket_id"] for r in grp[1:]]
    for g in range(3):
        cust = next(ci)
        a, b = rng.sample(["order_status", "returns", "billing", "product_question"], 2)
        key_ids["merge_decoy"] += [mk(rng.uniform(2, 10), "open", a, rng.choice(BB_Q[a]), req=cust)["ticket_id"],
                                   mk(rng.uniform(2, 10), "open", b, rng.choice(BB_Q[b]), req=cust)["ticket_id"]]
    for g in range(2):
        cust = next(ci)
        key_ids["merge_decoy"] += [mk(25, "open", "returns", rng.choice(BB_Q["returns"]), req=cust)["ticket_id"],
                                   mk(9, "open", "returns", rng.choice(BB_Q["returns"]), req=cust)["ticket_id"]]
    planted_open = len(rows)
    target_open = 315
    # background team-owed by age bucket
    bg = []
    for lo, hi, cnt in ages:
        bg += [rng.uniform(lo, hi) for _ in range(cnt)]
    rng.shuffle(bg)
    for a in bg[: target_open - planted_open]:
        reason = rng.choices([x for x, _ in reasons], weights=[y for _, y in reasons])[0]
        mk(a, "open", reason, rng.choice(BB_Q[reason]), prio=rng.choice(["normal"] * 6 + ["high", "low"]))
    # waiting on customer
    for i in range(31):
        reason = rng.choice([x for x, _ in reasons])
        gap = rng.uniform(7.5, 20)
        r = mk(gap + rng.uniform(0.5, 6), "pending", reason, rng.choice(BB_Q[reason]), agent_gap=gap)
        key_ids["stale_wait"].append(r["ticket_id"])
    for i in range(58):
        reason = rng.choice([x for x, _ in reasons])
        gap = rng.uniform(0.2, 6.5)
        r = mk(gap + rng.uniform(0.2, 5), "pending", reason, rng.choice(BB_Q[reason]), agent_gap=gap)
        key_ids["fresh_wait"].append(r["ticket_id"])
    for i in range(24):
        reason = rng.choice(["order_status", "damaged_item", "returns"])
        mk(rng.uniform(2, 30), "hold", reason, rng.choice(BB_Q[reason]),
           agent_text="We've asked the warehouse to check this and will update you as soon as they reply.")
    rows.sort(key=lambda r: int(r["ticket_id"]))
    # re-number by created order so ticket IDs rise with time
    rows.sort(key=lambda r: r["created_at"])
    remap = {}
    base_id = 51000
    for r in rows:
        base_id += rng.randint(3, 11)
        remap[r["ticket_id"]] = str(base_id)
        r["ticket_id"] = str(base_id)
    for k_ in key_ids:
        key_ids[k_] = [remap[x] for x in key_ids[k_]]
    w.write_csv("open_tickets.csv", rows, list(rows[0]), out=out)
    w.write_text(out / "queue_view.json", json.dumps({"view": "All unsolved tickets", "as_of": iso(snap), "count": len(rows)}, indent=2) + "\n")
    w.write_text(out / "ops_notes.md",
                 "# Ops notes\n\n- Warehouse: the Phoenix warehouse conveyor broke on Oct 19. Orders placed Oct 17 to 22 are shipping in order received as of Oct 24. "
                 "The warehouse has not confirmed a date for the remaining orders. Customers get a tracking email the day their order ships.\n"
                 "- Backlog target: no team-owed ticket older than 7 days.\n")
    # flow
    flow = []
    win0, win1 = date(2026, 9, 28), date(2026, 10, 25)
    open_in_window = [r for r in rows if win0 <= P(r["created_at"]).date() <= win1]
    for r in open_in_window:
        flow.append({"ticket_id": r["ticket_id"], "created_at": r["created_at"], "solved_at": ""})
    fid = 40000
    for d in w.days(win0, win1):
        last7 = d >= date(2026, 10, 19)
        wk = d.weekday() < 5
        solved_today = (rng.randint(78, 88) if wk else rng.randint(45, 55)) if last7 else (rng.randint(66, 74) if wk else rng.randint(38, 46))
        for _ in range(solved_today):
            fid += 1
            lag = rng.choice([0, 0, 0, 1, 1, 2, 3, 5, 8, 12, 20])
            st = datetime(d.year, d.month, d.day) + timedelta(minutes=rng.randint(7 * 60, 21 * 60))
            ct = st - timedelta(days=lag, hours=rng.uniform(0.5, 6))
            flow.append({"ticket_id": f"S{fid}", "created_at": iso(ct), "solved_at": iso(st)})
    # renumber flow ids into one numeric space by created time
    flow.sort(key=lambda r: r["created_at"])
    for r in flow:
        if r["ticket_id"].startswith("S"):
            r["ticket_id"] = str(int(r["ticket_id"][1:]) - 10000)
    w.write_csv("ticket_flow.csv", flow, ["ticket_id", "created_at", "solved_at"], out=out)

    # ---- key
    def in_win(s, a, b):
        return bool(s) and a <= P(s).date() <= b

    l7 = (date(2026, 10, 19), win1)
    c7 = sum(in_win(r["created_at"], *l7) for r in flow) / 7
    s7 = sum(in_win(r["solved_at"], *l7) for r in flow) / 7
    cw = sum(in_win(r["created_at"], win0, win1) for r in flow) / 28
    sw = sum(in_win(r["solved_at"], win0, win1) for r in flow) / 28
    team_owed = [r for r in rows if r["status"] == "open"]
    status_ct = Counter(r["status"] for r in rows)

    def bucket(r):
        a = (snap - P(r["created_at"])).total_seconds() / 86400
        return "<1" if a < 1 else "1-3" if a < 3 else "3-7" if a < 7 else "7-14" if a < 14 else "14-30" if a < 30 else "30+"

    ages_t = {b: Counter() for b in ["<1", "1-3", "3-7", "7-14", "14-30", "30+"]}
    for r in rows:
        ages_t[bucket(r)][r["status"]] += 1
    net7 = s7 - c7
    netw = sw - cw
    close = len(key_ids["thanks"])
    merged = len(key_ids["merge_away"])
    bulk = len(key_ids["delay"])
    after = len(team_owed) - close - merged - bulk
    return {"snapshot": iso(snap), "window": [win0.isoformat(), win1.isoformat()], "open": len(rows), "by_status": dict(status_ct),
            "team_owed": len(team_owed), "team_owed_7plus_days": sum(1 for r in team_owed if (snap - P(r["created_at"])).days >= 7),
            "age_buckets": {b: dict(v) for b, v in ages_t.items()},
            "flow": {"last7": {"created_per_day": round(c7, 1), "solved_per_day": round(s7, 1), "net": round(net7, 1)},
                     "window": {"created_per_day": round(cw, 1), "solved_per_day": round(sw, 1), "net": round(netw, 1)},
                     "flow_rows": len(flow), "created_in_window": sum(in_win(r["created_at"], win0, win1) for r in flow),
                     "solved_in_window": sum(in_win(r["solved_at"], win0, win1) for r in flow)},
            "days_to_clear": round(len(team_owed) / net7, 1) if net7 > 0 else "not clearing",
            "actions": {"close_thanks": key_ids["thanks"], "close_with_final_message": key_ids["stale_wait"],
                        "merge_keep": key_ids["merge_keep"], "merge_away": key_ids["merge_away"], "bulk_reply_shipping_delay": key_ids["delay"]},
            "decoys": {"thanks_but_asks": key_ids["thanks_ask"], "merge_decoys": key_ids["merge_decoy"], "fresh_waiting": len(key_ids["fresh_wait"])},
            "backlog_after": after, "days_to_clear_after": round(after / net7, 1) if net7 > 0 else "not clearing"}


# ====================================================================== shift-handoff

def build_sh(w):
    rng, out = w.rng, w.out / "shift-handoff"
    s0, s1 = datetime(2026, 10, 26, 6, 0), datetime(2026, 10, 26, 14, 0)
    custs = w.customers[300:900]
    out_agents = ["Ben T.", "Dev P.", "Kai O."]
    rows, n, acts = [], 90000, []
    planted = {}

    def nid():
        nonlocal n
        n += rng.randint(1, 4)
        return str(n)

    REASON_SUBJ = {"order_status": ["Where is my order", "Tracking not updating", "Delivery date?"],
                   "damaged_item": ["Item arrived damaged", "Broken lamp base", "Cracked table top"],
                   "returns": ["Return label", "Exchange request"], "billing": ["Charged twice", "Refund status"],
                   "product_question": ["Sofa fabric question", "Lamp bulb size"], "account_login": ["Can't log in"]}

    def mk(created, status, prio, assignee, reason, sla_due, m1, m2, subject=None):
        c = rng.choice(custs)
        tid = nid()
        r = {"ticket_id": tid, "created_at": iso(created), "status": status, "priority": prio, "team": "Support", "assignee": assignee,
             "subject": subject or rng.choice(REASON_SUBJ[reason]), "contact_reason": reason,
             "last_customer_message_at": "", "last_agent_reply_at": "", "sla_due_at": iso(sla_due) if sla_due else ""}
        for i, (at, frm, by, text) in enumerate([m1, m2]):
            r[f"message_{i + 1}_at"] = iso(at) if at else ""
            r[f"message_{i + 1}_from"] = frm
            r[f"message_{i + 1}_by"] = by
            r[f"message_{i + 1}_text"] = text.replace("{first}", c["name"].split()[0]) if text else ""
        cust_times = [at for at, frm, by, t in [m1, m2] if frm == "customer" and at]
        ag_times = [at for at, frm, by, t in [m1, m2] if frm == "agent" and at]
        r["last_customer_message_at"] = iso(max(cust_times)) if cust_times else iso(created)
        r["last_agent_reply_at"] = iso(max(ag_times)) if ag_times else ""
        rows.append(r)
        return r

    D = lambda d, hh, mm: datetime(2026, 10, d, hh, mm)
    # pick-up first: SLA breached or due by 16:00
    planted["S1"] = mk(D(26, 7, 40), "open", "high", "Ben T.", "damaged_item", D(26, 11, 0),
                       (D(26, 7, 40), "customer", "", "My glass table arrived shattered and there's glass everywhere. I need this picked up today."), (None, "", "", ""), "Glass table shattered on delivery")
    planted["S2"] = mk(D(23, 16, 15), "open", "normal", "Dev P.", "billing", D(26, 14, 45),
                       (D(23, 16, 40), "agent", "Dev P.", "Hi {first}, thanks for your message. Could you send the last 4 digits of the card?"),
                       (D(26, 6, 50), "customer", "", "It's the card ending 4412. I can see two charges of $189 for the same order."), "Charged twice for one order")
    planted["S3"] = mk(D(23, 17, 30), "open", "normal", "Kai O.", "returns", D(26, 15, 30),
                       (D(23, 17, 30), "customer", "", "The return label you emailed won't scan at the post office. Can you send a new one?"), (None, "", "", ""), "Return label won't scan")
    # urgent/high team-owed (due later)
    planted["U1"] = mk(D(25, 22, 10), "open", "urgent", "Dev P.", "order_status", D(26, 18, 10),
                       (D(25, 22, 10), "customer", "", "Delivery van left my sofa on the sidewalk in the rain. Please send someone."), (None, "", "", ""), "Sofa left outside in rain")
    planted["U2"] = mk(D(26, 8, 5), "open", "high", "Ana R.", "billing", D(26, 16, 5) + timedelta(minutes=50),
                       (D(26, 8, 5), "customer", "", "I cancelled order yesterday but was still charged $640. Please refund."), (None, "", "", ""), "Charged after cancelling")
    planted["U3"] = mk(D(26, 11, 20), "open", "high", "Gus L.", "damaged_item", D(26, 19, 20),
                       (D(26, 11, 20), "customer", "", "Two of the dining chairs arrived with broken legs, we have guests Friday."), (None, "", "", ""), "Two chairs with broken legs")
    # unassigned team-owed waiting >1h
    for k_, t_, reason, text, subj in [("N1", D(26, 6, 40), "order_status", "Tracking says delivered yesterday but nothing arrived. Can you check with the carrier?", "Delivered but not received"),
                                       ("N2", D(26, 8, 15), "returns", "Can I swap the queen duvet for a king instead of returning it?", "Exchange duvet size"),
                                       ("N3", D(26, 10, 5), "product_question", "Is the walnut shelf solid wood or veneer?", "Walnut shelf material"),
                                       ("N4", D(26, 12, 30), "account_login", "Password reset email never arrives, I've checked spam twice.", "Password reset email missing")]:
        planted[k_] = mk(t_, "new", "normal", "", reason, t_ + timedelta(hours=26), (t_, "customer", "", text), (None, "", "", ""), subj)
    # decoys
    planted["X_unassigned_recent"] = mk(D(26, 13, 35), "new", "normal", "", "order_status", D(27, 13, 35),
                                        (D(26, 13, 35), "customer", "", "Hi, has my order shipped yet?"), (None, "", "", ""), "Has my order shipped")
    planted["X_urgent_pending"] = mk(D(26, 9, 0), "pending", "urgent", "Ana R.", "damaged_item", None,
                                     (D(26, 9, 0), "customer", "", "The mirror arrived cracked."),
                                     (D(26, 9, 25), "agent", "Ana R.", "So sorry {first}. Could you send a photo of the crack so I can arrange a replacement?"), "Mirror arrived cracked")
    # owed follow-ups
    fups = [("F1", D(26, 6, 50), "open", "Ben T.", "order_status", (D(26, 6, 55), "customer", "", "Still no update on my rug delivery, it's been 9 days."),
             (D(26, 9, 10), "agent", "Ben T.", "I'll check with the carrier this morning and update you by 3pm today."), "Rug delivery delayed"),
            ("F2", D(25, 15, 0), "hold", "Dev P.", "damaged_item", (D(26, 8, 30), "agent", "Dev P.", "Hi {first}, I've asked the warehouse about a replacement lamp base."),
             (D(26, 10, 40), "internal note", "Dev P.", "Warehouse says stock arrives Wednesday. Will confirm the ship date with them at 1pm and update the customer."), "Lamp base replacement"),
            ("F3", D(26, 6, 20), "open", "Kai O.", "billing", (D(26, 6, 20), "customer", "", "Where is my refund? You received the return two weeks ago."),
             (D(26, 11, 45), "agent", "Kai O.", "I'm checking with our billing team now and will get back to you this afternoon with the refund status."), "Refund status"),
            ("F4", D(24, 10, 0), "hold", "Ana R.", "returns", (D(24, 10, 30), "agent", "Ana R.", "Thanks {first}, your return is registered."),
             (D(26, 12, 50), "internal note", "Ana R.", "Customer called: pickup missed. I'll rebook the courier pickup tomorrow morning and email her the slot."), "Return pickup missed")]
    for k_, created, st, ag, reason, m1, m2, subj in fups:
        planted[k_] = mk(created, st, "normal", ag, reason, created + timedelta(days=3) if created + timedelta(days=3) > s1 + timedelta(hours=3) else s1 + timedelta(hours=30), m1, m2, subj)
    planted["X_promise_yesterday"] = mk(D(25, 9, 0), "hold", "normal", "Gus L.", "order_status", None,
                                        (D(25, 9, 0), "customer", "", "My order shows as split into two boxes, only one came."),
                                        (D(25, 17, 10), "agent", "Gus L.", "I'll check with the warehouse about the second box and let you know."), "Second box missing")
    planted["X_promise_kept"] = mk(D(26, 6, 30), "pending", "normal", "Dev P.", "billing", None,
                                   (D(26, 8, 0), "agent", "Dev P.", "I'll check with billing and come back to you shortly."),
                                   (D(26, 11, 0), "agent", "Dev P.", "Billing confirmed the duplicate charge was voided, it will drop off your statement in 3 to 5 days."), "Duplicate charge voided")
    # background open tickets
    bg_texts = {"order_status": "Can you tell me when my order will arrive?", "returns": "How long does a refund take after you get the return?",
                "billing": "Can I get an invoice with my business name?", "product_question": "Do you sell matching pillowcases?",
                "damaged_item": "The rug corner is frayed, photos attached.", "account_login": "How do I change my account email?"}
    agents_bg = ["Ana R.", "Gus L.", "Ivy N.", "Jo B.", "Ben T.", "Dev P.", "Kai O."]
    for i in range(52):
        reason = rng.choice(list(bg_texts))
        created = s1 - timedelta(hours=rng.uniform(2, 120))
        st = rng.choices(["open", "pending", "hold"], weights=[55, 35, 10])[0]
        prio = rng.choice(["normal", "normal", "normal", "low"])
        if st == "open":
            t1 = created
            mk(created, st, prio, rng.choice(agents_bg), reason, max(created + timedelta(hours=48), s1 + timedelta(hours=3, minutes=rng.randint(0, 600))),
               (t1, "customer", "", bg_texts[reason]), (None, "", "", ""))
        else:
            mk(created, st, prio, rng.choice(agents_bg), reason, None, (created, "customer", "", bg_texts[reason]),
               (created + timedelta(hours=rng.uniform(1, 2)), "agent", rng.choice(agents_bg), "Thanks {first}, could you confirm the order number for me?"))
    # activity
    shift_created_open = [r for r in rows if s0 <= P(r["created_at"]) < s1]
    for r in shift_created_open:
        acts.append({"ticket_id": r["ticket_id"], "event_time": r["created_at"], "event": "created", "who": "customer", "contact_reason": r["contact_reason"]})
    reasons_w = {"order_status": 14, "damaged_item": 9, "returns": 6, "billing": 5, "product_question": 4, "account_login": 3}
    have = Counter(r["contact_reason"] for r in shift_created_open)
    solved_in_shift = 0
    for reason, target in reasons_w.items():
        for _ in range(max(0, target - have[reason])):
            tid = nid()
            ct = s0 + timedelta(minutes=rng.randint(0, 400))
            acts.append({"ticket_id": tid, "event_time": iso(ct), "event": "created", "who": "customer", "contact_reason": reason})
            acts.append({"ticket_id": tid, "event_time": iso(min(ct + timedelta(minutes=rng.randint(20, 120)), s1 - timedelta(minutes=2))), "event": "solved",
                         "who": rng.choice(out_agents + ["Ana R."]), "contact_reason": reason})
            solved_in_shift += 1
    for _ in range(31):
        tid = nid()
        reason = rng.choice(list(reasons_w))
        acts.append({"ticket_id": tid, "event_time": iso(s0 + timedelta(minutes=rng.randint(10, 470))), "event": "solved", "who": rng.choice(out_agents + ["Ana R."]), "contact_reason": reason})
    for r in rng.sample([x for x in rows if x["status"] == "open" and P(x["created_at"]) < s0 and x["ticket_id"] not in {v["ticket_id"] for v in planted.values()}], 3):
        acts.append({"ticket_id": r["ticket_id"], "event_time": iso(s0 + timedelta(minutes=rng.randint(30, 400))), "event": "reopened", "who": "customer", "contact_reason": r["contact_reason"]})
    bounce_ids = []
    for k_, cnt in [("U2", 3), ("N2", 2)]:
        r = planted[k_]
        t = max(P(r["created_at"]), s0) + timedelta(minutes=15)
        for j in range(cnt):
            acts.append({"ticket_id": r["ticket_id"], "event_time": iso(t), "event": "reassigned", "who": rng.choice(out_agents), "contact_reason": r["contact_reason"]})
            t += timedelta(minutes=rng.randint(20, 70))
        bounce_ids.append(r["ticket_id"])
    r = planted["F1"]
    acts.append({"ticket_id": r["ticket_id"], "event_time": iso(D(26, 9, 0)), "event": "reassigned", "who": "Kai O.", "contact_reason": r["contact_reason"]})
    prev_days = [D(19 + i, 0, 0) for i in range(7)]
    prev_counts = {"damaged_item": [2, 1, 3, 2, 2, 1, 2], "order_status": [11, 12, 10, 13, 12, 11, 9], "returns": [5, 6, 4, 7, 5, 6, 5],
                   "billing": [4, 5, 6, 4, 5, 3, 4], "product_question": [4, 3, 5, 4, 3, 4, 2], "account_login": [2, 3, 2, 1, 3, 2, 2]}
    pid = 80000
    for reason, cs in prev_counts.items():
        for day, cnt in zip(prev_days, cs):
            for _ in range(cnt):
                pid += 1
                ct = day + timedelta(hours=6, minutes=rng.randint(0, 479))
                acts.append({"ticket_id": str(pid), "event_time": iso(ct), "event": "created", "who": "customer", "contact_reason": reason})
                if rng.random() < 0.7:
                    acts.append({"ticket_id": str(pid), "event_time": iso(min(ct + timedelta(minutes=rng.randint(30, 200)), day + timedelta(hours=13, minutes=59))),
                                 "event": "solved", "who": rng.choice(out_agents + ["Ana R."]), "contact_reason": reason})
    acts.sort(key=lambda a: a["event_time"])
    rows.sort(key=lambda r: r["created_at"])
    w.write_csv("open_tickets.csv", rows, list(rows[0]), out=out)
    w.write_csv("ticket_activity.csv", acts, list(acts[0]), out=out)
    w.write_text(out / "queue_view.json", json.dumps({"view": "All unsolved tickets", "as_of": iso(s1), "count": len(rows)}, indent=2) + "\n")
    w.write_text(out / "next_shift.md", "Next shift: 14:00 to 22:00. On shift: Ana R., Gus L., Ivy N., Jo B.\nOutgoing shift (06:00 to 14:00): Ben T., Dev P., Kai O. (Ana R. stays on until 18:00).\nNo known incidents.\n")

    # ---- key
    shift_acts = [a for a in acts if s0 <= P(a["event_time"]) < s1]
    created_n = sum(a["event"] == "created" for a in shift_acts)
    solved_n = sum(a["event"] == "solved" for a in shift_acts)
    reopened_n = sum(a["event"] == "reopened" for a in shift_acts)
    team_owed = [r for r in rows if r["status"] in ("new", "open")]
    now_counts = {"team_owed": len(team_owed), "unassigned_team_owed": sum(1 for r in team_owed if not r["assignee"]),
                  "urgent_or_high": sum(1 for r in rows if r["priority"] in ("urgent", "high")),
                  "urgent_or_high_team_owed": sum(1 for r in team_owed if r["priority"] in ("urgent", "high")),
                  "waiting_on_customer": sum(1 for r in rows if r["status"] == "pending"), "on_hold": sum(1 for r in rows if r["status"] == "hold"),
                  "sla_breached": sum(1 for r in rows if r["sla_due_at"] and P(r["sla_due_at"]) <= s1 and r["status"] in ("new", "open"))}
    pick = [planted[k]["ticket_id"] for k in ["S1", "S2", "S3", "U1", "U2", "U3", "N1", "N2", "N3", "N4"]]
    reassign_ct = Counter(a["ticket_id"] for a in shift_acts if a["event"] == "reassigned")
    nxt = {"Ana R.", "Gus L.", "Ivy N.", "Jo B."}
    created_by_reason = Counter(a["contact_reason"] for a in shift_acts if a["event"] == "created")
    return {"shift": [iso(s0), iso(s1)], "open_now": len(rows), "created_in_shift": created_n, "solved_in_shift": solved_n, "reopened_in_shift": reopened_n,
            "open_at_start_rebuilt": len(rows) - created_n - reopened_n + solved_n, "queue_now": now_counts,
            "pick_up_first": pick, "pick_up_plants": ["S1 breached 11:00", "S2 due 14:45", "S3 due 15:30", "U1 urgent", "U2 high", "U3 high", "N1", "N2", "N3", "N4"],
            "not_in_pickup": [planted["X_unassigned_recent"]["ticket_id"], planted["X_urgent_pending"]["ticket_id"]],
            "owed_follow_ups": [planted[k]["ticket_id"] for k in ["F1", "F2", "F3", "F4"]],
            "follow_up_decoys": [planted["X_promise_yesterday"]["ticket_id"], planted["X_promise_kept"]["ticket_id"]],
            "bounces": [t for t, c in reassign_ct.items() if c >= 2], "single_reassign": [t for t, c in reassign_ct.items() if c == 1],
            "created_by_reason_in_shift": dict(created_by_reason),
            "watch": {"damaged_item": {"shift": created_by_reason["damaged_item"], "prior_median": statistics.median(prev_counts["damaged_item"])}},
            "not_watch": {"order_status": {"shift": created_by_reason["order_status"], "prior_median": statistics.median(prev_counts["order_status"])}},
            "assign_to_next_shift": sorted(r["ticket_id"] for r in team_owed if r["assignee"] and r["assignee"] not in nxt)}


# ====================================================================== reopen-rate-analysis

RO_REASON = [("order_status", 28, .06), ("returns", 18, .06), ("billing_refund", 16, .13), ("damaged_item", 10, .12), ("account_login", 12, .04), ("product_question", 16, .04)]
RO_MACRO = {"order_status": "m_207", "returns": "m_311", "billing_refund": "m_402", "damaged_item": "m_515", "account_login": "m_120", "product_question": "m_130"}
RO_CAUSE_TEXT = {
    "answer incomplete": ["You only answered half my question, I also asked whether the {item} comes in white.", "That doesn't tell me how to fix it, which screws do I need?"],
    "fix did not work": ["The tracking you sent still hasn't moved since last week and the package isn't here.", "Your email says in transit but the carrier says it was returned to sender.",
                         "I followed the steps and the reset link still doesn't work."],
    "solved before confirmed": ["I haven't even had a chance to try that yet, why was my ticket closed?", "I didn't say it was fixed, please don't close this until the replacement arrives.",
                                "Why did you mark this as solved? I'm still waiting to hear back."],
    "waiting on another team": ["Still waiting for the billing team to confirm the refund, nobody has replied.", "The warehouse never called me back about the replacement."],
    "new question": ["One more question: do you also sell matching chairs?", "Also, can I change the delivery address on my other order?"],
    "policy dispute": ["I don't agree that a restocking fee applies, the item was never used.", "Your policy says 30 days and it's day 29, please honour the return."],
}
RO_REASON_CAUSES = {"order_status": ["fix did not work", "answer incomplete", "new question"], "returns": ["policy dispute", "new question", "answer incomplete"],
                    "billing_refund": ["waiting on another team", "policy dispute", "answer incomplete"], "damaged_item": ["waiting on another team", "fix did not work"],
                    "account_login": ["fix did not work", "answer incomplete"], "product_question": ["new question", "answer incomplete"]}
RO_COURTESY = ["Thanks so much!", "Thank you, all sorted.", "Great, thanks!", "Perfect, thank you!", "Thanks for your help"]


def build_ro(w):
    rng, out = w.rng, w.out / "reopen-rate-analysis"
    cur0, cur1 = date(2026, 9, 21), date(2026, 10, 18)
    prev0, prev1 = date(2026, 8, 24), date(2026, 9, 20)
    agents = ["Ana R.", "Ben T.", "Chloe M.", "Dev P.", "Eli S.", "Farah K."]
    custs = w.customers[100:1500]
    tickets, hist, n = [], [], 64000
    meta = {}
    for d in w.days(prev0, cur1):
        for _ in range(rng.randint(20, 26) if d.weekday() < 5 else rng.randint(10, 14)):
            n += 1
            tid = str(n)
            reason, _, base = rng.choices(RO_REASON, weights=[x[1] for x in RO_REASON])[0]
            agent = "Farah K." if reason == "billing_refund" and rng.random() < 0.6 else rng.choice([a for a in agents if a != "Farah K."] + (["Farah K."] if reason == "billing_refund" else []))
            solved = datetime(d.year, d.month, d.day) + timedelta(minutes=rng.randint(7 * 60, 20 * 60))
            created = solved - timedelta(hours=rng.uniform(1, 72))
            macros = []
            if rng.random() < 0.65:
                macros.append(RO_MACRO[reason])
            if rng.random() < 0.15:
                macros.append("m_001")
            p, cause, hrs = base, None, rng.uniform(4, 150)
            if "m_207" in macros and solved >= datetime(2026, 9, 24, 12):
                p = 0.36
                cause, hrs = "fix did not work", rng.uniform(26, 120)
            if agent == "Dev P." and rng.random() < 0.2:
                p = 1.0
                cause, hrs = "solved before confirmed", rng.uniform(1, 20)
            cust = rng.choice(custs)
            row = {"ticket_id": tid, "created_at": iso(created), "first_solved_at": iso(solved), "channel": rng.choice(["email", "email", "web", "chat"]),
                   "contact_reason": reason, "solving_agent": agent, "team": "Billing" if reason == "billing_refund" else "Support",
                   "macros_applied": ";".join(macros), "requester_id": cust["id"], "first_customer_message_after_solve": ""}
            hist.append({"ticket_id": tid, "changed_at": iso(created + timedelta(minutes=rng.randint(3, 40))), "old_status": "new", "new_status": "open", "changed_by": agent})
            hist.append({"ticket_id": tid, "changed_at": iso(solved), "old_status": "open", "new_status": "solved", "changed_by": agent})
            kind = None
            r = rng.random()
            if r < p:
                kind = "real"
                cause = cause or rng.choice(RO_REASON_CAUSES[reason])
            elif r < p + 0.03:
                kind = "courtesy"
            elif r < p + 0.04:
                kind = "late"
            elif r < p + 0.048:
                kind = "misclick"
            elif r < p + 0.055:
                kind = "automation"
            if kind:
                if kind == "real":
                    at, by, text = solved + timedelta(hours=hrs), "customer reply", rng.choice(RO_CAUSE_TEXT[cause]).format(item=rng.choice(ITEMS))
                elif kind == "courtesy":
                    at, by, text = solved + timedelta(hours=rng.uniform(0.2, 30)), "customer reply", rng.choice(RO_COURTESY)
                elif kind == "late":
                    at, by, text = solved + timedelta(days=rng.uniform(8, 13)), "customer reply", "Hi again, the same problem is back. Can you help?"
                elif kind == "misclick":
                    at, by, text = solved + timedelta(minutes=rng.randint(1, 6)), agent, ""
                else:
                    at, by, text = solved + timedelta(hours=rng.uniform(24, 100)), "automation", ""
                hist.append({"ticket_id": tid, "changed_at": iso(at), "old_status": "solved", "new_status": "open", "changed_by": by})
                hist.append({"ticket_id": tid, "changed_at": iso(at + timedelta(minutes=rng.randint(4, 300))), "old_status": "open", "new_status": "solved", "changed_by": agent if kind != "courtesy" else "automation"})
                row["first_customer_message_after_solve"] = text
                if kind == "courtesy" and rng.random() < 0.0:
                    pass
            tickets.append(row)
            meta[tid] = {"kind": kind, "cause": cause, "solved": solved, "reason": reason, "cust": cust}
    # hidden reopens: new ticket from the same requester on the same reason within 7 days
    hidden = []
    cur_tickets = [t for t in tickets if cur0 <= P(t["first_solved_at"]).date() <= cur1 and not meta[t["ticket_id"]]["kind"]]
    for t in rng.sample(cur_tickets, 12):
        n += 1
        solved = P(t["first_solved_at"])
        created = solved + timedelta(days=rng.uniform(0.5, 6))
        s2 = created + timedelta(hours=rng.uniform(2, 30))
        if s2.date() > cur1:
            s2 = datetime(cur1.year, cur1.month, cur1.day, 19)
            if created >= s2:
                created = s2 - timedelta(hours=1)
        tid = str(n)
        tickets.append({"ticket_id": tid, "created_at": iso(created), "first_solved_at": iso(s2), "channel": t["channel"], "contact_reason": t["contact_reason"],
                        "solving_agent": rng.choice(agents), "team": t["team"], "macros_applied": "", "requester_id": t["requester_id"], "first_customer_message_after_solve": ""})
        hist.append({"ticket_id": tid, "changed_at": iso(created + timedelta(minutes=10)), "old_status": "new", "new_status": "open", "changed_by": tickets[-1]["solving_agent"]})
        hist.append({"ticket_id": tid, "changed_at": iso(s2), "old_status": "open", "new_status": "solved", "changed_by": tickets[-1]["solving_agent"]})
        meta[tid] = {"kind": None, "cause": None, "solved": s2, "reason": t["contact_reason"], "cust": None}
        hidden.append((t["ticket_id"], tid))
    tickets.sort(key=lambda r: r["first_solved_at"])
    hist.sort(key=lambda r: (r["changed_at"], r["ticket_id"]))
    w.write_csv("solved_tickets.csv", tickets, list(tickets[0]), out=out)
    w.write_csv("status_history.csv", hist, list(hist[0]), out=out)
    macros = [{"macro_id": "m_001", "name": "Anything else? sign-off", "last_edited": "2026-03-02"},
              {"macro_id": "m_120", "name": "Password reset steps", "last_edited": "2026-05-14"},
              {"macro_id": "m_130", "name": "Product details and dimensions", "last_edited": "2026-04-30"},
              {"macro_id": "m_207", "name": "Tracking update: in transit", "last_edited": "2026-09-24"},
              {"macro_id": "m_311", "name": "Return label sent", "last_edited": "2026-06-11"},
              {"macro_id": "m_402", "name": "Refund processed", "last_edited": "2026-07-19"},
              {"macro_id": "m_515", "name": "Replacement on the way", "last_edited": "2026-02-08"}]
    w.write_csv("macros.csv", macros, list(macros[0]), out=out)
    w.write_text(out / "helpdesk_totals.json", json.dumps({"solved_2026-09-21_to_2026-10-18": sum(cur0 <= P(t["first_solved_at"]).date() <= cur1 for t in tickets),
                                                             "solved_2026-08-24_to_2026-09-20": sum(prev0 <= P(t["first_solved_at"]).date() <= prev1 for t in tickets),
                                                             "note": "Help desk report: tickets first solved in each window, America/Phoenix"}, indent=2) + "\n")

    # ---- key by the skill's rules
    hb = defaultdict(list)
    for h in hist:
        hb[h["ticket_id"]].append(h)

    def classify(t):
        solved = P(t["first_solved_at"])
        res = None
        for h in sorted(hb[t["ticket_id"]], key=lambda h: h["changed_at"]):
            if h["old_status"] == "solved" and h["new_status"] == "open":
                at = P(h["changed_at"])
                if at - solved > timedelta(days=7):
                    continue
                if h["changed_by"] == "automation":
                    res = res or "automation"
                    continue
                if h["changed_by"] != "customer reply":
                    if at - solved <= timedelta(minutes=10):
                        res = res or "misclick"
                        continue
                    return "real", at
                txt = t["first_customer_message_after_solve"]
                if txt in RO_COURTESY:
                    return "courtesy", at
                return "real", at
        return res, None

    def stats(a, b):
        ts_ = [t for t in tickets if a <= P(t["first_solved_at"]).date() <= b]
        cl = {t["ticket_id"]: classify(t) for t in ts_}
        real = [t for t in ts_ if cl[t["ticket_id"]][0] == "real"]
        hrs = [(cl[t["ticket_id"]][1] - P(t["first_solved_at"])).total_seconds() / 3600 for t in real]
        return ts_, cl, real, hrs

    ts_, cl, real, hrs = stats(cur0, cur1)
    pts, pcl, preal, _ = stats(prev0, prev1)
    rate = len(real) / len(ts_)
    prate = len(preal) / len(pts)
    is_real = lambda t: cl[t["ticket_id"]][0] == "real"

    def groups(fn, data, cl_):
        g = defaultdict(lambda: [0, 0])
        for t in data:
            for v in fn(t):
                g[v][0] += 1
                g[v][1] += cl_[t["ticket_id"]][0] == "real"
        return g

    out_groups = {}
    for dim, fn in [("contact_reason", lambda t: [t["contact_reason"]]), ("macro", lambda t: [m for m in t["macros_applied"].split(";") if m]),
                    ("channel", lambda t: [t["channel"]])]:
        g, pg = groups(fn, ts_, cl), groups(fn, pts, pcl)
        out_groups[dim] = {k: {"solved": v[0], "reopened": v[1], "rate": round(v[1] / v[0], 3), "prev_rate": round(pg[k][1] / pg[k][0], 3) if pg.get(k) and pg[k][0] else None,
                               "high": v[0] >= 30 and v[1] >= 5 and v[1] / v[0] >= 1.5 * rate, "low_sample": v[0] < 30} for k, v in sorted(g.items())}
    reason_rate = {k: v["rate"] for k, v in out_groups["contact_reason"].items()}
    ag = {}
    for a in agents:
        mine = [t for t in ts_ if t["solving_agent"] == a]
        exp = sum(reason_rate[t["contact_reason"]] for t in mine)
        act = sum(is_real(t) for t in mine)
        ag[a] = {"solved": len(mine), "reopened": act, "rate": round(act / len(mine), 3), "expected": round(exp, 1), "actual_over_expected": round(act / exp, 2),
                 "high": len(mine) >= 30 and act >= 5 and act / exp >= 1.5}
    hidden_cur = 0
    by_req = defaultdict(list)
    for t in tickets:
        by_req[(t["requester_id"], t["contact_reason"])].append(t)
    for t in ts_:
        s = P(t["first_solved_at"])
        if any(o is not t and timedelta(0) < P(o["created_at"]) - s <= timedelta(days=7) for o in by_req[(t["requester_id"], t["contact_reason"])]):
            hidden_cur += 1
    causes = Counter(meta[t["ticket_id"]]["cause"] for t in real)
    m207 = [t for t in real if "m_207" in t["macros_applied"]]
    dev = [t for t in real if t["solving_agent"] == "Dev P."]
    return {"window": [cur0.isoformat(), cur1.isoformat()], "previous_window": [prev0.isoformat(), prev1.isoformat()],
            "solved": len(ts_), "reopened": len(real), "rate": round(rate, 4), "previous_solved": len(pts), "previous_reopened": len(preal), "previous_rate": round(prate, 4),
            "courtesy": sum(1 for v in cl.values() if v[0] == "courtesy"), "excluded_misclick": sum(1 for v in cl.values() if v[0] == "misclick"),
            "excluded_automation": sum(1 for v in cl.values() if v[0] == "automation"),
            "late_reopens_after_7_days": sum(1 for t in ts_ if meta[t["ticket_id"]]["kind"] == "late"),
            "hidden_reopens": hidden_cur, "median_hours_to_reopen": med(hrs), "groups": out_groups, "agents": ag,
            "designed_causes_in_window": dict(causes),
            "m207_reopens_share_within_24h": round(sum(1 for t in m207 if (cl[t["ticket_id"]][1] - P(t["first_solved_at"])) <= timedelta(hours=24)) / len(m207), 2) if m207 else None,
            "dev_reopens_share_within_24h": round(sum(1 for t in dev if (cl[t["ticket_id"]][1] - P(t["first_solved_at"])) <= timedelta(hours=24)) / len(dev), 2) if dev else None}


# ====================================================================== escalation-path-audit

EP = {
    "address_change": {"n": 40, "first": ["My order shipped but I moved last week. Can you send it to my new address instead?", "I need to change the delivery address, the parcel is already with the carrier.",
                                           "Wrong address on my order, it shipped yesterday. Can it be redirected?"]},
    "refund_request": {"n": 35, "first": ["The sofa arrived with a torn cushion and I want a full refund.", "I returned the dining set two weeks ago and still have no refund.",
                                           "Please refund my order, the rug is nothing like the photos."]},
    "account_access": {"n": 22, "first": ["I have two accounts with different emails and my order history is split. Can you merge them?",
                                           "My late husband's account has our order history, can it be moved to my name?", "I set up a second account by mistake and my Design+ membership is on the wrong one."]},
    "app_bug": {"n": 30, "first": ["The app crashes every time I open my wishlist.", "Checkout on the website shows error 500 when I pay with PayPal.",
                                    "The size filter on the rugs page shows sizes that aren't in stock.", "The AR view in the app shows the sofa twice its real size."]},
    "damaged_item": {"n": 14, "first": ["The marble top arrived cracked in two places.", "Our bed frame arrived with a split slat and missing bolts."]},
}


def build_ep(w):
    rng, out = w.rng, w.out / "escalation-path-audit"
    custs = w.customers[400:1600]
    tickets, msgs, hist, notes, n = [], [], [], [], 77000
    info = {}
    order_days = list(w.days(date(2026, 9, 28), date(2026, 10, 23)))
    order_days = [d for d in order_days if d.weekday() < 5]
    eng_n = 900
    for reason, spec in EP.items():
        for i in range(spec["n"]):
            n += 1
            tid = str(n)
            cust = rng.choice(custs)
            first = cust["name"].split()[0]
            d = rng.choice(order_days)
            created = datetime(d.year, d.month, d.day, rng.randint(8, 15), rng.randint(0, 59))
            prio = "high" if reason in ("address_change", "damaged_item") and rng.random() < 0.4 else "normal"
            o = w.order_no()
            # classification plan
            kind = "necessary"
            amount = None
            if reason == "address_change":
                kind = "avoidable" if i < 26 else ("bounce" if i < 34 else "necessary")
            elif reason == "refund_request":
                amount = rng.randint(45, 160) if i < 6 else rng.randint(240, 1400)
                kind = "avoidable" if i < 6 else "necessary"
            elif reason == "app_bug":
                res = "works as designed" if i < 9 else "not a bug" if i < 13 else "fixed"
                kind = "eng_" + res
            elif reason == "damaged_item":
                kind = "avoidable" if i < 7 else "necessary"
            steps_missing = rng.random() < (0.55 if reason in ("address_change", "app_bug") else 0.35)
            urgency_missing = rng.random() < 0.2
            evidence_missing = reason == "app_bug" and rng.random() < 0.3
            t1_agent = rng.choice(["Ana R.", "Chloe M.", "Gus L.", "Jo B."])
            t2_agent = rng.choice(["Dev P.", "Max H."])
            seq = [0]

            def msg(at, author, team, body):
                seq[0] += 1
                msgs.append({"ticket_id": tid, "seq": seq[0], "created_at": iso(at), "author_type": author, "author_team": team, "body": body})

            hist.append({"ticket_id": tid, "moved_at": iso(created + timedelta(seconds=30)), "from_team": "", "to_team": "Tier 1", "moved_by": "trigger: default routing"})
            msg(created, "customer", "", f"{rng.choice(spec['first'])} Order {o}.")
            t1_reply = bh_add(created, rng.uniform(0.3, 2))
            msg(t1_reply, "agent", "Tier 1", f"Hi {first}, thanks for the details. I'm passing this to a specialist who can help and will keep you posted.")
            esc = bh_add(t1_reply, rng.uniform(0.2, 3))
            goal = {"address_change": "Customer wants the parcel redirected to a new address.", "refund_request": f"Customer wants a refund of ${amount}." if amount else "",
                    "account_access": "Customer wants two accounts merged so order history and membership sit on one login.",
                    "app_bug": "Customer can't complete the task in the app or site because of the error below.",
                    "damaged_item": "Customer wants a replacement for the damaged item."}[reason]
            steps = {"address_change": "I checked tracking (in transit) and the customer already called the carrier, who said the shipper has to request it.",
                     "refund_request": "I confirmed the return was received at the warehouse and checked the order total.",
                     "account_access": "I verified both emails belong to the customer with a code sent to each.",
                     "app_bug": "Customer reinstalled the app and tried another device; same result. I reproduced it on our test phone.",
                     "damaged_item": "I asked for photos and the customer sent them."}[reason]
            ctx = f"Order {o}, {'Design+' if rng.random() < 0.3 else 'standard'} customer."
            evidence = {"address_change": "Tracking screenshot attached.", "refund_request": "Return receipt attached.", "account_access": "Both account IDs are in the side panel.",
                        "app_bug": "Error screenshot and app version 5.2.1 attached.", "damaged_item": "Damage photos attached."}[reason]
            urg = {"address_change": "Delivery attempt is tomorrow, so this is time-sensitive.", "refund_request": "Customer has asked twice already.",
                   "account_access": "No deadline.", "app_bug": "Customer is trying to order before the sale ends Friday.", "damaged_item": "Customer has guests this weekend."}[reason]
            parts = [goal] + ([] if steps_missing else [steps]) + [ctx] + ([] if evidence_missing else [evidence]) + ([] if urgency_missing else [urg])
            to_team = "Engineering" if kind.startswith("eng_") and i % 5 == 0 else "Tier 2"
            note = " ".join(p for p in parts if p)
            notes_row = {"ticket_id": tid, "written_at": iso(esc), "from_team": "Tier 1", "to_team": to_team, "note": note,
                         "engineering_issue": "", "engineering_created_at": "", "engineering_closed_at": "", "engineering_resolution": ""}
            msg(esc, "internal note", "Tier 1", f"Escalating to {to_team}. {note}")
            hist.append({"ticket_id": tid, "moved_at": iso(esc + timedelta(minutes=1)), "from_team": "Tier 1", "to_team": to_team, "moved_by": t1_agent})
            arrive = esc + timedelta(minutes=1)
            first_action = bh_add(arrive, rng.uniform(0.3, 2.5))
            asked = False
            cur_team = to_team
            if steps_missing and to_team == "Tier 2":
                asked = True
                msg(first_action, "internal note", "Tier 2", f"@{t1_agent} what has already been tried here? Nothing in the handover about it.")
                back = bh_add(first_action, rng.uniform(1.5, 5))
                msg(back, "internal note", "Tier 1", steps)
                first_action_work = bh_add(back, rng.uniform(0.3, 1.5))
            else:
                first_action_work = first_action
            path = ["Tier 1", to_team]
            solved = None
            eng = {}
            if to_team == "Tier 2":
                if kind == "avoidable" and reason == "address_change":
                    msg(first_action_work, "internal note", "Tier 2", "Used the 'Address change after dispatch' macro and submitted the carrier redirect request. Done in 5 minutes.")
                    solved = bh_add(first_action_work, rng.uniform(0.2, 1.0))
                    msg(solved, "agent", "Tier 2", f"Hi {first}, the carrier has your new address and will deliver there. You'll get an updated tracking email.")
                elif kind == "bounce":
                    msg(first_action_work, "internal note", "Tier 2", "Sending back to Tier 1: carrier redirects are on the 'Address change after dispatch' macro, which Tier 1 has.")
                    bk = first_action_work + timedelta(minutes=2)
                    hist.append({"ticket_id": tid, "moved_at": iso(bk), "from_team": "Tier 2", "to_team": "Tier 1", "moved_by": t2_agent})
                    path.append("Tier 1")
                    cur_team = "Tier 1"
                    solved = bh_add(bk, rng.uniform(1, 4))
                    msg(solved, "agent", "Tier 1", f"Hi {first}, I've asked the carrier to deliver to your new address. You'll get an updated tracking email.")
                elif reason == "address_change":
                    msg(first_action_work, "internal note", "Tier 2", "Carrier rejected the redirect. Cancelled the shipment and created a reship to the new address with an order override.")
                    solved = bh_add(first_action_work, rng.uniform(1, 3))
                    msg(solved, "agent", "Tier 2", f"Hi {first}, the carrier couldn't redirect the parcel, so we've sent a new one to your new address.")
                elif reason == "refund_request":
                    if kind == "avoidable":
                        msg(first_action_work, "internal note", "Tier 2", f"Refund of ${amount} is within Tier 1's $200 refund limit. Issued it with the 'Refund processed' macro.")
                    else:
                        msg(first_action_work, "internal note", "Tier 2", f"Approved refund of ${amount} (over the $200 Tier 1 limit) and issued it.")
                    solved = bh_add(first_action_work, rng.uniform(0.5, 3))
                    msg(solved, "agent", "Tier 2", f"Hi {first}, your refund of ${amount} is on its way and should reach your card in 5 to 7 business days.")
                elif reason == "account_access":
                    msg(first_action_work, "internal note", "Tier 2", "Merged the two accounts with the admin account tool and moved the Design+ membership.")
                    solved = bh_add(first_action_work, rng.uniform(1, 6))
                    msg(solved, "agent", "Tier 2", f"Hi {first}, your accounts are merged. Sign in with your main email to see everything.")
                elif reason == "damaged_item":
                    if kind == "avoidable":
                        msg(first_action_work, "internal note", "Tier 2", "Sent a free replacement with the 'Replacement on the way' macro, same as the help center damage article.")
                    else:
                        msg(first_action_work, "internal note", "Tier 2", "Arranged a freight carrier pickup and a custom replacement order, which needs the freight booking tool.")
                    solved = bh_add(first_action_work, rng.uniform(1, 5))
                    msg(solved, "agent", "Tier 2", f"Hi {first}, a replacement is on its way and you'll get tracking shortly.")
                else:  # app bug via tier 2
                    msg(first_action_work, "internal note", "Tier 2", "Reproduced. Sending to Engineering with the steps.")
                    me = first_action_work + timedelta(minutes=5)
                    hist.append({"ticket_id": tid, "moved_at": iso(me), "from_team": "Tier 2", "to_team": "Engineering", "moved_by": t2_agent})
                    path.append("Engineering")
                    cur_team = "Engineering"
            if cur_team == "Engineering":
                eng_n += 1
                ec = P(hist[-1]["moved_at"]) + timedelta(minutes=10)
                res = kind[4:]
                eclose = bh_add(ec, rng.uniform(4, 40))
                eng = {"engineering_issue": f"ENG-{eng_n}", "engineering_created_at": iso(ec), "engineering_closed_at": iso(eclose), "engineering_resolution": res}
                if res == "fixed":
                    msg(eclose, "agent", "Engineering", f"Hi {first}, we found and fixed the problem. Please update the app or refresh the page and try again.")
                else:
                    msg(eclose, "agent", "Engineering", f"Hi {first}, we looked into this and the behaviour is expected: {'the AR view scales to your camera distance' if 'AR' in note else 'that page shows sizes available to order, including made-to-order sizes'}.")
                solved = eclose + timedelta(minutes=5)
            notes_row.update(eng)
            notes.append(notes_row)
            status = "solved"
            if solved > datetime(2026, 10, 26, 0, 0):
                status, solved = "open", None
            tickets.append({"ticket_id": tid, "created_at": iso(created), "channel": rng.choice(["email", "web", "chat"]), "priority": prio, "contact_reason": reason,
                            "status": status, "solved_at": iso(solved) if solved else "", "requester_name": cust["name"]})
            info[tid] = {"reason": reason, "kind": kind, "steps_missing": steps_missing, "urgency_missing": urgency_missing, "evidence_missing": evidence_missing,
                         "asked": asked, "path": path, "to_team": to_team}
    tickets.sort(key=lambda r: r["created_at"])
    msgs.sort(key=lambda r: (r["ticket_id"], r["seq"]))
    hist.sort(key=lambda r: (r["moved_at"], r["ticket_id"]))
    w.write_csv("escalated_tickets.csv", tickets, list(tickets[0]), out=out)
    w.write_csv("ticket_messages.csv", msgs, list(msgs[0]), out=out)
    w.write_csv("team_history.csv", hist, list(hist[0]), out=out)
    w.write_csv("handover_notes.csv", notes, list(notes[0]), out=out)
    w.write_text(out / "tier_map.md", """# Support tiers and escalation criteria

Business hours for every tier: Monday to Friday, 08:00 to 18:00 America/Phoenix.

| Team | Tier |
|---|---|
| Tier 1 | tier 1 |
| Tier 2 | tier 2 |
| Engineering | engineering |

## What Tier 1 can do without escalating
- Refunds up to $200, with the 'Refund processed' macro.
- Store credit up to $50.
- Address changes before dispatch, and carrier redirect requests after dispatch with the 'Address change after dispatch' macro.
- Free replacements for damaged items under $300 with the 'Replacement on the way' macro (see help center article 'Reporting damaged items').
- Password resets and resending tracking.

## Escalate to Tier 2 when
- A refund is over $200, or a refund is disputed.
- Accounts need merging, or an account changes owner (needs the admin account tool).
- A carrier redirect is rejected and the order has to be cancelled and reshipped (needs an order override).
- A damaged item needs freight pickup or a custom replacement order.

## Escalate to Engineering when
- A defect in the website or app is reproduced by support, with steps, and blocks the customer.
- Not for questions about how a feature is meant to work: check the help center first.

## Every handover note must include
1. The customer's goal
2. Steps already tried
3. Order or account context
4. Error or evidence (screenshot, error text, photos)
5. Urgency
""")

    # ---- key
    hb = defaultdict(list)
    for h in hist:
        hb[h["ticket_id"]].append(h)
    tier = {"Tier 1": "tier 1", "Tier 2": "tier 2", "Engineering": "engineering"}
    paths = defaultdict(list)
    t2_hours = {}
    for t in tickets:
        hs = sorted(hb[t["ticket_id"]], key=lambda h: h["moved_at"])
        end = P(t["solved_at"]) if t["solved_at"] else datetime(2026, 10, 26, 0, 0)
        seg = []
        for j, h in enumerate(hs):
            st = P(h["moved_at"])
            en = P(hs[j + 1]["moved_at"]) if j + 1 < len(hs) else end
            seg.append((h["to_team"], bh_between(st, en)))
        p = " to ".join(tier[s[0]] for s in seg)
        total = sum(s[1] for s in seg)
        bounce = any(tier[hs[j]["to_team"]] == "tier 1" and hs[j]["from_team"] in ("Tier 2", "Engineering") for j in range(len(hs)))
        paths[p].append((total, bounce))
        t2_hours[t["ticket_id"]] = sum(s[1] for s in seg if s[0] == "Tier 2")
    path_table = {p: {"tickets": len(v), "median_total_bh": med([x[0] for x in v]), "p90_total_bh": p90([x[0] for x in v]), "bounce_backs": sum(x[1] for x in v)} for p, v in paths.items()}
    by_reason = {}
    for reason in EP:
        ids = [t for t, v in info.items() if v["reason"] == reason]
        kinds = Counter(info[t]["kind"] for t in ids)
        avoid = kinds["avoidable"] + kinds["bounce"]
        eng_loose = kinds["eng_works as designed"] + kinds["eng_not a bug"]
        by_reason[reason] = {"escalations": len(ids), "avoidable_incl_bounced": avoid, "avoidable_tier2_solved": kinds["avoidable"], "bounced_back": kinds["bounce"],
                             "necessary": kinds["necessary"] + kinds["eng_fixed"], "eng_not_bug_or_as_designed": eng_loose,
                             "incomplete_handovers": sum(1 for t in ids if info[t]["steps_missing"] or info[t]["urgency_missing"] or info[t]["evidence_missing"]),
                             "median_tier2_bh": med([t2_hours[t] for t in ids if t2_hours[t] > 0]),
                             "expected_verdict": ("low sample" if len(ids) < 20 else "train tier 1" if avoid / len(ids) >= 0.3 else
                                                  "tighten criteria" if reason == "app_bug" else "keep")}
    t2_ids = [t for t, v in info.items() if "Tier 2" in v["path"]]
    miss = {}
    for item, fld in [("steps already tried", "steps_missing"), ("urgency", "urgency_missing"), ("error or evidence", "evidence_missing")]:
        m_ = [t2_hours[t] for t in t2_ids if info[t][fld]]
        c_ = [t2_hours[t] for t in t2_ids if not info[t][fld]]
        miss[item] = {"escalations_missing": sum(1 for v in info.values() if v[fld]), "share": round(sum(1 for v in info.values() if v[fld]) / len(info), 3),
                      "median_t2_missing": med(m_), "median_t2_present": med(c_),
                      "extra_median_t2_hours": round(statistics.median(m_) - statistics.median(c_), 2) if len(m_) >= 20 and len(c_) >= 20 else None}
    total = len(info)
    avoid_all = sum(v["avoidable_incl_bounced"] for v in by_reason.values())
    return {"window": ["2026-09-28", "2026-10-25"], "escalated_tickets": total, "team_history_rows": len(hist),
            "reaching_tier2_or_eng": len({h["ticket_id"] for h in hist if h["to_team"] in ("Tier 2", "Engineering")}),
            "paths": path_table, "by_reason": by_reason, "missing_items": miss,
            "avoidable_total_incl_bounced": avoid_all, "avoidable_share": round(avoid_all / total, 3),
            "incomplete_handovers": sum(1 for v in info.values() if v["steps_missing"] or v["urgency_missing"] or v["evidence_missing"]),
            "tier2_first_action_asked_info": sum(1 for v in info.values() if v["asked"]),
            "engineering_escalations": sum(1 for v in info.values() if "Engineering" in v["path"]),
            "bounce_back_tickets": sum(1 for v in info.values() if v["kind"] == "bounce")}


def build(world):
    return {
        "auto-triage-rules-builder": build_atr(world),
        "routing-rules-audit": build_rr(world),
        "sla-breach-risk": build_sla(world),
        "backlog-burndown": build_bb(world),
        "shift-handoff": build_sh(world),
        "reopen-rate-analysis": build_ro(world),
        "escalation-path-audit": build_ep(world),
    }
