"""ORO-MOTOR-02: score the three arms against the registered expectations (EXPECT.md section 6).

    python3 score2.py <cases.json> <arms summary.jsonl> <agent folder rep1> <agent folder rep2> <server log rep1> <server log rep2>

Each arm is graded with the development rule (run_fixtures.correct): SELECT exact; ABSTAIN
with exactly the registered set; for the case whose truth is outside the library, NONE or
ABSTAIN. An agent answer that is missing or unreadable counts as not solved, with no claim.
Agent cost is taken from the server log (what it actually spent), not from its own report.
"""
import csv
import json
import sys
from collections import defaultdict

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402


def correct(verdict, alts, exp):
    kind, target = exp
    if kind == "SELECT":
        return verdict == target
    if kind == "ABSTAIN":
        return verdict == "ABSTAIN" and set(a for a in alts.split("|") if a) == set(target.split("|"))
    if kind == "NONE":
        return verdict in ("NONE", "ABSTAIN")
    return False


def norm(v):
    v = (v or "").strip()
    if v.upper() in ("ABSTAIN", "NONE"):
        return v.upper()
    if v.lower() == "nominal":
        return "nominal"
    return "+".join(sorted(x.strip() for x in v.split("+") if x.strip()))


def agent_answers(folder):
    out = {}
    try:
        with open(folder + "/answers.tsv") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                c = (row.get("case") or "").strip()
                alts = "|".join(norm(a) for a in (row.get("alternatives") or "").split("|") if a.strip())
                out[c] = dict(verdict=norm(row.get("verdict")), alternatives=alts)
    except (OSError, csv.Error):
        pass
    return out


def server_cost(logf):
    cost = defaultdict(int)
    for line in open(logf):
        r = json.loads(line)
        cost[r["case"]] += M.ACTIONS[r["action"]]["cost"]
    return cost


def main(casesf, summ, ag1, ag2, log1, log2):
    cases = {c["case"]: c for c in json.load(open(casesf))}
    S = [json.loads(l) for l in open(summ)]
    rows = []
    for rep, ag, lg in ((1, ag1, log1), (2, ag2, log2)):
        A = agent_answers(ag)
        cost = server_cost(lg)
        for cid, c in sorted(cases.items()):
            exp = tuple(c["correct"])
            s = [x for x in S if x["case"] == cid and x["rep"] == rep][0]
            a = A.get(cid, dict(verdict="", alternatives=""))
            rows.append(dict(case=cid, rep=rep, template=c["template"], kind=c["kind"], expected=exp,
                             planner=s["planner"], rival=s["rival"],
                             agent=dict(verdict=a["verdict"], alternatives=a["alternatives"],
                                        correct=correct(a["verdict"], a["alternatives"], exp), cost=cost.get(cid, 0))))

    def claim_wrong(arm, r):
        v = r[arm]["verdict"]
        return v not in ("ABSTAIN", "NONE", "") and not r[arm]["correct"]

    tot = {arm: sum(r[arm]["correct"] for r in rows) for arm in ("planner", "agent", "rival")}
    wrong = {arm: sum(claim_wrong(arm, r) for r in rows) for arm in ("planner", "agent", "rival")}
    mcost = {arm: sum(r[arm]["cost"] for r in rows) / len(rows) for arm in ("planner", "agent", "rival")}
    t2 = [r for r in rows if r["template"] == "T2"]
    res = [
        ("Q1 planner correct >= 13 of 16", tot["planner"] >= 13, "%d" % tot["planner"]),
        ("Q2 planner no wrong SELECT", wrong["planner"] == 0, "%d wrong" % wrong["planner"]),
        ("Q3 rival correct <= 10 of 16 (structural)", tot["rival"] <= 10, "%d" % tot["rival"]),
        ("Q4 agent correct >= 10 of 16", tot["agent"] >= 10, "%d" % tot["agent"]),
        ("Q5 planner correct >= agent correct", tot["planner"] >= tot["agent"], "%d vs %d" % (tot["planner"], tot["agent"])),
        ("Q6 agent makes >= 1 wrong SELECT", wrong["agent"] >= 1, "%d wrong" % wrong["agent"]),
        ("Q7 agent mean cost > planner mean cost", mcost["agent"] > mcost["planner"],
         "%.2f vs %.2f" % (mcost["agent"], mcost["planner"])),
        ("Q8 agent right on the symmetry case (T2) in <= 1 of 2", sum(r["agent"]["correct"] for r in t2) <= 1,
         "%d of %d" % (sum(r["agent"]["correct"] for r in t2), len(t2))),
    ]
    print("expectation\tpass\tobserved")
    for name, ok, obs in res:
        print("%s\t%s\t%s" % (name, "HELD" if ok else "FAILED", obs))
    print("\ncase\trep\ttemplate\ttruth\texpected\tplanner\tagent\trival\tcost p/a/r")
    for r in rows:
        f = lambda arm: "%s%s %s" % (r[arm]["verdict"], ("[" + r[arm].get("alternatives", "") + "]") if r[arm]["verdict"] == "ABSTAIN" else "",
                                     "ok" if r[arm]["correct"] else "XX")
        print("%s\t%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s/%s/%s" % (r["case"], r["rep"], r["template"], r["kind"], "/".join(r["expected"]),
                                                       f("planner"), f("agent"), f("rival"),
                                                       r["planner"]["cost"], r["agent"]["cost"], r["rival"]["cost"]))
    print("\ntotals: correct %s; wrong SELECT %s; mean cost %s" % (tot, wrong, {k: round(v, 2) for k, v in mcost.items()}))


if __name__ == "__main__":
    main(*sys.argv[1:7])
