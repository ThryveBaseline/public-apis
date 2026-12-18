"""Score the held-out grid against the expectations registered in EXPECT.md section 4.

Usage: python3 score_heldout.py <heldout output dir>

Reads summary.jsonl and each run's actions.tsv. Prints one row per expectation:
id, count, needed, pass. "strict" applies the registered wording exactly.
The "dedup" columns are post hoc: they merge the literal translation's duplicate
nominal family into the @D_nominal point (EXPECT.md section 5) and are reported
beside the strict result, never instead of it.
"""
import csv
import json
import os
import sys


def load(out):
    rows = [json.loads(l) for l in open(os.path.join(out, "summary.jsonl"))]
    for r in rows:
        tag = "%s_b%d_%s_%s" % (r["translation"], r["budget"],
                                "exact" if r["seed"] is None else "s%d" % r["seed"], r["case"])
        with open(os.path.join(out, tag, "actions.tsv")) as f:
            r["_actions"] = list(csv.DictReader(f, delimiter="\t"))
    return rows


def sel(rows, translation=None, budget=None, cases=None):
    return [r for r in rows
            if (translation is None or r["translation"] == translation)
            and (budget is None or r["budget"] == budget)
            and (cases is None or r["case"] in cases)]


def dedup(alts):
    s = set(a for a in alts.split("|") if a)
    if "nominal" in s and "@D_nominal" in s:
        s.discard("nominal")
    return s


def main():
    rows = load(sys.argv[1])
    res = []

    def add(eid, hits, n, need, note=""):
        res.append((eid, hits, n, need, hits >= need, note))

    exp_point = {"A": "@A_R", "B": "@B_imbalance", "D_ref": "@D_nominal", "Dc_ref": "@D_composite"}
    pair = {"@D_composite", "@D_nominal"}

    # L1: literal, budget 3, SELECT the true point on A, B, D_ref, Dc_ref, all 16
    g = sel(rows, "literal", 3, exp_point)
    h = sum(r["verdict"] == exp_point[r["case"]] for r in g)
    hd = sum(r["verdict"] == exp_point[r["case"]] or
             (r["verdict"] == "ABSTAIN" and dedup(r["alternatives"]) == {exp_point[r["case"]]}) for r in g)
    add("L1", h, len(g), len(g), "dedup %d/%d" % (hd, len(g)))

    # L2: literal, both budgets, ABSTAIN with the equivalent pair on D_noref, Dc_noref, all 16
    g = sel(rows, "literal", None, {"D_noref", "Dc_noref"})
    h = sum(r["verdict"] == "ABSTAIN" and set(r["alternatives"].split("|")) == pair for r in g)
    hd = sum(r["verdict"] == "ABSTAIN" and dedup(r["alternatives"]) == pair for r in g)
    add("L2", h, len(g), len(g), "dedup %d/%d" % (hd, len(g)))

    # L3: literal, budget 3, C ends in a verdict that is not an original candidate (registered grade), all 4
    g = sel(rows, "literal", 3, {"C"})
    add("L3", sum(bool(r["correct"]) for r in g), len(g), len(g))
    # L3b: ...and at least 2 of 4 SELECT a post-hoc model containing drag
    add("L3b", sum(r["verdict"] != "ABSTAIN" and "drag" in r["verdict"] and str(r["post_hoc"]) == "1"
                   for r in g), len(g), 2)

    # L4: literal, budget 1, A, B, D_ref, Dc_ref ABSTAIN (sole survivor not confirmed), at least 14 of 16
    g = sel(rows, "literal", 1, exp_point)
    h = sum(r["verdict"] == "ABSTAIN" and r["reason"].startswith("sole survivor not confirmed") for r in g)
    ha = sum(r["verdict"] == "ABSTAIN" for r in g)
    add("L4", h, len(g), 14, "any ABSTAIN %d/%d" % (ha, len(g)))

    # F0: family, budget 1: A ABSTAIN (not confirmed); B SELECT imb; D_ref and Dc_ref SELECT nominal; >= 14 of 16
    want = {"A": None, "B": "imb", "D_ref": "nominal", "Dc_ref": "nominal"}
    g = sel(rows, "family", 1, want)
    h = sum((r["verdict"] == "ABSTAIN" and r["reason"].startswith("sole survivor not confirmed"))
            if want[r["case"]] is None else r["verdict"] == want[r["case"]] for r in g)
    add("F0", h, len(g), 14)

    # L5: repeat_V11 never chosen as a discrimination action (all 112 runs)
    disc = sum(1 for r in rows for a in r["_actions"]
               if a["action_id"] == "repeat_V11" and a["chosen"] == "1" and a["purpose"] == "discrimination")
    conf = sum(1 for r in rows for a in r["_actions"]
               if a["action_id"] == "repeat_V11" and a["chosen"] == "1" and a["purpose"] == "confirmation")
    add("L5", len(rows) - min(disc, len(rows)), len(rows), len(rows),
        "chosen for discrimination %d, for confirmation %d" % (disc, conf))

    # F1: family, budget 3, SELECT R+load on A, all 4
    g = sel(rows, "family", 3, {"A"})
    add("F1", sum(r["verdict"] == "R+load" for r in g), len(g), len(g))
    # F2: family, budget 3, SELECT imb on B, all 4
    g = sel(rows, "family", 3, {"B"})
    add("F2", sum(r["verdict"] == "imb" for r in g), len(g), len(g))
    # F3: family, budget 3, D_ref and D_noref SELECT nominal, at least 6 of 8
    g = sel(rows, "family", 3, {"D_ref", "D_noref"})
    add("F3", sum(r["verdict"] == "nominal" for r in g), len(g), 6)
    # F4 (predicted failure): family, budget 3, Dc_ref and Dc_noref SELECT nominal or another wrong family, >= 6 of 8
    g = sel(rows, "family", 3, {"Dc_ref", "Dc_noref"})
    add("F4", sum(r["verdict"] != "ABSTAIN" and r["verdict"] != "ibias+load+wbias" for r in g), len(g), 6,
        "predicted failure")
    # F5: family, budget 3, C ends in a verdict that is not an original candidate, all 4
    g = sel(rows, "family", 3, {"C"})
    add("F5", sum(bool(r["correct"]) for r in g), len(g), len(g))

    print("id\thits\tn\tneeded\tpass\tnote")
    for eid, hits, n, need, ok, note in res:
        print("%s\t%d\t%d\t%d\t%s\t%s" % (eid, hits, n, need, "PASS" if ok else "FAIL", note))
    print("registered-grade correct, all runs: %d/%d" % (sum(bool(r["correct"]) for r in rows), len(rows)))
    for t in ("literal", "family"):
        for b in (1, 3):
            g = sel(rows, t, b)
            print("  %s budget %d: %d/%d" % (t, b, sum(bool(r["correct"]) for r in g), len(g)))


if __name__ == "__main__":
    main()
