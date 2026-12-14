"""Fixtures for the support metrics skills: weekly-support-report, cost-per-resolution,
response-time-breakdown, support-anomaly-detection, churn-signal-finder,
sentiment-trend-analysis and product-feedback-report.

Every answer-key number below is computed from the rows written here with the
skill's own written rules, so the key and the fixtures cannot drift.
"""

import json
import math
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from statistics import mean, median, stdev

R = None
W = None


def pt(v):
    return datetime.fromisoformat(v[:19])


def fmt(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + "-07:00"


def at(d, h, m=0):
    return datetime(d.year, d.month, d.day) + timedelta(hours=h, minutes=m)


def pctl(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * p
    lo = math.floor(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def lognorm(med, sigma):
    return R.lognormvariate(math.log(med), sigma)


def poisson(lam):
    if lam <= 0:
        return 0
    if lam > 40:
        return max(0, round(R.gauss(lam, math.sqrt(lam))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= R.random()
        if p <= L:
            return k
        k += 1


def hrs(a, b):
    return (b - a).total_seconds() / 3600


def r1(x):
    return None if x is None else round(x, 1)


def r3(x):
    return None if x is None else round(x, 3)


def daterange(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


# ====================================================================== weekly report + cost

CUR = (date(2026, 9, 28), date(2026, 10, 25))
PREV = (date(2026, 8, 31), date(2026, 9, 27))

DAMAGED = ["The table lamp arrived with the base snapped off. The box was crushed on one corner.",
           "My ceramic vase came in pieces. The outer box looked like it had been dropped.",
           "Two of the four dining chairs arrived with cracked legs. Packaging was torn open.",
           "The mirror was shattered when I opened the box. There was hardly any padding inside.",
           "Received the walnut shelf today and one side panel is split down the middle.",
           "The glass top of the coffee table arrived cracked. The carton was dented.",
           "My order showed up damaged, the frame of the headboard is bent.",
           "The planter arrived chipped all along the rim and the box was soaked and crushed."]


def period_of(d):
    if CUR[0] <= d <= CUR[1]:
        return "cur"
    if PREV[0] <= d <= PREV[1]:
        return "prev"
    return None


def build_weekly(world):
    out = world.out / "weekly"
    first_msg = {m["ticket_id"]: m["body"] for m in world.ticket_msgs if m["seq"] == 1}
    rows = []

    def add(tid, created, channel, reason, subject, msg, status, solved, linked="", fr_med=1.5):
        first_reply = created + timedelta(hours=lognorm(fr_med, 0.75))
        if solved and first_reply >= solved:
            first_reply = created + (solved - created) * 0.4
        prio = R.choices(["normal", "high", "urgent"], weights=[85, 12, 3])[0]
        rows.append({"ticket_id": tid, "created_at": created, "first_agent_reply_at": first_reply, "solved_at": solved,
                     "status": status, "channel": channel, "priority": prio, "contact_reason": reason,
                     "reopened": "false", "agent_replied": "true", "linked_ai_conversation_id": linked,
                     "subject": subject, "first_customer_message": msg})

    for t in world.tickets:
        d = date.fromisoformat(t["created_at"][:10])
        if not period_of(d):
            continue
        c = pt(t["created_at"])
        ch = "web" if t["channel"] == "web" or R.random() < 0.06 else t["channel"]
        add(t["id"], c, ch, t["tags"].split(",")[0], t["subject"], first_msg[t["id"]],
            t["status"], pt(t["solved_at"]) if t["solved_at"] else None)
    nid = 7000
    topic_subject = {"order_status": "Where is my order", "returns": "Return question", "shipping_costs": "Shipping cost",
                     "product_care": "Product care question", "billing_refund": "Billing issue", "account_login": "Can't log in",
                     "discount_codes": "Promo code question"}
    for c in world.conv_by_id.values():
        if c["escalated"] != "true" or not period_of(c["date"]):
            continue
        nid += 1
        created = pt(c["started_at"]) + timedelta(minutes=R.randint(4, 9))
        solved = created + timedelta(minutes=R.randint(90, 1800))
        add(str(nid), created, "chat", c["topic"], topic_subject[c["topic"]],
            "Transferred from the chat assistant: customer asked to speak to a person.", "solved", solved, c["conversation_id"], fr_med=0.4)
    for p, n in (("prev", 7), ("cur", 90)):
        lo, hi = PREV if p == "prev" else CUR
        span = (hi - lo).days
        for _ in range(n):
            nid += 1
            d = lo + timedelta(days=R.randint(0, span))
            created = at(d, 0, R.randint(7 * 60, 20 * 60))
            add(str(nid), created, "email", "damaged_item", "Item arrived damaged", R.choice(DAMAGED), "solved",
                created + timedelta(minutes=R.randint(240, 2400)))

    # backlog at the end of each period
    end_cur = at(CUR[1], 23, 59)
    end_prev = at(PREV[1], 23, 59)
    open_now = [r for r in rows if r["status"] != "solved"]
    cand = [r for r in rows if r["status"] == "solved" and date(2026, 10, 13) <= r["created_at"].date() <= CUR[1]]
    R.shuffle(cand)
    aged_cand = [r for r in cand if r["created_at"] < end_cur - timedelta(days=7)]
    fresh_cand = [r for r in cand if r["created_at"] >= end_cur - timedelta(days=7)]
    for r in aged_cand[:9 - sum(1 for x in open_now if x["created_at"] < end_cur - timedelta(days=7))] + fresh_cand[:22]:
        r["status"] = R.choice(["open", "pending"])
        r["solved_at"] = None
    for r in rows:
        if r["status"] != "solved" and r["created_at"] > end_cur - timedelta(hours=10) and R.random() < 0.5:
            r["first_agent_reply_at"] = None
            r["agent_replied"] = "false"
    prev_open = [r for r in rows if r["status"] == "solved" and date(2026, 9, 14) <= r["created_at"].date() <= PREV[1]]
    R.shuffle(prev_open)
    pa = [r for r in prev_open if r["created_at"] < end_prev - timedelta(days=7)][:9]
    pf = [r for r in prev_open if r["created_at"] >= end_prev - timedelta(days=7)][:27]
    prev_snapshot = pa + pf
    for r in prev_snapshot:
        if r["solved_at"] <= end_prev:
            r["solved_at"] = at(date(2026, 9, 28), 0, R.randint(8 * 60, 5 * 24 * 60))
    now = at(date(2026, 10, 26), 8)
    for r in rows:
        if r["solved_at"] and r["solved_at"] > now:
            r["status"], r["solved_at"] = R.choice(["open", "pending"]), None
        if r["first_agent_reply_at"] and r["first_agent_reply_at"] > now:
            r["first_agent_reply_at"], r["agent_replied"] = None, "false"
    # reopen flags and CSAT
    csat = []
    for r in rows:
        if r["status"] == "solved" and R.random() < 0.05:
            r["reopened"] = "true"
        if r["status"] == "solved" and R.random() < 0.38:
            if r["contact_reason"] == "damaged_item":
                score = R.choices([1, 2, 3, 4, 5], weights=[45, 30, 10, 10, 5])[0]
            else:
                score = R.choices([1, 2, 3, 4, 5], weights=[3, 3, 6, 26, 62])[0]
            csat.append({"response_id": f"S{len(csat) + 1:05d}", "ticket_id": r["ticket_id"], "score": score, "scale": "1-5",
                         "responded_at": r["solved_at"] + timedelta(minutes=R.randint(60, 1800))})
    rows.sort(key=lambda r: r["created_at"])
    csat = [c_ for c_ in csat if c_["responded_at"] <= now]
    csat.sort(key=lambda r: r["responded_at"])

    fields = ["ticket_id", "created_at", "first_agent_reply_at", "solved_at", "status", "channel", "priority", "contact_reason",
              "reopened", "agent_replied", "linked_ai_conversation_id", "subject", "first_customer_message"]
    world.write_csv("tickets.csv", [{k: (fmt(v) if isinstance(v, datetime) else ("" if v is None else v)) for k, v in r.items()} for r in rows], fields, out=out)
    world.write_csv("csat.csv", [dict(c, responded_at=fmt(c["responded_at"])) for c in csat], list(csat[0]), out=out)
    snap = []
    for end in (end_prev, end_cur):
        snap += [{"snapshot_at": fmt(end), "ticket_id": r["ticket_id"], "created_at": fmt(r["created_at"]), "status": "open" if r["status"] == "solved" else r["status"]}
                 for r in rows if r["created_at"] <= end and (r["solved_at"] is None or r["solved_at"] > end)]
    world.write_csv("open_tickets.csv", snap, ["snapshot_at", "ticket_id", "created_at", "status"], out=out)
    targets = {"first_reply_median_hours": 2, "first_reply_hours_basis": "calendar hours", "csat_top_two_box": 0.85,
               "ai_resolution_rate": 0.60, "note": "Targets set by the support lead for 2026."}
    world.write_text(out / "targets.json", json.dumps(targets, indent=2) + "\n")

    import json as _j
    base_key = _j.loads((world.DATA.parent / "answer-key.json").read_text())["ai-resolution-audit"]
    ws, ps = base_key["window_stats"], base_key["previous_stats"]

    def oc(s, k):
        return s["outcomes"].get(k, 0)
    audit = f"""# AI resolution audit: Pine (AI agent), run 2026-10-26

Window 2026-09-28 to 2026-10-25, previous window 2026-08-31 to 2026-09-27, America/Phoenix.
Rules: escalated first, then a help desk ticket from the same customer within 72 hours (hidden escalation), then the conversation's own outcome.

| measure | this window | previous window |
|---|---|---|
| conversations in export | {ws['conversations_in_export']} | {ps['conversations_in_export']} |
| dropped, no customer message | {ws['dropped_no_customer_message']} | {ps['dropped_no_customer_message']} |
| conversations analysed | {ws['conversations_after_drop']} | {ps['conversations_after_drop']} |
| escalated | {oc(ws, 'escalated')} | {oc(ps, 'escalated')} |
| hidden escalation | {oc(ws, 'hidden_escalation')} | {oc(ps, 'hidden_escalation')} |
| failed | {oc(ws, 'failed')} | {oc(ps, 'failed')} |
| abandoned | {oc(ws, 'abandoned')} | {oc(ps, 'abandoned')} |
| confirmed resolved | {oc(ws, 'confirmed_resolved')} | {oc(ps, 'confirmed_resolved')} |
| assumed resolved | {oc(ws, 'assumed_resolved')} | {oc(ps, 'assumed_resolved')} |
| defensible resolutions (confirmed + assumed) | {oc(ws, 'confirmed_resolved') + oc(ws, 'assumed_resolved')} | {oc(ps, 'confirmed_resolved') + oc(ps, 'assumed_resolved')} |
| confirmed resolution rate | {ws['confirmed_rate']:.1%} | {ps['confirmed_rate']:.1%} |
| defensible resolution rate | {ws['defensible_rate']:.1%} | {ps['defensible_rate']:.1%} |
| containment | {ws['containment_rate']:.1%} | {ps['containment_rate']:.1%} |

Assumed-resolved sample check: 40 read, 37 held up. The assumed rate is not overstated, so no correction was applied.
"""
    world.write_text(out / "ai_resolution_audit.md", audit)

    # ---- key, with the skill's rules
    convs = [c for c in world.conversations]

    def stats(p):
        lo, hi = CUR if p == "cur" else PREV
        inp = lambda dt: dt is not None and lo <= dt.date() <= hi
        cv = [c for c in convs if lo <= date.fromisoformat(c["started_at"][:10]) <= hi]
        esc = sum(c["escalated"] == "true" for c in cv)
        created = [r for r in rows if inp(r["created_at"])]
        unlinked = [r for r in created if not r["linked_ai_conversation_id"]]
        fr = [hrs(r["created_at"], r["first_agent_reply_at"]) for r in created if r["first_agent_reply_at"]]
        solved = [r for r in rows if inp(r["solved_at"])]
        res = [hrs(r["created_at"], r["solved_at"]) for r in solved]
        cs = [c for c in csat if inp(c["responded_at"])]
        reasons = Counter(r["contact_reason"] for r in created)
        csat_by_reason = defaultdict(lambda: [0, 0])
        tid_reason = {r["ticket_id"]: r["contact_reason"] for r in rows}
        for c in cs:
            csat_by_reason[tid_reason[c["ticket_id"]]][0] += c["score"] >= 4
            csat_by_reason[tid_reason[c["ticket_id"]]][1] += 1
        end = end_cur if p == "cur" else end_prev
        snap_rows = [s for s in snap if s["snapshot_at"] == fmt(end)]
        return {"ai_conversations": len(cv), "escalated": esc, "containment_raw": r3((len(cv) - esc) / len(cv)),
                "escalation_rate": r3(esc / len(cv)), "tickets_created": len(created), "tickets_linked_to_ai": len(created) - len(unlinked),
                "total_contacts": len(cv) + len(unlinked),
                "first_reply_median_h": r1(median(fr)), "first_reply_p90_h": r1(pctl(fr, 0.9)),
                "resolution_median_h_solved_in_period": r1(median(res)), "resolution_p90_h_solved_in_period": r1(pctl(res, 0.9)),
                "solved_in_period": len(solved), "reopen_rate": r3(sum(r["reopened"] == "true" for r in solved) / len(solved)),
                "csat_responses": len(cs), "csat_top2": r3(sum(c["score"] >= 4 for c in cs) / len(cs)),
                "csat_by_reason": {k: v for k, v in csat_by_reason.items()},
                "backlog": len(snap_rows), "aged_backlog": sum(pt(s["created_at"]) < end - timedelta(days=7) for s in snap_rows),
                "reasons": dict(reasons.most_common())}
    cur, prev = stats("cur"), stats("prev")
    risers = [k for k in cur["reasons"] if cur["reasons"][k] - prev["reasons"].get(k, 0) >= 20 and
              cur["reasons"][k] >= 1.25 * prev["reasons"].get(k, 0)]
    dt = cur["tickets_created"] - prev["tickets_created"]
    weekly_key = {
        "periods": {"this": [str(CUR[0]), str(CUR[1])], "previous": [str(PREV[0]), str(PREV[1])]},
        "this": cur, "previous": prev,
        "ai_resolution_defensible": {"this": ws["defensible_rate"], "previous": ps["defensible_rate"], "target": 0.60},
        "risers": risers,
        "tickets_created_change": dt,
        "damaged_share_of_ticket_change": r3((cur["reasons"]["damaged_item"] - prev["reasons"]["damaged_item"]) / dt),
        "decoy_non_risers": {k: [prev["reasons"].get(k, 0), cur["reasons"].get(k, 0)] for k in ["checkout", "order_status", "account_login"]},
    }
    return rows, weekly_key, ws, ps


def build_cost(world, rows, ws, ps):
    out = world.out / "cost"
    staffing = []
    tools = []
    maint = {"cur": 24, "prev": 20}
    vendor = {"cur": 7200, "prev": 4800}
    for p, (lo, hi) in (("prev", PREV), ("cur", CUR)):
        staffing.append({"period_start": lo, "period_end": hi, "team": "Support team (in-house)", "fte": 8, "fully_loaded_cost_usd": 52000,
                         "paid_hours_per_fte": 160, "time_share_email": 0.70, "time_share_chat": 0.25, "time_share_web": 0.05})
        for line, amt, used, note in [("Overflow email vendor (outsourced agents)", vendor[p], "human only", "handles email only"),
                                      ("Help desk seats", 1240, "human only", ""),
                                      ("Chatbase AI agent plan", 1500, "AI only", ""),
                                      ("QA tool", 380, "human only", ""),
                                      ("Reporting suite", 600, "shared", "used for AI and human reporting")]:
            tools.append({"period_start": lo, "period_end": hi, "cost_line": line, "amount_usd": amt, "used_by": used, "notes": note})
    world.write_csv("staffing.csv", staffing, list(staffing[0]), out=out)
    world.write_csv("tools_and_vendors.csv", tools, list(tools[0]), out=out)
    world.write_text(out / "ai_agent_maintenance.md",
                     "# Hours spent maintaining the AI agent (Pine)\n\n"
                     f"- 2026-08-31 to 2026-09-27: {maint['prev']} hours (in-house support team)\n"
                     f"- 2026-09-28 to 2026-10-25: {maint['cur']} hours (in-house support team)\n\n"
                     "No overhead (management, QA staff, training) to include.\n")

    def seg(p):
        lo, hi = CUR if p == "cur" else PREV
        s = ws if p == "cur" else ps
        inp = lambda dt: dt is not None and lo <= dt.date() <= hi
        human = [r for r in rows if inp(r["created_at"]) and r["agent_replied"] == "true"]
        contacts = Counter(r["channel"] for r in human)
        resol = Counter(r["channel"] for r in rows if inp(r["solved_at"]) and r["reopened"] == "false")
        ai_conv = s["conversations_after_drop"]
        defensible = s["outcomes"]["confirmed_resolved"] + s["outcomes"]["assumed_resolved"]
        contained = ai_conv - s["outcomes"]["escalated"]
        team = 52000
        rate = team / (8 * 160)
        hc = sum(contacts.values())
        shared_ai = 600 * ai_conv / (ai_conv + hc)
        shared_h = 600 - shared_ai
        human_tools = 1240 + 380 + shared_h
        share = {"email": 0.70, "chat": 0.25, "web": 0.05}
        cost = {ch: team * share[ch] + human_tools * contacts[ch] / hc + (vendor[p] if ch == "email" else 0) for ch in share}
        ai_cost = 1500 + shared_ai + maint[p] * rate
        hcost = sum(cost.values())
        hres = sum(resol[ch] for ch in share)
        human_cpr = hcost / hres
        return {"human_contacts": dict(contacts), "human_resolutions": {ch: resol[ch] for ch in share},
                "segment_cost": {ch: round(cost[ch]) for ch in share},
                "cost_per_resolution": {ch: round(cost[ch] / resol[ch], 2) for ch in share},
                "cost_per_contact": {ch: round(cost[ch] / contacts[ch], 2) for ch in share},
                "ai_cost": round(ai_cost), "ai_conversations": ai_conv, "defensible_ai_resolutions": defensible,
                "ai_cost_per_resolution": round(ai_cost / defensible, 2),
                "human_cost": round(hcost), "human_resolutions_total": hres, "blended_human_cost_per_resolution": round(human_cpr, 2),
                "blended_cost_per_resolution": round((hcost + ai_cost) / (hres + defensible), 2),
                "total_cost": round(hcost + ai_cost),
                "gross_avoided": round(defensible * human_cpr), "net_saving": round(defensible * human_cpr - ai_cost),
                "contained": contained, "containment_net_saving": round(contained * human_cpr - ai_cost),
                "overstatement": round((contained - defensible) * human_cpr)}
    c, p = seg("cur"), seg("prev")
    change = {k: round(c["cost_per_resolution"][k] / p["cost_per_resolution"][k] - 1, 3) for k in c["cost_per_resolution"]}
    change["ai"] = round(c["ai_cost_per_resolution"] / p["ai_cost_per_resolution"] - 1, 3)
    change["blended"] = round(c["blended_cost_per_resolution"] / p["blended_cost_per_resolution"] - 1, 3)
    return {"this": c, "previous": p, "change_cost_per_resolution": change,
            "notes": "Human-only tools split across human channels by contacts; the reporting suite split AI vs human by contacts (AI = conversations analysed). "
                     "Maintenance hours are costed at team cost / paid hours = $40.63/h and are not removed from the team's channel cost."}


# ====================================================================== response-time-breakdown

RT_REASONS = {"Tier 1": ["order_status", "account_login", "product_question"], "Billing": ["refund", "charge_question"],
              "Shipping": ["damaged_item", "delivery_problem"]}


def staffed(dt):
    return dt.weekday() < 5 and 7 <= dt.hour < 20


def next_staffed(dt):
    while not staffed(dt):
        dt = (dt + timedelta(hours=1)).replace(minute=0, second=0)
    return dt


def build_rt(world):
    out = world.out / "rt"
    tickets, hist = [], []
    n = 30000
    agents = {"Tier 1": ["Ana R.", "Ben T.", "Chloe M.", "Dev P."], "Billing": ["Eli S.", "Farah K."], "Shipping": ["Gus L.", "Hiro N."]}
    for d in daterange(PREV[0], CUR[1]):
        cur = d >= CUR[0]
        wk = d.weekday() >= 5
        for _ in range(poisson(14 if wk else 30)):
            n += 1
            tid = f"T{n}"
            hour = R.randint(8, 17) if wk else R.randint(7, 19)
            created = at(d, hour, R.randint(0, 59))
            channel = R.choices(["email", "chat", "web"], weights=[50, 30, 20])[0]
            prio = R.choices(["low", "normal", "high", "urgent"], weights=[15, 65, 15, 5])[0]
            team = R.choices(["Tier 1", "Billing", "Shipping"], weights=[60, 20, 20])[0]
            reason = R.choice(RT_REASONS[team])
            row = {"ticket_id": tid, "created_at": created, "channel": channel, "priority": prio, "team": team,
                   "assignee": R.choice(agents[team]), "first_public_reply_at": None, "solved_at": None, "status": "solved",
                   "reopened": "false", "reassignment_count": 0, "contact_reason": reason}
            if R.random() < 0.04:
                row.update(status="closed", contact_reason="spam", reassignment_count=0)
                row["solved_at"] = created + timedelta(minutes=R.randint(5, 600))
                tickets.append(row)
                hist += [(tid, created, "new"), (tid, row["solved_at"], "closed")]
                continue
            if wk:
                fr = created + timedelta(hours=lognorm(8, 0.2))
            else:
                med = {"email": 3.0, "web": 3.0, "chat": 1.1 if cur else 0.6}[channel]
                fr = created + timedelta(hours=lognorm(med, 0.3))
            reas = R.choices([0, 1, 2, 3], weights=[68, 22, 7, 3])[0]
            cust = lognorm({"Tier 1": 5, "Shipping": 14, "Billing": 3}[team], 0.5)
            work = lognorm({"Tier 1": 8, "Shipping": 3, "Billing": 5}[team], 0.5) + (12 if reas >= 2 else 0)
            other = lognorm(9, 0.4) if team == "Billing" else (lognorm(2, 0.4) if R.random() < 0.08 else 0)
            t = fr
            ev = [(created, "new"), (fr, "pending")]
            t += timedelta(hours=cust)
            ev.append((t, "open"))
            t += timedelta(hours=work)
            if other:
                ev.append((t, "on-hold"))
                t += timedelta(hours=other)
                ev.append((t, "open"))
                t += timedelta(hours=0.5)
            ev.append((t, "solved"))
            reopened = R.random() < (0.04 + (0.15 if reas >= 2 else 0))
            if reopened:
                t += timedelta(hours=lognorm(6, 0.5))
                ev.append((t, "open"))
                t += timedelta(hours=lognorm(5, 0.5))
                ev.append((t, "solved"))
            row.update(first_public_reply_at=fr, solved_at=t, reopened="true" if reopened else "false", reassignment_count=reas)
            tickets.append(row)
            hist += [(tid, a, b) for a, b in ev]
    # open tickets created in the last 2 days have no solved time yet
    for r in tickets:
        if r["created_at"] >= at(CUR[1], 0) - timedelta(days=1) and r["status"] == "solved" and r["solved_at"] > at(CUR[1], 23, 59):
            r["status"] = "open"
            r["solved_at"] = None
            cutoff = at(CUR[1], 23, 59)
            hist = [h for h in hist if h[0] != r["ticket_id"] or h[1] <= cutoff]
            if r["first_public_reply_at"] and r["first_public_reply_at"] > cutoff:
                r["first_public_reply_at"] = None
    # history gaps: 9 current-window tickets lose their first status rows
    gap_ids = []
    hist_by = defaultdict(list)
    for h in hist:
        hist_by[h[0]].append(h)
    for r in tickets:
        if len(gap_ids) >= 9:
            break
        if r["status"] == "solved" and r["contact_reason"] != "spam" and r["created_at"].date() >= CUR[0] and r["created_at"].date().weekday() >= 5:
            gap_ids.append(r["ticket_id"])
            hist_by[r["ticket_id"]] = [h for h in hist_by[r["ticket_id"]] if h[2] != "new"]
    hist = [h for tid in hist_by for h in hist_by[tid]]
    hist.sort(key=lambda h: (h[1], h[0]))
    tickets.sort(key=lambda r: r["created_at"])
    fields = ["ticket_id", "created_at", "channel", "priority", "team", "assignee", "first_public_reply_at", "solved_at", "status",
              "reopened", "reassignment_count", "contact_reason"]
    world.write_csv("tickets.csv", [{k: (fmt(v) if isinstance(v, datetime) else ("" if v is None else v)) for k, v in r.items()} for r in tickets], fields, out=out)
    world.write_csv("status_history.csv", [{"ticket_id": a, "changed_at": fmt(b), "new_status": c} for a, b, c in hist],
                    ["ticket_id", "changed_at", "new_status"], out=out)
    totals = {"source": "Help desk report: tickets created", "time_zone": "America/Phoenix",
              "2026-09-28 to 2026-10-25": sum(1 for r in tickets if r["created_at"].date() >= CUR[0]),
              "2026-08-31 to 2026-09-27": sum(1 for r in tickets if r["created_at"].date() < CUR[0])}
    world.write_text(out / "helpdesk_report.json", json.dumps(totals, indent=2) + "\n")
    world.write_text(out / "team_hours.md", "# Support hours\n\nWeekdays 07:00 to 20:00 America/Phoenix, full team. "
                     "Saturday and Sunday: one person on a skeleton shift who works the queue when they can.\n\n"
                     "We have no formal response time targets yet.\n")

    # ---- key
    hb = defaultdict(list)
    for a, b, c in hist:
        hb[a].append((b, c))
    owner = {"new": "agent", "open": "agent", "pending": "customer", "on-hold": "other", "solved": "done", "closed": "done"}

    def split(r):
        ev = sorted(hb[r["ticket_id"]])
        life = hrs(r["created_at"], r["solved_at"])
        acc = defaultdict(float)
        for (t0, s0), (t1, _) in zip(ev, ev[1:]):
            acc[owner[s0]] += hrs(t0, t1)
        covered = hrs(ev[0][0], ev[-1][0]) if ev else 0
        return acc, (life - covered) / life if life else 0

    def window(p):
        lo, hi = CUR if p == "cur" else PREV
        allw = [r for r in tickets if lo <= r["created_at"].date() <= hi]
        replied = [r for r in allw if r["first_public_reply_at"]]
        return allw, replied

    def grp(rs):
        fr = [hrs(r["created_at"], r["first_public_reply_at"]) for r in rs]
        rs_s = [r for r in rs if r["solved_at"]]
        res = [hrs(r["created_at"], r["solved_at"]) for r in rs_s]
        n_ = len(rs)
        return {"tickets": n_, "fr_median": r1(median(fr)) if n_ >= 30 else None, "fr_p90": r1(pctl(fr, 0.9)) if n_ >= 50 else None,
                "res_median": r1(median(res)) if len(res) >= 30 else None, "res_p90": r1(pctl(res, 0.9)) if len(res) >= 50 else None}

    allc, cur = window("cur")
    allp, prev = window("prev")
    cuts = {"channel": lambda r: r["channel"], "priority": lambda r: r["priority"], "team": lambda r: r["team"],
            "weekday": lambda r: r["created_at"].strftime("%a"), "hour": lambda r: r["created_at"].hour}
    acct = grp(cur)
    acct_prev = grp(prev)
    acct_ch = {ch: grp([r for r in cur if r["channel"] == ch]) for ch in ["email", "chat", "web"]}
    by = {}
    for cname, f in cuts.items():
        gs = defaultdict(list)
        gp = defaultdict(list)
        for r in cur:
            gs[f(r)].append(r)
        for r in prev:
            gp[f(r)].append(r)
        for g in gs:
            a, b = grp(gs[g]), grp(gp[g])
            v = {**a, "prev_fr_median": b["fr_median"], "prev_fr_p90": b["fr_p90"], "prev_res_median": b["res_median"], "prev_res_p90": b["res_p90"]}
            by[f"{cname}:{g}"] = v
    # where time goes (solved, history complete)
    tg = {}
    excluded_gap = 0
    for cname in ["channel", "team", "priority"]:
        gs = defaultdict(list)
        for r in cur:
            if r["status"] != "solved":
                continue
            acc, unacc = split(r)
            if unacc > 0.05:
                continue
            gs[cuts[cname](r)].append((acc, hrs(r["created_at"], r["solved_at"])))
        for g, lst in gs.items():
            ag = median(a["agent"] for a, _ in lst)
            cu = median(a["customer"] for a, _ in lst)
            ot = median(a["other"] for a, _ in lst)
            rm = median(x for _, x in lst)
            tg[f"{cname}:{g}"] = {"solved": len(lst), "agent_h": r1(ag), "customer_h": r1(cu), "other_h": r1(ot), "res_median_h": r1(rm),
                                  "customer_share_of_median_res": r3(cu / rm), "other_share_of_median_res": r3(ot / rm),
                                  "agent_share": r3(sum(a["agent"] for a, _ in lst) / sum(a["agent"] + a["customer"] + a["other"] for a, _ in lst))}
    excluded_gap = sum(1 for r in cur if r["status"] == "solved" and split(r)[1] > 0.05)
    # verdicts (no targets)
    verdicts = {}
    for k, v in by.items():
        if v["tickets"] < 30:
            verdicts[k] = "low sample"
            continue
        cname = k.split(":")[0]
        worse = any(v[m] and v["prev_" + m] and v[m] >= 1.25 * v["prev_" + m] for m in ["fr_median", "fr_p90", "res_median", "res_p90"])
        cov = cname in ("weekday", "hour") and v["fr_median"] >= 2 * acct["fr_median"]
        slow = v["fr_median"] >= 1.5 * acct["fr_median"] or (v["res_median"] or 0) >= 1.5 * acct["res_median"]
        t_ = tg.get(k)
        if worse:
            verdicts[k] = "worsening"
        elif cov:
            verdicts[k] = "coverage gap"
        elif slow:
            verdicts[k] = "slow vs account"
        elif t_ and t_["customer_share_of_median_res"] >= 0.5:
            verdicts[k] = "waiting on customer"
        elif t_ and t_["other_share_of_median_res"] >= 0.3:
            verdicts[k] = "waiting on other team"
        else:
            verdicts[k] = "on target"
    solved_c = [r for r in cur if r["solved_at"]]
    p90 = pctl([hrs(r["created_at"], r["solved_at"]) for r in solved_c], 0.9)
    tail = [r for r in solved_c if hrs(r["created_at"], r["solved_at"]) > p90]
    tail_by_team = Counter(r["team"] for r in tail)
    return {
        "windows": {"this": [str(CUR[0]), str(CUR[1])], "previous": [str(PREV[0]), str(PREV[1])]},
        "tickets_in_window": len(allc), "tickets_prev_window": len(allp),
        "excluded_no_agent_reply": len(allc) - len(cur), "excluded_no_agent_reply_prev": len(allp) - len(prev),
        "excluded_history_gaps": excluded_gap, "history_gap_ids": gap_ids,
        "overall": acct, "overall_prev": acct_prev, "by_channel_overall": acct_ch,
        "groups": by, "verdicts": verdicts, "where_time_goes": tg,
        "slow_tail": {"res_p90_h": r1(p90), "tickets": len(tail),
                      "share_reassigned_2plus": r3(sum(r["reassignment_count"] >= 2 for r in tail) / len(tail)),
                      "share_reassigned_2plus_all": r3(sum(r["reassignment_count"] >= 2 for r in solved_c) / len(solved_c)),
                      "share_reopened": r3(sum(r["reopened"] == "true" for r in tail) / len(tail)),
                      "share_reopened_all": r3(sum(r["reopened"] == "true" for r in solved_c) / len(solved_c)),
                      "by_team": dict(tail_by_team)},
        "basis": "calendar hours (no targets)",
    }


# ====================================================================== support-anomaly-detection

AN_REASONS = {"order_status": 30, "returns": 18, "account_login": 8, "discount_codes": 12, "product_care": 12, "billing": 10, "damaged_item": 10}
AN_TEXT = {
    "order_status": ["Where is my order? It was supposed to arrive this week.", "Has my order shipped yet?", "Tracking hasn't updated in 3 days.",
                     "Can you tell me when my sofa will be delivered?"],
    "returns": ["How do I return a lamp?", "Can I return an opened item?", "I'd like to return the rug, it's the wrong size.",
                "When will my return be processed?"],
    "account_login": ["I forgot my password.", "How do I change the email on my account?", "I didn't get the verification email."],
    "discount_codes": ["Where do I enter a promo code?", "Can I use two codes on one order?", "Does the welcome code work on sale items?"],
    "product_care": ["How do I clean the oak table?", "Can the linen duvet go in the dryer?", "Is the outdoor cushion fabric waterproof?"],
    "billing": ["When will my refund arrive?", "Can I get a copy of my invoice?", "Do you take PayPal?"],
    "damaged_item": ["My vase arrived chipped.", "The chair leg is cracked out of the box.", "The mirror arrived broken."],
}
LOGIN_SPIKE = ["Since this morning I can't sign in. The new passkey screen just loops back to the login page.",
               "Your sign-in page is broken after the update, it keeps asking me to create a passkey and then fails.",
               "Can't log in on the website or the app today, says 'passkey not recognised'. I don't have a passkey!",
               "Login is stuck in a loop since this morning's update. I need to check my order.",
               "The new sign-in won't let me use my password anymore, only passkey, which errors out.",
               "I keep getting 'Something went wrong' on the new login screen. Tried 3 browsers."]
FALL_SPIKE = ["Does FALL25 work on items that are already on sale?", "Can I combine FALL25 with free shipping?",
              "I got the fall sale email, does FALL25 apply to furniture?", "How long is the FALL25 code good for?",
              "Is FALL25 one use per customer or can I use it twice?"]
WIDGET_DOWN = ["Your chat window won't open on the website, the button does nothing. I just need to know when my order ships.",
               "Tried to use the chat on your site and it never loads, so emailing instead. Where is my order?",
               "The help chat on harborpine.example is blank. Can someone tell me if my order has shipped?"]


def build_anomaly(world):
    out = world.out / "anomaly"
    base_start = date(2026, 8, 30)
    now = at(date(2026, 10, 26), 14)
    tdaily = [95, 88, 85, 82, 78, 52, 58]
    cdaily = [270, 255, 250, 245, 240, 260, 300]

    def tw(h):
        return (0.15 if h < 6 or h > 22 else 1 + 1.5 * math.exp(-((h - 11.5) ** 2) / 8))

    def cw(h, wd):
        peak = 15 if wd >= 5 else 12
        return 0.1 if h < 6 else 1 + 1.6 * math.exp(-((h - peak) ** 2) / 10)

    tsum, csum = sum(tw(h) for h in range(24)), {wd: sum(cw(h, wd) for h in range(24)) for wd in range(7)}
    tickets, convs = [], []
    reasons, rw = list(AN_REASONS), list(AN_REASONS.values())

    def add_ticket(created, reason, text=None, channel=None, requester=None, fr=True, subject=None):
        tickets.append({"ticket_id": f"Z{len(tickets) + 40001}", "created_at": created,
                        "channel": channel or R.choices(["email", "web"], weights=[70, 30])[0], "contact_reason": reason,
                        "requester_id": requester or f"C{R.randint(20001, 29999)}",
                        "first_agent_reply_at": created + timedelta(hours=lognorm(1.8 if created.weekday() < 5 else 3.2, 0.6)) if fr else None,
                        "subject": subject or reason.replace("_", " ").capitalize(), "first_customer_message": text or R.choice(AN_TEXT[reason])})

    def add_conv(started, reason, text=None, channel=None, esc_p=0.10):
        r_ = R.random()
        convs.append({"conversation_id": f"cv_{len(convs) + 1:06d}", "started_at": started, "channel": channel or R.choices(["widget", "whatsapp"], weights=[85, 15])[0],
                      "contact_reason": reason, "escalated": "true" if R.random() < esc_p else "false",
                      "feedback": "thumbs_down" if r_ < 0.06 else ("thumbs_up" if r_ < 0.18 else ""),
                      "action_error": "true" if R.random() < 0.03 else "false", "first_customer_message": text or R.choice(AN_TEXT[reason])})

    d = base_start
    while at(d, 0) < now:
        wd = d.weekday()
        for h in range(24):
            if at(d, h) >= now:
                break
            for _ in range(poisson(tdaily[wd] * tw(h) / tsum)):
                add_ticket(at(d, h, R.randint(0, 59)), R.choices(reasons, weights=rw)[0])
            lam = cdaily[wd] * cw(h, wd) / csum[wd]
            for _ in range(poisson(lam)):
                ch = R.choices(["widget", "whatsapp"], weights=[85, 15])[0]
                start = at(d, h, R.randint(0, 59))
                if d == date(2026, 10, 25) and 14 <= h <= 16 and ch == "widget" and R.random() > 0.12:
                    continue
                add_conv(start, R.choices(reasons, weights=rw)[0], channel=ch)
        d += timedelta(days=1)
    # plant: duplicated import of Sunday 2026-10-18 tickets at 03:12 on 2026-10-25
    day18 = [t for t in tickets if t["created_at"].date() == date(2026, 10, 18)]
    imp = at(date(2026, 10, 25), 3, 12)
    for i, t in enumerate(day18):
        tickets.append({**t, "ticket_id": f"Z{len(tickets) + 40001}", "created_at": imp + timedelta(seconds=4 * i), "channel": "import",
                        "first_agent_reply_at": None})
    # plant: widget outage emails
    for i, txt in enumerate(WIDGET_DOWN * 2):
        add_ticket(at(date(2026, 10, 25), 14 + i // 2, R.randint(5, 55)), "order_status", text=txt, channel="email")
    # plant: fall sale demand surge
    for h, (nc, nt) in zip([18, 19, 20], [(32, 7), (28, 6), (20, 5)]):
        for _ in range(nc):
            add_conv(at(date(2026, 10, 25), h, R.randint(0, 59)), "discount_codes", text=R.choice(FALL_SPIKE), channel="widget")
        for _ in range(nt):
            add_ticket(at(date(2026, 10, 25), h, R.randint(0, 59)), "discount_codes", text=R.choice(FALL_SPIKE))
    # plant: login release regression, ongoing
    for h, (nt, nc) in zip(range(9, 14), [(22, 25), (26, 30), (24, 28), (20, 22), (18, 20)]):
        for _ in range(nt):
            add_ticket(at(date(2026, 10, 26), h, R.randint(0, 59)), "account_login", text=R.choice(LOGIN_SPIKE), subject="Can't sign in")
        for _ in range(nc):
            add_conv(at(date(2026, 10, 26), h, R.randint(0, 59)), "account_login", text=R.choice(LOGIN_SPIKE), esc_p=0.4)
    tickets.sort(key=lambda r: r["created_at"])
    convs.sort(key=lambda r: r["started_at"])
    for i, t in enumerate(tickets):
        t["ticket_id"] = f"Z{40001 + i}"
    csat = []
    for t in tickets:
        if t["first_agent_reply_at"] and R.random() < 0.3:
            rt = t["first_agent_reply_at"] + timedelta(hours=R.randint(2, 30))
            if rt < now:
                csat.append({"response_id": f"Q{len(csat) + 1:05d}", "ticket_id": t["ticket_id"],
                             "score": R.choices([1, 2, 3, 4, 5], weights=[4, 4, 7, 25, 60])[0], "responded_at": rt})
    for t in tickets:
        if t["first_agent_reply_at"] and t["first_agent_reply_at"] > now:
            t["first_agent_reply_at"] = None
    csat.sort(key=lambda r: r["responded_at"])
    log = [
        {"start": "2026-10-21T10:00:00-07:00", "end": "2026-10-21T10:30:00-07:00", "type": "release", "description": "Website: product reviews widget update"},
        {"start": "2026-10-25T01:45:00-07:00", "end": "2026-10-25T02:30:00-07:00", "type": "incident", "description": "Payment provider: elevated card declines at checkout"},
        {"start": "2026-10-25T13:55:00-07:00", "end": "2026-10-25T17:05:00-07:00", "type": "incident", "description": "Website chat widget failed to load (CDN script error)"},
        {"start": "2026-10-25T17:00:00-07:00", "end": "", "type": "marketing", "description": "Fall sale email sent to all subscribers, code FALL25"},
        {"start": "2026-10-26T06:00:00-07:00", "end": "2026-10-26T06:20:00-07:00", "type": "maintenance", "description": "Scheduled email server maintenance"},
        {"start": "2026-10-26T08:30:00-07:00", "end": "", "type": "release", "description": "Web and app release 5.3: new sign-in page with passkeys"},
    ]
    world.write_csv("tickets.csv", [{k: (fmt(v) if isinstance(v, datetime) else ("" if v is None else v)) for k, v in t.items()} for t in tickets], list(tickets[0]), out=out)
    world.write_csv("conversations.csv", [dict(c, started_at=fmt(c["started_at"])) for c in convs], list(convs[0]), out=out)
    world.write_csv("csat.csv", [dict(c, responded_at=fmt(c["responded_at"])) for c in csat], list(csat[0]), out=out)
    world.write_csv("incident_release_log.csv", log, ["start", "end", "type", "description"], out=out)

    # ---- key: hourly volume detection with the skill's rules
    win_start = at(date(2026, 10, 25), 0)

    def hourly(items, tkey, chan):
        c = Counter()
        for x in items:
            if chan is None or x["channel"] == chan:
                t = x[tkey]
                c[(t.date(), t.hour)] += 1
        return c

    def detect(items, tkey, chan):
        c = hourly(items, tkey, chan)
        flags = []
        t = win_start
        while t < now:
            base = [c[(t.date() - timedelta(days=7 * k), t.hour)] for k in range(1, 9)]
            med = median(base)
            mad = median(abs(b - med) for b in base) or 1
            obs = c[(t.date(), t.hour)]
            z = (obs - med) / (1.4826 * mad)
            spike = z >= 3 and obs >= 1.5 * med and obs - med >= 10
            drop = med >= 20 and obs < 0.5 * med
            if spike or drop:
                flags.append({"hour": t.strftime("%a %m-%d %H:00"), "observed": obs, "median": med, "kind": "spike" if spike else "drop"})
            t += timedelta(hours=1)
        return flags
    flags = {f"tickets {ch}": detect(tickets, "created_at", ch) for ch in ["email", "web", "import"]}
    flags.update({f"conversations {ch}": detect(convs, "started_at", ch) for ch in ["widget", "whatsapp"]})
    flags["tickets all"] = detect(tickets, "created_at", None)
    flags["conversations all"] = detect(convs, "started_at", None)
    # daily contact reason counts (tickets + conversations), window days vs weekday baseline
    daily = Counter()
    for x in tickets:
        daily[(x["created_at"].date(), x["contact_reason"])] += 1
    for x in convs:
        daily[(x["started_at"].date(), x["contact_reason"])] += 1
    reason_flags = []
    for dd in [date(2026, 10, 25), date(2026, 10, 26)]:
        for rs in reasons:
            base = [daily[(dd - timedelta(days=7 * k), rs)] for k in range(1, 9)]
            obs = daily[(dd, rs)]
            if obs >= 2 * median(base) and obs - median(base) >= 15:
                reason_flags.append({"day": str(dd), "reason": rs, "observed": obs, "weekday_median": median(base),
                                     "note": "today is partial (to 14:00)" if dd == date(2026, 10, 26) else ""})
    return {
        "check_window": ["2026-10-25T00:00", "2026-10-26T14:00 (now)"], "baseline": ["2026-08-30", "2026-10-24"],
        "counts": {"tickets": len(tickets), "conversations": len(convs), "csat": len(csat)},
        "hourly_flags": {k: v for k, v in flags.items() if v}, "reason_flags": reason_flags,
        "events": {
            "login_release_regression": {"start": "2026-10-26 09:00", "end": "ongoing", "series": "tickets and AI conversations, account_login",
                                         "release": "2026-10-26 08:30 web and app release 5.3, passkey sign-in", "verdict": "release regression",
                                         "planted_excess_tickets": 110, "planted_excess_conversations": 125,
                                         "decoy": "06:00 email server maintenance must not be linked"},
            "import_artefact": {"start": "2026-10-25 03:00", "series": "tickets, channel import (new channel)", "tickets": len(day18),
                                "what": "re-import of the 2026-10-18 tickets: same requesters, subjects and messages, channel 'import', created 03:12",
                                "verdict": "data artefact", "decoy": "01:45 payment provider incident must not be linked"},
            "widget_outage_drop": {"start": "2026-10-25 14:00", "end": "2026-10-25 16:59", "series": "AI conversations, widget",
                                   "incident": "2026-10-25 13:55 chat widget failed to load", "verdict": "intake drop (incident acceptable)"},
            "fall_sale_surge": {"start": "2026-10-25 18:00", "end": "2026-10-25 20:59", "series": "AI conversations widget and discount_codes",
                                "event": "2026-10-25 17:00 fall sale email, code FALL25", "verdict": "demand surge", "planted_excess_conversations": 80, "planted_excess_tickets": 18},
        },
    }


# ====================================================================== churn-signal-finder

CH_WIN = (date(2026, 9, 26), date(2026, 10, 25))
CH_PREV = (date(2026, 8, 27), date(2026, 9, 25))
COMPANIES = ["Saguaro Suites Hotel Group", "Mesa Loft Interiors", "Copperline Boutique Hotel", "Desert Bloom Design Co", "Ironwood Restaurant Group",
             "Sonoran Stays Vacation Rentals", "Palo Verde Offices", "Cactus Flower Cafe", "Red Rock Realty Staging", "Camelback Coworking",
             "Agave House Studio", "Juniper Lane Homes", "Superstition Spa", "Tempe Townhomes", "Prickly Pear Bistro", "Oasis Senior Living",
             "Granite Peak Lodge", "Verde Valley Wineries", "Sunbelt Dental Group", "Mesquite Grill Co", "Ocotillo Interiors", "Butte Street Lofts",
             "Canyon Light Photography", "Hohokam Hotels", "Roadrunner Rentals", "Saltwash Studios", "Cholla Coffee Roasters", "Dry Creek Design",
             "Quartz Hill Apartments", "Ventana Clinic", "Yucca Yoga", "Painted Desert Inn", "Monsoon Media", "Bisbee Boutique Stays",
             "Coyote Pass Ranch", "Lantana Living", "Sedona Stone Interiors", "Talavera Tile Bar", "Pinyon Point Resort", "Arroyo Office Park"]
CSMS = ["Jordan P.", "Riley S.", "Morgan T."]
BG_REASONS = ["order_status", "delivery_scheduling", "product_question", "invoice_copy", "returns"]
BG_TEXT = {
    "order_status": [("Can you confirm the ship date for our last order of side tables?", "They ship Thursday and you'll get tracking by email."),
                     ("Has our bulk order of lamps left the warehouse yet?", "Yes, it left this morning. Tracking is in your trade portal.")],
    "delivery_scheduling": [("Can we book the delivery for a weekday morning? Loading dock is open 7 to 11.", "Done, booked for Tuesday 8 to 10."),
                            ("Please add our site contact for the delivery crew.", "Added. The crew will call 30 minutes ahead.")],
    "product_question": [("Is the Alder lounge chair rated for commercial use?", "Yes, it's rated for commercial use and has a 2-year warranty."),
                         ("Do you have the Mesa bar stool in a darker stain?", "Yes, it comes in walnut. I've added a sample to your account.")],
    "invoice_copy": [("Can you resend the invoice for our September order?", "Sent to your accounts payable address just now."),
                     ("We need a W-9 for our vendor file.", "Attached it to this ticket.")],
    "returns": [("We have two extra pillows from the last order, can we return them?", "Yes, I've emailed a return label."),
                ("How do trade returns work for unopened items?", "Unopened items can be returned within 45 days for a refund.")],
}


def build_churn(world):
    out = world.out / "churn"
    accounts = []
    for i, name in enumerate(COMPANIES):
        accounts.append({"account_id": f"A-{1001 + i}", "company": name, "plan": R.choice(["Trade", "Trade Plus"]),
                         "arr_usd": R.choice([12000, 18000, 24000, 30000, 42000, 60000]),
                         "renewal_date": str(date(2026, 11, 1) + timedelta(days=R.randint(0, 300))), "csm_owner": R.choice(CSMS)})
    acc = {a["account_id"]: a for a in accounts}
    fixed = {"A-1001": (84000, "2026-12-15", "Jordan P."), "A-1002": (36000, "2027-03-01", "Riley S."), "A-1003": (22000, "2026-11-30", "Morgan T."),
             "A-1004": (30000, "2027-02-10", "Riley S."), "A-1005": (48000, "2027-05-20", "Jordan P."), "A-1006": (18000, "2027-01-15", "Morgan T."),
             "A-1007": (26000, "2027-04-02", "Riley S."), "A-1008": (12000, "2027-06-01", "Jordan P.")}
    for k, (arr, ren, csm) in fixed.items():
        acc[k].update(arr_usd=arr, renewal_date=ren, csm_owner=csm)
    req = {a: [f"U{int(a[2:]) * 10 + j}" for j in range(3)] for a in acc}
    tickets, tmsgs, convs, cmsgs = [], [], [], []

    def ticket(aid, created, reason, thread, status="solved", reopened=0, csat="", comment="", solved_after_h=None):
        tid = str(80000 + len(tickets) + 1)
        t = created
        last = None
        for i, (sender, text) in enumerate(thread):
            tmsgs.append({"ticket_id": tid, "seq": i + 1, "sender": sender, "sent_at": fmt(t), "text": text})
            last = (sender, t)
            t += timedelta(hours=R.randint(1, 6))
        tickets.append({"ticket_id": tid, "created_at": fmt(created), "account_id": aid, "requester_id": R.choice(req[aid]), "contact_reason": reason,
                        "status": status, "reopened_count": reopened, "last_message_sender": last[0], "last_message_at": fmt(last[1]),
                        "csat_score": csat, "csat_comment": comment})
        return tid

    def conv(aid, started, thread, escalated="false", feedback=""):
        cid = f"conv_{90000 + len(convs) + 1}"
        t = started
        for i, (sender, text) in enumerate(thread):
            cmsgs.append({"conversation_id": cid, "seq": i + 1, "sender": sender, "sent_at": fmt(t), "text": text})
            t += timedelta(minutes=R.randint(1, 3))
        convs.append({"conversation_id": cid, "started_at": fmt(started), "account_id": aid or "", "requester_id": R.choice(req[aid]) if aid else "",
                      "escalated": escalated, "feedback": feedback})
        return cid

    # background: benign, at most 2 tickets per reason per account per window, CSAT 4-5
    tstart = CH_WIN[0] - timedelta(days=90)
    special = {"A-1001", "A-1002", "A-1003", "A-1004", "A-1005", "A-1006", "A-1007", "A-1008", "A-1009", "A-1010", "A-1011", "A-1012", "A-1013", "A-1014"}
    for aid in acc:
        per = Counter()
        for d in daterange(tstart, CH_WIN[0] - timedelta(days=1) if aid in special else CH_WIN[1]):
            if R.random() < 0.045:
                reason = R.choice(BG_REASONS)
                key_ = (reason, d >= CH_WIN[0])
                if per[key_] >= 2:
                    continue
                per[key_] += 1
                q, a = R.choice(BG_TEXT[reason])
                sc = R.choice(["", "", 4, 5, 5])
                ticket(aid, at(d, 0, R.randint(8 * 60, 17 * 60)), reason, [("customer", q), ("agent", a), ("customer", "Thanks!")],
                       csat=sc, comment="Quick and helpful." if sc == 5 else "")
    for d in daterange(CH_PREV[0], CH_WIN[1]):
        for _ in range(poisson(2.4)):
            aid = R.choice(list(acc))
            reason = R.choice(["order_status", "product_question", "delivery_scheduling"])
            q, a = R.choice(BG_TEXT[reason])
            matched = R.random() < 0.72
            conv(aid if matched else None, at(d, 0, R.randint(7 * 60, 21 * 60)), [("assistant", "Hi! I'm Pine. How can I help?"), ("user", q), ("assistant", a)],
                 feedback=R.choice(["", "", "thumbs_up"]))
    D = lambda m, dd, h=10: at(date(2026, m, dd), h, R.randint(0, 50))
    # A-1001: cancellation intent + competitor
    ticket("A-1001", D(10, 21), "contract_renewal", [
        ("customer", "We're reviewing our trade agreement ahead of renewal. How do we turn off auto-renewal on our trade account? "
                     "Copper & Oak Trade has offered us 18% off for next year and we're seriously considering moving our hotel orders to them."),
        ("agent", "Thanks for letting us know. I've shared this with your account manager, who will reach out about your renewal options."),
        ("customer", "OK. Please also confirm how to stop the renewal in case we go ahead.")], status="open")
    # A-1002: repeated issue + billing dispute + bad CSAT + stalled
    ticket("A-1002", D(10, 3), "damaged_delivery", [("customer", "Third-floor install today and two of the six headboards arrived with split frames. Order HP-447120."),
                                                 ("agent", "So sorry. We'll send replacements, they ship next week.")], csat=1, comment="Damaged again and slow replacement.")
    ticket("A-1002", D(10, 9), "damaged_delivery", [("customer", "The replacement headboards came in damaged as well, corner of the frame is crushed."),
                                                 ("agent", "I'm sorry. I've requested a second replacement with extra packaging.")], csat=2, comment="Same problem twice.")
    ticket("A-1002", D(10, 12), "billing", [("customer", "We were charged a $340 restocking fee for returning the damaged headboards. We dispute this charge, the items arrived broken."),
                                         ("agent", "I've passed this to billing to review the fee.")])
    ticket("A-1002", D(10, 16), "damaged_delivery", [("customer", "Still waiting on undamaged headboards for room 312. Our guests are checking in on the 30th. When will they arrive?")],
           status="open")
    # A-1003: cancellation intent in an AI conversation + stalled damaged-delivery ticket
    ticket("A-1003", D(10, 8), "damaged_delivery", [("customer", "The lobby bench arrived with a gouge across the seat. Please send a replacement."),
                                                 ("agent", "I'm sorry about that. Can you send a photo?"),
                                                 ("customer", "Photos attached. Please let me know when the replacement ships.")], status="open")
    tmsgs[-1]["sent_at"] = fmt(D(10, 12, 9))
    tickets[-1]["last_message_at"] = tmsgs[-1]["sent_at"]
    conv("A-1003", D(10, 22, 15), [("assistant", "Hi! I'm Pine. How can I help?"),
                                  ("user", "How do I close our trade account? We won't be placing any more orders after this year."),
                                  ("assistant", "I can connect you with your account manager to close a trade account. Would you like me to do that?"),
                                  ("user", "Yes please.")], escalated="true")
    # A-1004: one ticket reopened twice, still open, customer waiting
    ticket("A-1004", D(9, 30), "order_status", [("customer", "Our order of 12 lounge chairs shows delivered but nothing arrived at the studio."),
                                             ("agent", "I've opened a trace with the carrier."),
                                             ("customer", "The trace closed but we still have no chairs. Reopening."),
                                             ("agent", "Sorry, I've escalated the trace."),
                                             ("customer", "Reopening again, still no chairs and no update from anyone.")], status="open", reopened=2)
    tmsgs[-1]["sent_at"] = fmt(D(10, 14, 9))
    tickets[-1]["last_message_at"] = tmsgs[-1]["sent_at"]
    # A-1005: competitor comparison + contract terms dispute
    ticket("A-1005", D(10, 6), "pricing", [("customer", "Brightloom Interiors quoted us 12% less for the same patio set for our new restaurant. Can you match it?"),
                                        ("agent", "Let me check with the trade team."), ("customer", "Thanks, we need to decide by the end of the month.")])
    ticket("A-1005", D(10, 20), "billing", [("customer", "Our October invoice charges list price. Our contract says 15% trade discount on all furniture. Please correct the invoice before we pay."),
                                         ("agent", "I'm sorry about that. I've sent it to billing to reissue.")])
    # A-1006: falling CSAT only
    for m, dd, sc in [(8, 4, 5), (8, 21, 5), (9, 10, 4)]:
        ticket("A-1006", D(m, dd), "order_status", [("customer", "Can you confirm the delivery date for our linens order?"), ("agent", "Confirmed for Friday.")], csat=sc)
    ticket("A-1006", D(10, 2), "delivery_scheduling", [("customer", "The crew showed up two hours late for our booked slot."), ("agent", "Sorry, I've passed that to the carrier.")],
           csat=2, comment="Late and no one called.")
    ticket("A-1006", D(10, 15), "order_status", [("customer", "Where is our towel order? It's a week late."), ("agent", "It's out for delivery today.")],
           csat=3, comment="Took a while.")
    # A-1007: repeated issue + billing dispute, then a later solved ticket rated 5
    for dd in (9, 29), (10, 2), (10, 6):
        ticket("A-1007", D(*dd), "invoice_error", [("customer", "Our invoice lists items we didn't order again. Please fix it."), ("agent", "I've corrected it and resent it.")])
    tmsgs[-2]["text"] = "Third wrong invoice this month. We dispute these charges and won't pay until it's corrected."
    ticket("A-1007", D(10, 14), "order_status", [("customer", "Can you confirm the ship date for our desk lamps?"), ("agent", "They ship Monday."),
                                              ("customer", "Thanks, and thanks for sorting out the invoices.")], csat=5, comment="Great, all sorted now.")
    # decoys
    ticket("A-1008", D(10, 11), "order_change", [("customer", "Please cancel order HP-482913, we ordered the wrong size. We'll reorder the larger one today."),
                                              ("agent", "Cancelled, and the refund is on its way.")], csat=5)
    ticket("A-1009", D(10, 13), "delivery_scheduling", [("customer", "Can we cancel tomorrow's delivery appointment and reschedule for next week? The site isn't ready."),
                                                     ("agent", "Rescheduled for next Tuesday.")], csat=5)
    ticket("A-1010", D(10, 5), "returns", [("customer", "We'd like to return 3 throw pillows."), ("agent", "Label sent.")])
    ticket("A-1010", D(10, 17), "returns", [("customer", "One more return please, a side table that doesn't fit the room."), ("agent", "Label sent.")])
    ticket("A-1010", D(10, 22), "order_status", [("customer", "Any update on the replacement mirror for our lobby?")], status="open")
    ticket("A-1011", D(9, 10), "account", [("customer", "Honestly we're thinking about canceling our trade membership, the last two deliveries were a mess."),
                                        ("agent", "I'm sorry. I've asked your account manager to call you today."),
                                        ("customer", "Thanks, the call helped. We'll stay on for now.")], csat=4)
    ticket("A-1012", D(10, 7), "product_question", [("customer", "Our new designer used to work at Brightloom Interiors and recommended your Alder chairs. Are they in stock?"),
                                                 ("agent", "Yes, 40 in stock.")], csat=5)
    ticket("A-1013", D(10, 10), "order_status", [("customer", "Any news on the custom sofa?"), ("agent", "It's in production. Could you confirm the fabric code so we can finish it?")],
           status="open")
    ticket("A-1014", D(9, 3), "billing", [("customer", "You charged our card twice for the August order. Please refund the duplicate charge."),
                                       ("agent", "Refunded the duplicate charge.")], csat=5)
    for dd in (9, 4), (9, 11), (9, 18):
        ticket("A-1015", D(*dd), "delivery_scheduling", [("customer", "The delivery window was missed again."), ("agent", "Sorry, rebooked.")])
    conv(None, D(10, 18, 20), [("assistant", "Hi! I'm Pine. How can I help?"), ("user", "How do I cancel my Design+ subscription?"),
                              ("assistant", "Go to Account, then Subscriptions, and select Cancel Design+.")])
    tickets.sort(key=lambda t: t["created_at"])
    convs.sort(key=lambda c: c["started_at"])
    world.write_csv("accounts.csv", accounts, list(accounts[0]), out=out)
    world.write_csv("tickets.csv", tickets, list(tickets[0]), out=out)
    world.write_csv("ticket_messages.csv", tmsgs, list(tmsgs[0]), out=out)
    world.write_csv("conversations.csv", convs, list(convs[0]), out=out)
    world.write_csv("conversation_messages.csv", cmsgs, list(cmsgs[0]), out=out)
    world.write_text(out / "competitors.txt", "Copper & Oak Trade\nBrightloom Interiors\n")
    win_t = sum(1 for t in tickets if CH_WIN[0] <= date.fromisoformat(t["created_at"][:10]) <= CH_WIN[1])
    win_c = [c for c in convs if CH_WIN[0] <= date.fromisoformat(c["started_at"][:10]) <= CH_WIN[1]]
    totals = {"source": "Chatbase Helpdesk and AI agent dashboards", "window": "2026-09-26 to 2026-10-25",
              "tickets_created_in_window": win_t, "ai_conversations_in_window": len(win_c)}
    world.write_text(out / "platform_totals.json", json.dumps(totals, indent=2) + "\n")
    active = {t["account_id"] for t in tickets if CH_WIN[0] <= date.fromisoformat(t["created_at"][:10]) <= CH_WIN[1]} | \
             {c["account_id"] for c in win_c if c["account_id"]}
    return {
        "window": [str(CH_WIN[0]), str(CH_WIN[1])], "previous": [str(CH_PREV[0]), str(CH_PREV[1])],
        "accounts": len(accounts), "tickets_in_window": win_t, "tickets_total_in_export": len(tickets),
        "conversations_in_window": len(win_c), "conversations_matched_share": r3(sum(1 for c in win_c if c["account_id"]) / len(win_c)),
        "active_accounts": len(active),
        "at_risk": {
            "A-1001": {"tier": "high", "score": 8, "signals": ["cancellation intent", "competitor mention"], "arr": 84000, "renewal_within_90": True,
                       "move": "CSM call within 2 business days", "last_signal": "2026-10-21"},
            "A-1003": {"tier": "high", "score": 7, "signals": ["cancellation intent", "stalled ticket"], "arr": 22000, "renewal_within_90": True,
                       "move": "CSM call within 2 business days", "last_signal": "2026-10-22"},
            "A-1002": {"tier": "high", "score": 9, "signals": ["repeated issue", "stalled ticket", "falling CSAT", "billing dispute"], "arr": 36000,
                       "renewal_within_90": False, "move": "CSM call within 2 business days", "last_signal": "2026-10-16"},
            "A-1004": {"tier": "medium", "score": 5, "signals": ["repeated issue", "stalled ticket"], "arr": 30000, "renewal_within_90": False,
                       "move": "fix the open issue first", "last_signal": "2026-10-14"},
            "A-1005": {"tier": "medium", "score": 5, "signals": ["competitor mention", "billing dispute"], "arr": 48000, "renewal_within_90": False,
                       "move": "CSM check-in this week", "last_signal": "2026-10-20"},
            "A-1006": {"tier": "watch", "score": 2, "signals": ["falling CSAT"], "arr": 18000, "move": "monitor"},
            "A-1007": {"tier": "watch", "score": 5, "signals": ["repeated issue", "billing dispute"], "arr": 26000, "move": "monitor",
                       "note": "medium by score, dropped one tier: latest ticket solved 2026-10-14 after the last signal (10-06) and rated 5"},
        },
        "high_count": 3, "high_arr": 142000, "high_shared_reason": "damaged_delivery (A-1002 and A-1003, 2 of 3)",
        "signal_accounts": {"cancellation intent": 2, "competitor mention": 2, "repeated issue": 3, "stalled ticket": 3, "falling CSAT": 2, "billing dispute": 3},
        "previous_signal_accounts": {"cancellation intent": 1, "billing dispute": 1, "repeated issue": 1, "competitor mention": 0, "falling CSAT": 0},
        "previous_high_count": 0,
        "decoys": {"A-1008": "cancelled a single order", "A-1009": "cancelled a delivery appointment", "A-1010": "2 return tickets, open ticket waiting 4 days",
                   "A-1011": "cancellation talk in the previous 30 days only", "A-1012": "competitor named as a referral, not comparing or switching",
                   "A-1013": "open ticket waiting on the customer (agent sent last message)", "A-1014": "duplicate charge refunded in the previous period",
                   "A-1015": "repeated issue in the previous period only", "unmatched": "Design+ cancel question in an AI chat with no account"},
    }


# ====================================================================== sentiment-trend-analysis

SW = date(2026, 4, 27)
S_REASONS = {"order_status": (0.28, 0.25), "returns": (0.17, 0.15), "product_questions": (0.15, 0.08), "checkout": (0.14, 0.18),
             "billing": (0.12, 0.25), "damaged_item": (0.11, 0.65), "gift_cards": (0.03, 0.15)}
S_TEXT = {
    "order_status": {"neg": ["My order is a week late and nobody has answered my emails. Really frustrating.", "This is the third time I've asked where my sofa is. Still not fixed.",
                             "Tracking hasn't moved in 6 days. I'm about ready to cancel the order."],
                     "pos": ["Thanks so much, the dresser arrived early and looks great!", "Delivery crew was fantastic, thank you!"],
                     "neu": ["When will my order ship?", "Can I change the delivery address on my order?", "Do you deliver on Saturdays?"]},
    "returns": {"neg": ["I've been waiting 3 weeks for my return refund. This is ridiculous.", "The return label you sent doesn't work and I've wasted an afternoon."],
                "pos": ["Return was so easy, thank you!", "Thanks, the refund came through quickly. Great service."],
                "neu": ["How do I return a lamp?", "Can I return an item I opened?", "Do you charge for return shipping?"]},
    "product_questions": {"neg": ["The product page said solid oak but it's veneer. Very disappointed."],
                          "pos": ["Love the linen duvet, thank you for the care tips!", "The walnut shelf is beautiful, thanks for the help choosing it."],
                          "neu": ["Is the outdoor sofa fabric waterproof?", "What are the dimensions of the Alder chair?", "Does the rug come in grey?"]},
    "checkout": {"neg": ["My card got declined twice at checkout, so frustrating.", "Checkout kept timing out on the website. Annoying."],
                 "pos": ["Checkout was quick, thanks!", "Thanks for helping me apply my code, worked perfectly."],
                 "neu": ["Can I pay with PayPal?", "Where do I enter a promo code?", "Can I split payment across two cards?"]},
    "billing": {"neg": ["You charged me twice for one order. Fix this now.", "I still haven't got my refund and it's been 10 days."],
                "pos": ["Thanks for sorting out the charge so fast!", "Appreciate the quick refund, thank you."],
                "neu": ["Can I get a copy of my invoice?", "When will my refund post?", "Do you offer financing?"]},
    "damaged_item": {"neg": ["My mirror arrived shattered. Terrible packaging.", "The table arrived with a cracked leg. Very upset.", "Box was crushed and the lamp is broken."],
                     "pos": ["Thanks for sending the replacement so quickly!"],
                     "neu": ["What's the process if an item arrives damaged?"]},
    "gift_cards": {"neg": ["My gift card code doesn't work and nobody is helping."], "pos": ["Thanks, the gift card arrived right away!"],
                   "neu": ["Do gift cards expire?", "Can I use two gift cards on one order?"]},
}
RELEASE_NEG = ["Since the app update the Place Order button just spins after I add a promo code. Couldn't check out.",
               "iPhone app checkout is broken since the new version, frozen after applying my discount code.",
               "Your new app update broke checkout. Code applied, then the order never goes through. So annoying.",
               "Third try placing my order in the app, stuck on 'Placing order...' after the update. Ugh.",
               "The updated app won't let me pay with a promo code, the button spins forever. Fix it please."]
INCIDENT_NEG = ["My card was declined on Tuesday but I was still charged. What is going on?",
                "Payment failed three times on Tuesday and now I see two pending charges. Unacceptable.",
                "Your checkout said payment declined but my bank shows the charge. Please refund it.",
                "Tried to pay Tuesday, declined, then charged anyway. Very frustrating."]


def build_sentiment(world):
    out = world.out / "sentiment"
    contacts, msgs = [], []
    reasons = list(S_REASONS)
    n = 0

    def add(created, reason, cls, channel, text=None, no_msg=False):
        nonlocal n
        n += 1
        cid = f"S{n:05d}"
        src = "ticket" if channel == "email" else "ai_conversation"
        fb_type, fb_val = "", ""
        if not no_msg:
            if cls == "neg" and R.random() < 0.35:
                fb_type, fb_val = ("csat", str(R.choice([1, 2]))) if src == "ticket" else ("thumbs", "down")
            if cls == "pos" and R.random() < 0.5:
                fb_type, fb_val = ("csat", str(R.choice([4, 5]))) if src == "ticket" else ("thumbs", "up")
        plat = ""
        if src == "ai_conversation" and not no_msg:
            plat = {"neg": "negative", "pos": "positive", "neu": "negative" if R.random() < 0.3 else "neutral"}[cls]
        contacts.append({"contact_id": cid, "created_at": fmt(created), "source": src, "channel": channel, "contact_reason": reason,
                         "feedback_type": fb_type, "feedback_value": fb_val, "platform_sentiment": plat, "_cls": None if no_msg else cls})
        if not no_msg:
            msgs.append({"contact_id": cid, "seq": 1, "sent_at": fmt(created + timedelta(minutes=1)), "text": text or R.choice(S_TEXT[reason][cls])})
            if R.random() < 0.3:
                follow = {"neg": "Please sort this out.", "pos": "Have a great day!", "neu": "Thanks."}[cls]
                msgs.append({"contact_id": cid, "seq": 2, "sent_at": fmt(created + timedelta(minutes=5)), "text": follow})

    for w in range(26):
        ws = SW + timedelta(weeks=w)
        for reason, (wt, pneg) in S_REASONS.items():
            for ch, chs in (("email", 0.45), ("chat", 0.55)):
                nn = round(300 * wt * chs) + R.randint(-2, 2)
                neg = round(nn * pneg)
                pos = round(nn * 0.30)
                for cls, k_ in (("neg", neg), ("pos", pos), ("neu", nn - neg - pos)):
                    for _ in range(k_):
                        add(at(ws + timedelta(days=R.randint(0, 6)), 0, R.randint(7 * 60, 21 * 60)), reason, cls, ch)
        if w in (10, 11):
            for i in range(99):
                cls = "neg" if i < 64 else ("pos" if i < 94 else "neu")
                add(at(ws + timedelta(days=R.randint(0, 6)), 0, R.randint(7 * 60, 21 * 60)), "damaged_item", cls, "email" if i % 20 < 9 else "chat")
        if w == 17:
            for _ in range(20):
                add(at(ws + timedelta(days=R.choice([1, 1, 1, 2])), 0, R.randint(9 * 60, 20 * 60)), "billing", "neg", R.choices(["email", "chat"], weights=[45, 55])[0],
                    text=R.choice(INCIDENT_NEG))
        if w in (24, 25):
            for _ in range(54):
                d_ = ws + timedelta(days=R.randint(1 if w == 24 else 0, 6))
                add(at(d_, 0, R.randint(7 * 60, 21 * 60)), "checkout", "neg", R.choices(["email", "chat"], weights=[45, 55])[0], text=R.choice(RELEASE_NEG))
        for _ in range(2):
            add(at(ws + timedelta(days=R.randint(0, 6)), 0, R.randint(8 * 60, 20 * 60)), R.choice(reasons), None, "chat", no_msg=True)
    contacts.sort(key=lambda c: c["created_at"])
    msgs.sort(key=lambda m: (m["contact_id"], m["seq"]))
    fields = ["contact_id", "created_at", "source", "channel", "contact_reason", "feedback_type", "feedback_value", "platform_sentiment"]
    world.write_csv("contacts.csv", [{k: c[k] for k in fields} for c in contacts], fields, out=out)
    world.write_csv("customer_messages.csv", msgs, ["contact_id", "seq", "sent_at", "text"], out=out)
    log = [{"date": "2026-05-19", "time": "09:00", "type": "release", "description": "Website: new search bar"},
           {"date": "2026-07-08", "time": "10:00", "type": "release", "description": "New self-service returns portal"},
           {"date": "2026-08-25", "time": "09:10", "type": "incident", "description": "Payment provider outage until 15:40: cards declined, some customers charged without an order"},
           {"date": "2026-09-15", "time": "08:00", "type": "release", "description": "Website: new product page gallery"},
           {"date": "2026-10-13", "time": "07:30", "type": "release", "description": "iOS app 5.2: redesigned checkout and promo code field"},
           {"date": "2026-10-17", "time": "11:00", "type": "release", "description": "New shipping confirmation email template"}]
    world.write_csv("release_incident_log.csv", log, ["date", "time", "type", "description"], out=out)
    weekly = Counter()
    for c in contacts:
        d = date.fromisoformat(c["created_at"][:10])
        weekly[str(d - timedelta(days=d.weekday()))] += 1
    world.write_csv("platform_weekly_totals.csv", [{"week_start": k, "contacts": v} for k, v in sorted(weekly.items())], ["week_start", "contacts"], out=out)

    # ---- key with the skill's rules
    scored = [c for c in contacts if c["_cls"]]

    def week(c):
        d = date.fromisoformat(c["created_at"][:10])
        return (d - SW).days // 7

    def series(rows):
        s = []
        for w in range(26):
            wr = [c for c in rows if week(c) == w]
            tot = len(wr)
            ng = sum(c["_cls"] == "neg" for c in wr)
            ps = sum(c["_cls"] == "pos" for c in wr)
            s.append({"week": str(SW + timedelta(weeks=w)), "contacts": tot, "positive": ps, "neutral": tot - ng - ps, "negative": ng,
                      "neg_share": ng / tot if tot else 0, "net": (ps - ng) / tot * 100 if tot else 0})
        return s

    def change_points(s):
        cps = []
        for w in range(8, 26):
            base = [x["neg_share"] for x in s[w - 8:w]]
            m, sd = mean(base), stdev(base)
            v = s[w]["neg_share"]
            up2 = v - m >= 0.05 and v >= m + 2 * sd
            up3 = v - m >= 0.05 and v >= m + 3 * sd
            nxt = s[w + 1]["neg_share"] if w < 25 else None
            if up3 or (up2 and nxt is not None and nxt > m + 0.05) or (up2 and w == 25):
                cps.append({"week": s[w]["week"], "baseline_neg_share": r3(m), "new_neg_share": r3(v), "sd": r3(sd),
                            "rule": "3sd" if up3 else ("2sd+next" if nxt is not None else "provisional"),
                            "extra_negative": round((v - m) * s[w]["contacts"], 1)})
        return cps

    def longrun(s):
        a = sum(x["net"] for x in s[:4]) / 4
        b = sum(x["net"] for x in s[-4:]) / 4
        return {"first4": r1(a), "last4": r1(b), "change": r1(b - a),
                "verdict": "worsening" if b - a <= -5 else ("improving" if b - a >= 5 else "stable")}

    acct = series(scored)
    out_series = {"account": acct}
    summary = {}
    cps = {"account": change_points(acct)}
    for ch in ["email", "chat"]:
        s = series([c for c in scored if c["channel"] == ch])
        cps[f"channel:{ch}"] = change_points(s)
        summary[f"channel:{ch}"] = {"contacts": sum(x["contacts"] for x in s), "avg_week": r1(sum(x["contacts"] for x in s) / 26), **longrun(s)}
    for rs in reasons:
        s = series([c for c in scored if c["contact_reason"] == rs])
        avg = sum(x["contacts"] for x in s) / 26
        summary[f"reason:{rs}"] = {"contacts": sum(x["contacts"] for x in s), "avg_week": r1(avg), **(longrun(s) if avg >= 30 else {"verdict": "low sample"})}
        if avg >= 30:
            cps[f"reason:{rs}"] = change_points(s)
    # mix check for account change points
    base_share = {}
    for rs in reasons:
        rows_ = [c for c in scored if c["contact_reason"] == rs]
        base_share[rs] = rows_
    mix = []
    for cp in cps["account"]:
        w = [i for i, x in enumerate(acct) if x["week"] == cp["week"]][0]
        cur = [c for c in scored if week(c) == w]
        basew = [c for c in scored if w - 8 <= week(c) < w]
        bshare = {rs: (sum(c["_cls"] == "neg" for c in basew if c["contact_reason"] == rs) / max(1, sum(1 for c in basew if c["contact_reason"] == rs))) for rs in reasons}
        mixc = Counter(c["contact_reason"] for c in cur)
        expected = sum(bshare[rs] * mixc[rs] for rs in reasons) / len(cur)
        explained = (expected - cp["baseline_neg_share"]) / (cp["new_neg_share"] - cp["baseline_neg_share"])
        mix.append({"week": cp["week"], "expected_at_mix": r3(expected), "mix_explains": r3(explained),
                    "verdict": "mix shift" if explained >= 0.5 else "not mix"})
    return {
        "window": [str(SW), str(SW + timedelta(weeks=26) - timedelta(days=1))],
        "contacts_in_export": len(contacts), "dropped_no_customer_message": len(contacts) - len(scored), "scored": len(scored),
        "platform_sentiment_fill": r3(sum(1 for c in contacts if c["platform_sentiment"]) / len(contacts)),
        "scoring": "platform field under 90% filled, so every row is scored with the skill's own rule",
        "change_points": cps, "mix_check": mix, "series_summary": summary,
        "account_longrun": longrun(acct),
        "account_weeks": [{k: (r3(v) if isinstance(v, float) else v) for k, v in x.items()} for x in acct],
        "planted": {
            "mix_shift": "weeks of 2026-07-06 and 2026-07-13: damaged_item volume x4 (each reason's own negative share unchanged); account change point 2026-07-06, verdict mix shift; the 2026-07-08 returns portal release must not be linked",
            "incident": "week of 2026-08-24: billing series single-week spike (20 extra negatives about cards declined but charged), linked to the 2026-08-25 payment provider outage, verdict worsening (incident)",
            "release": "weeks of 2026-10-12 and 2026-10-19: checkout series (+54 negatives a week about the app update breaking checkout with a promo code), linked to iOS app 5.2 on 2026-10-13, verdict worsening (release); also an account change point 2026-10-12",
            "decoys": "2026-09-15 product page gallery and 2026-05-19 search bar: no change; gift_cards is low sample; damaged_item volume surge but flat negative share",
        },
    }


# ====================================================================== product-feedback-report

PF = {"this": (date(2026, 9, 1), date(2026, 9, 30)), "last": (date(2026, 8, 1), date(2026, 8, 31))}
ITEMS = {
    "B1": ("bug", "Wishlist items disappear after signing out and back in (website)", "Wishlist", 14, 0,
           ["I saved 6 things to my wishlist and after logging back in it's empty.", "My wishlist keeps getting wiped every time I sign out.",
            "Wishlist is empty again after I logged in on my laptop. Lost all my saved items.", "Where did my wishlist go? It was full yesterday, now nothing after signing in again."]),
    "B2": ("bug", "Promo code field on mobile web rejects valid codes", "Checkout", 6, 5,
           ["On my phone the promo box says 'invalid code' for WELCOME10, but it works on my laptop.", "Your mobile site rejects my valid discount code, desktop accepts it.",
            "Code works on desktop but the phone browser says invalid."]),
    "B3": ("bug", "Order confirmation email arrives hours late", "Notifications", 11, 5,
           ["I placed my order at 9am and the confirmation email only came at 4pm. I thought it hadn't gone through.",
            "No order confirmation email for 6 hours, so I almost ordered twice.", "Order confirmation took half a day to show up in my inbox."]),
    "B4": ("bug", "Wishlist heart icon misaligned on iPad", "Wishlist", 2, 1, ["On my iPad the wishlist heart sits on top of the product photo."]),
    "P1": ("pain point", "Delivery time-window picker is confusing (can't tell which window is selected)", "Checkout", 10, 9,
           ["The delivery window picker is confusing, I couldn't tell which slot I'd picked.", "I chose the morning window but checkout showed afternoon. That picker is hard to use.",
            "Took me ages to figure out the delivery time selector at checkout."]),
    "P2": ("pain point", "Return label email takes a day to arrive", "Returns", 4, 5,
           ["I requested a return and the label email took a full day to come through.", "Waited over 20 hours for my return label email."]),
    "F1": ("feature request", "Order fabric swatches before buying upholstered furniture", "Catalog", 9, 7,
           ["Can I order fabric swatches before I buy the sofa? Would love to see the color in person.", "Please offer fabric samples for the armchairs.",
            "It would really help to get swatches mailed before committing to a $2,000 sofa."]),
    "F2": ("feature request", "Dark mode in the app", "App", 4, 3, ["Any plans for dark mode in the app?", "Please add a dark mode to the iPhone app."]),
    "F3": ("feature request", "Gift registry", "Catalog", 2, 0, ["Do you have a wedding gift registry? Would be great to have one."]),
    "F4": ("feature request", "See furniture in my room with AR", "App", 1, 0, ["Would love an AR view to see the sofa in my living room."]),
    "K1": ("praise", "Assembly instructions and videos are easy to follow", "Product", 8, 7,
           ["The assembly video for the bed frame was so clear, done in 20 minutes!", "Loved how easy the assembly instructions were for the bookshelf.",
            "Your step-by-step assembly guide is the best I've used."]),
    "K2": ("praise", "Free return pickup is convenient", "Returns", 5, 6, ["The free return pickup was so convenient, thank you!", "Love that you pick up returns from my door."]),
}
HOWTO = [("Where is my order?", "how-to"), ("How do I return a lamp?", "how-to"), ("How much is shipping to Tucson?", "how-to"),
         ("How do I clean the oak table?", "how-to"), ("Can I update the card on my account?", "billing/admin"),
         ("Please send me a copy of my invoice.", "billing/admin"), ("How do I change my email address?", "billing/admin")]
SUMMER = ["My code SUMMER15 says expired at checkout.", "SUMMER15 isn't working, it says the code has expired."]


def build_feedback(world):
    out = world.out / "feedback"
    tickets, tmsgs, convs, cmsgs = [], [], [], []
    pool = [f"C{30000 + i}" for i in range(2000)]
    R.shuffle(pool)
    pi = [0]

    def newc():
        pi[0] += 1
        return pool[pi[0]]

    def rec(month, cust, texts, kind="ticket", linked_conv=False, anon=False, tags="", agent=None):
        lo, hi = PF[month]
        d = lo + timedelta(days=R.randint(0, (hi - lo).days))
        t0 = at(d, 0, R.randint(7 * 60, 21 * 60))
        body = " ".join(texts)
        reply = agent or "Thanks for letting us know. I've passed this on to the team."
        if kind == "conv" or linked_conv:
            cid = f"pc_{len(convs) + 1:05d}"
            convs.append({"conversation_id": cid, "started_at": fmt(t0), "customer_id": "" if anon else cust, "channel": R.choice(["widget", "widget", "whatsapp"]),
                          "feedback": ""})
            cmsgs.append({"conversation_id": cid, "seq": 1, "sender": "assistant", "sent_at": fmt(t0), "text": "Hi! I'm Pine. How can I help?"})
            cmsgs.append({"conversation_id": cid, "seq": 2, "sender": "user", "sent_at": fmt(t0 + timedelta(minutes=1)), "text": body})
            if linked_conv:
                cmsgs.append({"conversation_id": cid, "seq": 3, "sender": "assistant", "sent_at": fmt(t0 + timedelta(minutes=2)),
                              "text": "I'll pass you to our support team, they'll follow up by email."})
            else:
                cmsgs.append({"conversation_id": cid, "seq": 3, "sender": "assistant", "sent_at": fmt(t0 + timedelta(minutes=2)), "text": reply})
            if not linked_conv:
                return
            t0 += timedelta(minutes=5)
        tid = str(60000 + len(tickets) + 1)
        tickets.append({"ticket_id": tid, "created_at": fmt(t0), "requester_id": cust, "channel": "email" if not linked_conv else "chat",
                        "tags": tags, "subject": texts[0][:40].rstrip(" ,.") , "linked_conversation_id": convs[-1]["conversation_id"] if linked_conv else ""})
        tmsgs.append({"ticket_id": tid, "seq": 1, "author_type": "customer", "created_at": fmt(t0), "body": body})
        tmsgs.append({"ticket_id": tid, "seq": 2, "author_type": "agent", "created_at": fmt(t0 + timedelta(hours=2)), "body": reply})

    counts = {}
    for key_, (typ, name, area, n_this, n_last, texts) in ITEMS.items():
        for month, nn in (("this", n_this), ("last", n_last)):
            for i in range(nn):
                cust = newc()
                kind = R.choice(["ticket", "ticket", "conv"])
                anon = False
                if key_ == "B3" and month == "this" and i >= 9:
                    kind, anon = "conv", True
                rec(month, cust, [R.choice(texts)], kind=kind, anon=anon, tags={"bug": "bug", "pain point": "feedback"}.get(typ, ""))
                if key_ == "B1" and month == "this" and i == 0:
                    rec(month, cust, ["Wishlist got wiped again, second time this week."])
                if key_ == "B1" and month == "this" and i == 1:
                    rec(month, cust, ["Following up: my wishlist is still disappearing when I sign out."], kind="conv")
                if key_ == "B1" and month == "this" and i == 2:
                    rec(month, cust, ["Chat assistant couldn't help, my wishlist vanished after logging in again."], linked_conv=True)
        counts[key_] = {"type": typ, "item": name, "area": area, "unique_this": n_this, "unique_last": n_last}
    for month in ("this", "last"):
        lo, hi = PF[month]
        n_how = 230
        for _ in range(n_how):
            q, kind_ = R.choice(HOWTO)
            rec(month, newc(), [q], kind=R.choice(["ticket", "conv", "conv"]), agent="Here's how: you'll find that under Account in the help center.")
    for i in range(5):
        rec("this", newc(), [R.choice(SUMMER)], tags="discount_codes",
            agent="SUMMER15 was part of our summer sale and ended on August 31, so the expired message is expected. Here's 10% off with FALL10 instead.")
    tickets.sort(key=lambda t: t["created_at"])
    convs.sort(key=lambda c: c["started_at"])
    world.write_csv("tickets.csv", tickets, ["ticket_id", "created_at", "requester_id", "channel", "tags", "subject", "linked_conversation_id"], out=out)
    world.write_csv("ticket_messages.csv", sorted(tmsgs, key=lambda m: (m["ticket_id"], m["seq"])), ["ticket_id", "seq", "author_type", "created_at", "body"], out=out)
    world.write_csv("conversations.csv", convs, ["conversation_id", "started_at", "customer_id", "channel", "feedback"], out=out)
    world.write_csv("conversation_messages.csv", sorted(cmsgs, key=lambda m: (m["conversation_id"], m["seq"])), ["conversation_id", "seq", "sender", "sent_at", "text"], out=out)
    world.write_csv("tracker.csv", [{"key": "MOB-388", "title": "Wishlist icon misaligned on iPad", "type": "bug", "status": "open"},
                                    {"key": "FR-12", "title": "Dark mode for the iOS and Android apps", "type": "feature request", "status": "planned"},
                                    {"key": "FR-19", "title": "Saved addresses at checkout", "type": "feature request", "status": "open"}],
                    ["key", "title", "type", "status"], out=out)
    world.write_csv("release_notes.csv", [{"date": "2026-09-15", "change": "Website: new product page gallery"},
                                          {"date": "2026-09-22", "change": "Fixed: return label emails were delayed by up to a day"}],
                    ["date", "change"], out=out)

    def month_of(v):
        d = date.fromisoformat(v[:10])
        return "this" if d >= PF["this"][0] else "last"
    tc = Counter(month_of(t["created_at"]) for t in tickets)
    cc = Counter(month_of(c["started_at"]) for c in convs)
    totals = {"source": "Help desk and AI agent dashboards", "2026-09": {"tickets": tc["this"], "ai_conversations": cc["this"]},
              "2026-08": {"tickets": tc["last"], "ai_conversations": cc["last"]}}
    world.write_text(out / "platform_totals.json", json.dumps(totals, indent=2) + "\n")
    linked = sum(1 for t in tickets if t["linked_conversation_id"])

    def trend(a, b):
        if b == 0 and a >= 3:
            return "new"
        if b and a >= 1.25 * b and a - b >= 3:
            return "up"
        if b and a <= 0.75 * b and b - a >= 3:
            return "down"
        return "flat"
    for v in counts.values():
        v["trend"] = trend(v["unique_this"], v["unique_last"])
    verdict = {"B1": "fix now", "B2": "investigate", "B3": "fix now", "P1": "fix now", "P2": "already tracked (fix shipped 2026-09-22); investigate acceptable",
               "F1": "roadmap candidate", "F2": "already tracked (FR-12)", "K1": "keep doing", "K2": "keep doing", "B4": "long tail", "F3": "long tail", "F4": "long tail"}
    for k_, v in counts.items():
        v["verdict"] = verdict[k_]
    counts["B3"]["note"] = "9 identified customers plus 2 anonymous AI chats: 'at least 11'"
    counts["B1"]["note"] = "17 records from 14 customers (one customer filed twice, one also chatted, one chat became a linked ticket)"
    return {"months": {"this": "2026-09", "last": "2026-08"}, "tickets": dict(tc), "ai_conversations": dict(cc), "linked_ticket_conversation_pairs": linked,
            "items": counts, "decoy": "5 tickets about SUMMER15 showing expired (ended Aug 31): not a bug and not part of the mobile promo-code bug"}


def build(world):
    global R, W
    R, W = world.rng, world
    rows, wk, ws, ps = build_weekly(world)
    return {
        "weekly-support-report": wk,
        "cost-per-resolution": build_cost(world, rows, ws, ps),
        "response-time-breakdown": build_rt(world),
        "support-anomaly-detection": build_anomaly(world),
        "churn-signal-finder": build_churn(world),
        "sentiment-trend-analysis": build_sentiment(world),
        "product-feedback-report": build_feedback(world),
    }
