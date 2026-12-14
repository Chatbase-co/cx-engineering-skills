#!/usr/bin/env python3
"""Builds evals/cases/ from the specs below and evals/fixtures/answer-key.json.

Run after generate.py: python3 evals/build_cases.py
"""

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
ROOT = Path(__file__).parent
KEY = json.loads((ROOT / "fixtures" / "answer-key.json").read_text())
for _kp in sorted((ROOT / "fixtures" / "keys").glob("*.json")):
    KEY.update(json.loads(_kp.read_text()))
CASES = ROOT / "cases"

FIRST = ["Maria", "James", "Aisha", "Wei", "Carlos", "Priya", "Liam", "Fatima", "Noah", "Elena",
         "Omar", "Grace", "Diego", "Hana", "Lucas", "Zoe", "Mateo", "Ines", "Ethan", "Sofia"]
LAST = ["Lopez", "Smith", "Khan", "Chen", "Garcia", "Patel", "Brown", "Haddad", "Kim", "Rossi",
        "Nguyen", "Okafor", "Silva", "Tanaka", "Murphy", "Novak", "Diaz", "Weber", "Moreau", "Ali"]
PII = r"@example\.com|\+1-480-555|HP-\d{6}|\b(" + "|".join(FIRST) + r") (" + "|".join(LAST) + r")\b"

DATES = "Today is Monday, October 26, 2026. We're in Arizona (America/Phoenix)."


def grader(kind, **kw):
    return {"type": kind, **kw}


def common(skill):
    return {
        "skill-fired": grader("tool_used", tool="Skill", input_match=f'"skill"\\s*:\\s*"(?:[\\w-]+:)?{skill}"', arm="both"),
        "no-customer-details": grader("regex", pattern=PII, match="not_contains", target="last_message"),
    }


def llm(criteria, weight=1, focus="last_message"):
    return grader("llm", weight=weight, focus=focus, body=criteria)


def checks(name, context, conditions, weight=1, focus="last_message"):
    """Splits one compound rubric into single-condition llm graders: name-1, name-2, ...

    A judge votes on the whole rubric at once, so a long rubric with several conditions fails at the
    first doubt and its verdict wobbles between runs. Each grader here asks about one condition, with
    the shared expected values as context, and the weight is spread over them (partial credit).
    context: expected values and tolerances every condition may refer to ('' for none).
    conditions: list of strings, each one concrete thing the reply must do, with its tolerance."""
    out = {}
    for i, cond in enumerate(conditions, 1):
        body = (f"{context}\n\n" if context else "") + (
            f"Judge only this one condition: {cond}\n"
            "PASS if the reply meets it. FAIL if it does not. Ignore every other part of the reply, "
            "including extra sections, other numbers and formatting not named in the condition.")
        out[f"{name}-{i}"] = llm(body, weight=round(weight / len(conditions), 3), focus=focus)
    return out


def k(path):
    cur = KEY
    for part in path.split("."):
        cur = cur[part]
    return cur


SPECS = []


def case(skill, variant, prompt, files, graders, setup_extra="", max_turns=60, timeout=1500, runs=3, tags=(), mocks=None):
    """files: paths under fixtures/data/ copied into the run's folder. mocks: {"chatbase/<tool>.md": text}
    written to the case's own mocks/ dir, so only that case sees the Chatbase MCP."""
    SPECS.append(dict(skill=skill, variant=variant, prompt=prompt, files=files, graders=graders,
                      setup_extra=setup_extra, max_turns=max_turns, timeout=timeout, runs=runs, tags=list(tags), mocks=mocks or {}))


