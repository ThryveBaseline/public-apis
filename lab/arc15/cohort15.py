"""ARC-15, descriptive tables by cohort and by author. Not registered: written and committed while the registered run was in progress and before any
outcome of it had been looked at. python3 -s cohort15.py <analysis15.json> <blind folder>

It reads the registered analysis file and recomputes nothing in it. The one thing it computes is how alike the blind quantities are to one another,
from their formulas alone: the squared correlation of two quantities as functions on the box (so up to scale and offset), each at the middle of its
parameter's range. Quantities joined by a chain of pairs at 0.95 or more are counted as one idea."""
import json
import sys

import numpy as np

import build15 as B
import tool15 as T

R = json.load(open(sys.argv[1])); ST = R["streams"]; META = {s["name"]: s for s in R["meta"]["streams"]}; MODES = R["meta"]["modes"]; BL = R["blind"]["kept"]
IDENT, GAIN, LOSS, ALIKE = 0.98, 0.10, -0.05, 0.95
REACH = ("term", "family")


def rows():
    """one row for each blind kind and mode"""
    out = []
    for sn, s in META.items():
        if s.get("cohort"):
            for k, c in zip(s["kinds"], s["cls"]):
                if c == "blind":
                    for mode in MODES:
                        g = ST[sn][mode]["groups"][k]; r = ST[sn][mode]["right"].get(k); iv = g["diff_out"]["INV-BASE"]
                        ag = 0.0 if not r else float(np.median([x["box"] for x in r])) if BL[k]["ranged"] else min(x["box"] for x in r)
                        out.append({"kind": k, "author": int(k[1]), "cohort": s["cohort"], "mode": mode, "class": BL[k]["class"], "gain": iv[0], "lo": iv[1], "hi": iv[2], "agree": ag, "n": g["n"],
                                    "base": g["BASE"]["out"], "inv": g["INV"]["out"], "orc": g["ORC"]["out"], "big": g["BIG"]["out"], "ll_worse": g["INV"]["ll"] > g["BASE"]["ll"], "member": r[0]["member"] if r else "-"})
    return out


def summary(rs, label):
    if not rs:
        return
    print(f"  {label:<26} kind-modes {len(rs):>3} | mean gain {np.mean([r['gain'] for r in rs]):+.3f} | gain >= {GAIN} with interval above zero {sum(r['gain'] >= GAIN and r['lo'] > 0 for r in rs):>2} | gain <= {LOSS} {sum(r['gain'] <= LOSS for r in rs):>2} "
          f"| identified {sum(r['agree'] >= IDENT for r in rs):>2} | log loss outside worse {sum(r['ll_worse'] for r in rs):>2} | mean BASE {np.mean([r['base'] for r in rs]):.3f} BIG {np.mean([r['big'] for r in rs]):.3f} INV {np.mean([r['inv'] for r in rs]):.3f} ORC {np.mean([r['orc'] for r in rs]):.3f}")


def ideas(folder):
    """clusters of blind quantities that are the same function on the box up to scale and offset, among every quantity the build kept"""
    laws = [k for k in B.load_blind(folder) if k[0] in BL]; mid = lambda d: B.blind_dials(d)[len(B.blind_dials(d)) // 2]  # noqa: E731
    U = B.unit(np.array([B.blind_raw(fn, mid(d))(T.REF) for _, fn, d in laws])); C = (U @ U.T) ** 2; n = len(laws); root = list(range(n))

    def find(i):
        while root[i] != i:
            i = root[i]
        return i
    for i in range(n):
        for j in range(i):
            if C[i, j] >= ALIKE:
                root[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(laws[i][0])
    pairs = sorted(((float(C[i, j]), laws[j][0], laws[i][0]) for i in range(n) for j in range(i) if C[i, j] >= 0.8), reverse=True)
    return list(groups.values()), pairs


if __name__ == "__main__":
    rs = rows(); cohorts = sorted({r["cohort"] for r in rs})
    print(f"blind kinds kept: {len(BL)}; dropped by the build: {R['meta'].get('blind_dropped')}")
    print("\nclass by cohort (kinds): " + "; ".join(f"{c}: " + ", ".join(f"{cl} {len({r['kind'] for r in rs if r['cohort'] == c and r['class'] == cl})}" for cl in ("language", "term", "family", "near", "beyond")) for c in cohorts))
    for mode in MODES:
        print(f"\n== {mode}")
        for c in cohorts + ["every cohort"]:
            sel = [r for r in rs if r["mode"] == mode and (c == "every cohort" or r["cohort"] == c)]; print(f" {c}")
            summary(sel, "all kinds")
            summary([r for r in sel if r["class"] in REACH], "within reach")
            summary([r for r in sel if r["class"] == "near"], "near")
            summary([r for r in sel if r["class"] == "beyond"], "beyond")
            summary([r for r in sel if r["class"] == "language"], "language")
    print("\nby author: kinds, and for each mode the mean gain, how many gained (interval above zero), how many are identified")
    for a in sorted({r["author"] for r in rs}):
        sel = [r for r in rs if r["author"] == a]
        print(f"  author {a} ({sel[0]['cohort']}): {len({r['kind'] for r in sel})} kinds, classes {sorted(BL[k]['class'] for k in {r['kind'] for r in sel})} | " +
              " | ".join(f"{m}: {np.mean([r['gain'] for r in sel if r['mode'] == m]):+.3f}, {sum(r['gain'] >= GAIN and r['lo'] > 0 for r in sel if r['mode'] == m)} gained, {sum(r['agree'] >= IDENT for r in sel if r['mode'] == m)} identified" for m in MODES))
    groups, pairs = ideas(sys.argv[2])
    print(f"\nideas: {len(BL)} kept quantities in {len(groups)} groups at {ALIKE}")
    coh = {r["kind"]: r["cohort"] for r in rs}
    for c in cohorts:
        gs = [g for g in groups if any(coh[k] == c for k in g)]; print(f"  {c}: {sum(coh[k] == c for g in groups for k in g)} quantities in {len(gs)} groups")
    print("  groups of more than one: " + str([g for g in groups if len(g) > 1]))
    print("  pairs at 0.8 or more: " + ", ".join(f"{a}~{b} {v:.3f}" for v, a, b in pairs))
    gained = {}
    for g in groups:
        for m in MODES:
            if any(r["gain"] >= GAIN and r["lo"] > 0 for r in rs if r["kind"] in g and r["mode"] == m):
                gained.setdefault(m, []).append(g[0])
    print("  groups with a member that gained: " + "; ".join(f"{m}: {len(v)} of {len(groups)}" for m, v in gained.items()))
