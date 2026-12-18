"""Score the registered evaluation (seeds 101-103) against EXPECT.md section 2.

Usage: python3 score_dev.py <eval output dir>

Reads summary.jsonl written by run_fixtures.py. "drag" in E3 is the `quad` mechanism
(quadratic drag) of motor.py; the correct C1 outcome there is SELECT quad.
"""
import json
import os
import sys

SEEDS = (101, 102, 103)


def main():
    rows = [json.loads(l) for l in open(os.path.join(sys.argv[1], "summary.jsonl"))]
    rows = [r for r in rows if r["seed"] in SEEDS]
    P = {(r["fixture"], r["seed"]): r["planner"] for r in rows}
    B = {(r["fixture"], r["seed"]): r["baseline"] for r in rows}
    exp = {r["fixture"]: r["expected"] for r in rows}

    def ok(o, fx):
        kind, target = exp[fx]
        v = o["verdict"]
        if kind == "SELECT":
            return v == target
        if kind == "ABSTAIN":
            return v == "ABSTAIN" and set(o.get("alternatives", "").split("|")) == set(target.split("|"))
        if kind == "NONE":
            return v in ("NONE", "ABSTAIN")
        return False

    easy = ["A1", "D2", "B1", "B2", "N1"]
    res = []

    def add(eid, hits, n, need, note=""):
        res.append((eid, hits, n, need, hits >= need, note))

    g = [(f, s) for f in easy for s in SEEDS if (f, s) in P]
    add("E1", sum(P[k]["correct"] for k in g), len(g), 14)
    g = [("D1", s) for s in SEEDS if ("D1", s) in P]
    add("E2", sum(P[k]["verdict"] == "ABSTAIN" and set(P[k]["alternatives"].split("|")) == {"load", "ibias"}
                  for k in g), len(g), 3)
    g = [("C1", s) for s in SEEDS if ("C1", s) in P]
    add("E3", sum(P[k]["verdict"] == "quad" for k in g), len(g), 2,
        "costs " + ",".join(str(P[k]["cost"]) for k in g))
    g = [("C2", s) for s in SEEDS if ("C2", s) in P]
    add("E4", sum(P[k]["verdict"] in ("NONE", "ABSTAIN") for k in g), len(g), 3)
    g = [(f, s) for f in ("A1", "B1", "B2", "N1") for s in SEEDS if (f, s) in P]
    mc = sum(P[k]["cost"] for k in g) / max(1, len(g))
    mb = sum(B[k]["cost"] for k in g) / max(1, len(g))
    res.append(("E5", round(mc, 2), len(g), 6, mc <= 6, "mean cost; rival mean %.2f" % mb))
    wrong = [k for k in P if P[k]["verdict"] not in ("ABSTAIN", "NONE") and not ok(P[k], k[0])]
    add("E6", len(P) - len(wrong), len(P), len(P), "wrong SELECTs: %s" % (wrong or "none"))
    g = [(f, s) for f in easy for s in SEEDS if (f, s) in B]
    add("E7", sum(ok(B[k], k[0]) for k in g), len(g), 14)
    pc = sum(P[k]["correct"] for k in P)
    bc = sum(ok(B[k], k[0]) for k in B)
    res.append(("H", pc, len(P), 21, pc >= 21 and bc <= 15, "rival %d/%d (needs <= 15)" % (bc, len(B))))

    print("id\tvalue\tn\tthreshold\tpass\tnote")
    for eid, v, n, need, passed, note in res:
        print("%s\t%s\t%d\t%s\t%s\t%s" % (eid, v, n, need, "PASS" if passed else "FAIL", note))
    print("per fixture (planner correct / rival correct, cost planner / rival):")
    for f in ["A1", "D1", "D2", "B1", "B2", "C1", "C2", "N1"]:
        ks = [(f, s) for s in SEEDS if (f, s) in P]
        print("  %s  %d/%d  %d/%d  cost %s / %s" % (
            f, sum(P[k]["correct"] for k in ks), len(ks), sum(ok(B[k], f) for k in ks), len(ks),
            ",".join(str(P[k]["cost"]) for k in ks), ",".join(str(B[k]["cost"]) for k in ks)))


if __name__ == "__main__":
    main()