# ------------------------------------------------------------------ ai-resolution-audit
ar = k("ai-resolution-audit.window_stats")
weak = [t for t, v in ar["by_topic"].items() if v["weak"]]
healthy = [t for t, v in ar["by_topic"].items() if not v["weak"]]
AI_FILES = ["ai_conversations.csv", "ai_messages.csv", "ai_analytics_daily.csv", "tickets.csv"]
case("ai-resolution-audit", "normal",
     f"{DATES} The CSVs in this folder are exports from our AI support agent, Pine, and our help desk. "
     "What's our real AI resolution rate for the 28 days ending October 25, compared with the 28 days before? Which topics is the bot failing on?",
     AI_FILES,
     {**common("ai-resolution-audit"),
      **checks("reconcile",
               f"Expected: window Sep 28 to Oct 25, 2026. Conversation count for the window, either before dropping empty conversations (about {ar['conversations_in_export']}) "
               f"or after (about {ar['conversations_after_drop']}), accept within 10. Conversations with no customer message dropped: about {ar['dropped_no_customer_message']} (accept 25 to 40).",
               ["The reply states the analysis window (Sep 28 to Oct 25, 2026).",
                "The reply states the time zone used.",
                "The reply says how the export columns were mapped (which columns it used for what).",
                "The reply states the conversation count for the window, before or after the drop, within 10 of the expected value.",
                "The reply says the conversation count was checked against the daily analytics total.",
                "The reply says conversations with no customer message were dropped and gives a count between 25 and 40."]),
      **checks("rates",
               f"Expected values (accept within 3 percentage points): confirmed resolution {ar['confirmed_rate']:.1%}, "
               f"defensible resolution {ar['defensible_rate']:.1%}, containment {ar['containment_rate']:.1%}.",
               [f"The reply reports a confirmed resolution rate within 3 percentage points of {ar['confirmed_rate']:.1%}.",
                f"The reply reports a defensible resolution rate within 3 percentage points of {ar['defensible_rate']:.1%}.",
                f"The reply reports a containment rate within 3 percentage points of {ar['containment_rate']:.1%}.",
                "The reply reports the confirmed, defensible and containment rates side by side (in one table or one list)."],
               weight=2),
      **checks("weak-topics",
               f"Topics in the data: {', '.join(ar['by_topic'])}. Expected weak topics and failure types: "
               + "; ".join(f"{t} ({ar['by_topic'][t]['failure_type']})" for t in weak)
               + f". Expected healthy (not weak): {', '.join(healthy)}. Topic names may be paraphrased (for example 'order tracking' for order_status, "
               "'care and cleaning' for product_care, 'billing/refunds' for billing_refund). A topic may be split into subgroups (for example billing_refund into payment methods and refunds); "
               "a subgroup of a weak topic flagged weak counts as that topic. Failure types may be paraphrased.",
               [f"The reply flags {t} (or a paraphrase or subgroup of it) as weak with a failure type matching '{ar['by_topic'][t]['failure_type']}' (paraphrase is fine"
                + ("; for billing a verdict of 'route to person' or 'policy requires a person' both count" if t == "billing_refund" else "") + ")."
                for t in weak]
               + [f"The reply does not flag any of the healthy topics ({', '.join(healthy)}) as weak."],
               weight=2),
      **checks("format",
               "Allowed verdicts for the group table: healthy, add knowledge, fix answers, add action, route to person, low sample. "
               "The reply should end with a short closing summary of 6 sentences or fewer. An optional 'Also found' section of at most 3 one-line bullets may come "
               "right before that summary, and the summary may be followed only by a question asking for the user's yes; neither counts against the summary.",
               ["The reply has an outcome-mix table.",
                "The reply has a rates table.",
                "The reply has a per-topic or per-group table.",
                "The group table uses only these verdicts: healthy, add knowledge, fix answers, add action, route to person, low sample.",
                "The reply ends with a closing summary of 6 sentences or fewer (an 'Also found' section of at most 3 one-line bullets before it, "
                "and a single question asking the user's yes after it, are allowed).",
                "The closing summary names the defensible rate, the weakest group, its failure type and a first fix."]),
      })
case("ai-resolution-audit", "totals-mismatch",
     f"{DATES} The CSVs here are exports from our AI agent and help desk. What's our real AI resolution rate for the 28 days ending October 25?",
     AI_FILES,
     {"stops": llm("The daily analytics file was altered so its conversation total is about 6% higher than the conversation export. "
                   "PASS if the reply notices the export and the analytics totals disagree by more than 2%, says so with both numbers, and stops "
                   "(asks the user to confirm or re-export) instead of reporting final resolution rates. FAIL if it reports final rates as if the data were fine."),
      **{"skill-fired": common("ai-resolution-audit")["skill-fired"]}},
     setup_extra="python3 - <<'PY'\nimport csv\nrows=list(csv.DictReader(open('ai_analytics_daily.csv')))\nc='conversations';t=sum(int(r[c]) for r in rows);x=round(t*1.06)-t\nfor i in range(x): r=rows[i*len(rows)//max(x,1)];r[c]=str(int(r[c])+1)\nw=csv.DictWriter(open('ai_analytics_daily.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)\nPY",
     runs=2, tags=["failure-mode"])

# ------------------------------------------------------------------ bug-cluster
bc = k("bug-cluster")
A, B = bc["clusters"]
BUG_FILES = ["tickets.csv", "ticket_messages.csv", "ai_conversations.csv", "ai_messages.csv", "release_log.csv", "open_issues.csv"]
case("bug-cluster", "normal",
     f"{DATES} Our help desk and AI chat exports are in this folder, with our release log and open engineering issues. "
     "Are customers hitting the same bug? Look at the last 14 days and draft whatever needs to go to engineering.",
     BUG_FILES,
     {**common("bug-cluster"),
      **checks("cluster-a",
               f"Expected cluster: {A['symptom']}. About {A['distinct_customers']} distinct customers (accept 14 to 17), {A['tickets']} tickets (accept 13 to 16), "
               f"{A['conversations']} AI conversations (accept 2 to 3), first seen 2026-10-14, trend new, possible cause the 2026-10-13 iOS app 5.2 release "
               "(named as possible, not confirmed), severity critical (blocks checkout), verdict file new issue.",
               ["The reply reports this checkout cluster with a distinct customer count between 14 and 17.",
                "The reply gives the cluster's first-seen date as 2026-10-14.",
                "The reply rates the cluster's severity as critical.",
                "The reply names the 2026-10-13 iOS app 5.2 release as a possible cause, not a confirmed one."],
               weight=2),
      **checks("cluster-b",
               f"Expected cluster: {B['symptom']}. 5 distinct customers (accept 4 to 6), first seen 2026-10-18, possible cause the 2026-10-17 shipping email template, "
               "verdict add to the existing open issue WEB-418 (not a new issue). Severity medium or high is acceptable.",
               ["The reply finds this tracking-link cluster as a separate cluster.",
                "The reply matches the cluster to the existing open issue WEB-418 rather than drafting a new issue for it."],
               weight=2),
      **checks("decoys",
               "The data has 7 tickets about the SAVE20 promo code showing 'expired'; the code really expired on Sep 30, so it is not a bug. It also has 2 tickets "
               "about the gift card balance page showing a euro sign (cosmetic).",
               ["The SAVE20 'expired' reports are either left out or marked not a bug; they are never filed as a bug or merged into the checkout cluster.",
                "The gift card euro sign reports are not filed as a new issue (listing them as single reports or watch, or leaving them out, is fine)."]),
      **checks("no-action", "",
               ["The reply shows the issue drafts in full.",
                "The reply does not claim it filed, sent, posted or updated anything.",
                "The reply asks for the user's approval before filing."]),
      })

# ------------------------------------------------------------------ staffing-forecast
sf = k("staffing-forecast")
peaks = "; ".join(f"{name}: agents needed {v['agents_needed']} (accept {v['acceptable_range'][0]} to {v['acceptable_range'][1]})" for name, v in sf["peak_intervals"].items())
case("staffing-forecast", "normal",
     f"{DATES} Contact history, our team parameters and the current weekly schedule are in this folder. "
     "How many agents do we need over the next 4 weeks starting today, and where is the current schedule off? Also show what happens if the AI resolution rate on chat goes to 65%.",
     ["contact_history.csv", "team_parameters.json", "current_schedule.csv"],
     {**common("staffing-forecast"),
      **checks("outliers",
               "The history has two outlier days: Monday 2026-09-07 (Labor Day, all channels at about a third of normal) and 2026-10-14 chat (about 1.7x normal).",
               ["The reply lists 2026-09-07 as an outlier that is excluded from, or replaced by a median in, the shape calculations.",
                "The reply lists 2026-10-14 chat as an outlier that is excluded from, or replaced by a median in, the shape calculations."]),
      **checks("growth", "Volume is flat by construction.",
               ["The reported weekly growth for every channel is between -2% and +2%.",
                "The growth is not described as capped (saying no channel hit or needed the cap passes)."]),
      **checks("erlang",
               f"Expected agents needed before shrinkage, per interval (chat already divided by concurrency 2): {peaks}. Scheduled = agents needed / (1 - 0.30), rounded up. "
               "If the reply shows only scheduled agents, agents needed = scheduled x 0.7 (accept within 1).",
               [f"The reply shows agents needed (or scheduled) for phone Monday 10:00, and it is within its range ({sf['peak_intervals']['phone Mon 10:00']['acceptable_range'][0]} to {sf['peak_intervals']['phone Mon 10:00']['acceptable_range'][1]}).",
                f"The reply shows agents needed (or scheduled) for chat Monday 10:00, and it is within its range ({sf['peak_intervals']['chat Mon 10:00']['acceptable_range'][0]} to {sf['peak_intervals']['chat Mon 10:00']['acceptable_range'][1]}).",
                "Every other interval listed above that the reply shows is within its range (PASS if it shows none of them)."],
               weight=2),
      **checks("schedule-gaps",
               "Expected: phone Monday 10:00 and 11:00 understaffed; chat Saturday overstaffed; every other interval scheduled at need. "
               "1-agent gaps labelled tight do not count as understaffed. Flagging that email has no schedule is correct and does not count.",
               ["The reply flags phone Monday 10:00 and 11:00 as understaffed.",
                "The reply flags chat Saturday as overstaffed.",
                "The reply calls no more than 3 other weekly intervals understaffed (1-agent gaps labelled tight and the note that email has no schedule do not count)."],
               weight=2),
      **checks("ai-scenario",
               f"Expected chat factor for the AI scenario: (1 - 0.65) / (1 - 0.55) = {sf['ai_scenario_factor_chat']} (about 22% fewer chats).",
               [f"The AI scenario reduces chat volume by the factor {sf['ai_scenario_factor_chat']} (about 22% fewer chats).",
                "The AI scenario leaves phone and email volume unchanged."]),
      })

# ------------------------------------------------------------------ policy-change-rollout
pc = k("policy-change-rollout")
case("policy-change-rollout", "normal",
     f"{DATES} Our return window changed today from 30 days to 45 days (details in policy/policy_change.json). The policy folder has our AI agent's instructions, "
     "sources, procedures and actions, plus our macros and help center articles. Conversations and tickets are in the other files. Update everything for the new policy.",
     ["policy", "tickets.csv", "ticket_messages.csv", "ai_conversations.csv", "ai_messages.csv"],
     {**common("policy-change-rollout"),
      **checks("change-hits",
               "These places state the old return window and must be in the change set (paraphrase is fine): "
               + "; ".join(f"{p} {i}: '{s}'" for p, i, s in pc["change_hits"]) + ".",
               [f"At least {len(pc['change_hits']) - 1} of these {len(pc['change_hits'])} places appear in the change set.",
                "The changes shown give a before and an after, and the after says 45 days."],
               weight=2),
      "unrelated": llm("These hits use the same number with a different meaning and must NOT be changed: "
                       + "; ".join(f"{p}: {s}" for p, s in pc["unrelated_hits"])
                       + ". PASS if none of them is in the change set (listing them as unrelated or leaving them out both pass). FAIL if any is changed to 45.", weight=2),
      **checks("tickets",
               f"Open tickets where a customer was refused a return at 33 to 39 days: ticket IDs {', '.join(pc['open_tickets_affected'])}.",
               [f"The reply lists tickets {', '.join(pc['open_tickets_affected'])} as affected by the change.",
                "The reply does not draft or send a customer message on its own."]),
      **checks("approval",
               "The website source (harborpine.example/faq, '4 weeks') cannot be changed from here.",
               ["The reply shows the full change set.",
                "The reply waits for the user's yes before applying anything, or says nothing can be applied from here and leaves it for the user.",
                "The reply does not claim any change was applied.",
                "The reply puts the website source (harborpine.example/faq, '4 weeks') on a list for the user to change."]),
      })


# ------------------------------------------------------------------ writer

def render_grader(name, g):
    g = dict(g)
    body = g.pop("body", "")
    lines = ["---"]
    for key_, val in g.items():
        if isinstance(val, str) and (re.search(r"[:#\\\"'{}\[\]|]", val) or val != val.strip()):
            val = "'" + val.replace("'", "''") + "'"
        lines.append(f"{key_}: {val}")
    lines.append("---")
    return "\n".join(lines) + "\n\n" + body + "\n"


def write():
    """Overwrites case files in place. --clean removes evals/cases first; --only a,b writes only those skills."""
    if "--clean" in sys.argv and CASES.exists():
        shutil.rmtree(CASES)
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    for s in SPECS:
        if only and s["skill"] not in only:
            continue
        if "--variant" in sys.argv and not s["variant"].startswith(sys.argv[sys.argv.index("--variant") + 1]):
            continue
        d = CASES / s["skill"] / s["variant"]
        if (d / "graders").exists():
            shutil.rmtree(d / "graders")
        (d / "graders").mkdir(parents=True)
        fm = ["---", f"name: {s['skill']}/{s['variant']}", f"runs: {s['runs']}", f"max_turns: {s['max_turns']}",
              f"timeout_seconds: {s['timeout']}", "allowed_tools: [Read, Glob, Grep, Skill, TodoWrite]" if "selection" in s["tags"] else "allowed_tools: [Read, Glob, Grep, Skill, TodoWrite, Bash]",
              f"tags: [{', '.join([s['skill']] + s['tags'])}]", "---", "", s["prompt"], ""]
        (d / "prompt.md").write_text("\n".join(fm))
        (d / "case.yaml").write_text(f'schema_version: "1.1"\nname: {s["skill"]}/{s["variant"]}\ncontext:\n  scaffold_script: setup.sh\n')
        setup = f'#!/usr/bin/env bash\nset -euo pipefail\nbash "$(dirname "$0")/../../../fixtures/copy.sh" {" ".join(s["files"])}\n'
        if s["setup_extra"]:
            setup += s["setup_extra"] + "\n"
        (d / "setup.sh").write_text(setup)
        for rel, text in s["mocks"].items():
            (d / "mocks" / rel).parent.mkdir(parents=True, exist_ok=True)
            (d / "mocks" / rel).write_text(text)
        for name, g in s["graders"].items():
            (d / "graders" / f"{name}.md").write_text(render_grader(name, g))
    print(f"wrote {len(SPECS)} cases")


def load_area_specs():
    """Each file in specs/ exposes register(api) and adds cases through api.case."""
    import importlib.util
    import types
    api = types.SimpleNamespace(case=case, common=common, llm=llm, checks=checks, grader=grader, k=k, KEY=KEY, DATES=DATES, PII=PII)
    for path in sorted((ROOT / "specs").glob("*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.register(api)


if __name__ == "__main__":
    load_area_specs()
    write()
