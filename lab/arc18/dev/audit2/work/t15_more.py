"""two more places for the third start of t09_third_start.py and the best-of-six-starts reading of wl.recheck: the Gasoline cell whose adoption is
0.59 over the margin, and the one-input choice (line against f(x1)) on the two one-input datasets at hand."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
import real17 as R17


def third(tx, y, c2=1e-4):
    used = [0, 0]

    def change(name, p, r, Z, Oms):
        if name == "line":
            return p
        tr = r["tr"]; crit, step, pack, unpack = closures(Z[tr], Oms, tx["A"][tr], [g[tr] for g in tx["Gs"]], y[tr]); pl = r["pl"]; used[1] += 1
        try:
            best = ORIG_CLIMB(crit, step, pack, unpack, (np.array(pl["S"]), max(float(pl["s2"]), F.FLOOR), [max(float(t), 1e-6) for t in pl["ts"]], [c2] * len(Oms)))[0]
        except (np.linalg.LinAlgError, FloatingPointError):
            return p
        used[0] += best[0] > p["J"] + F.MODE
        return as_fit(best) if best[0] > p["J"] else p
    return evidence(tx, y, change=change), used


b = cellarrays("gasoline", "spread", 1); tx = tool_x(b[0], b[2], b[3], b[1], b[4], 1); pick, ev = decide(evidence(tx, b[2]), tx["margin"]); lm3, used = third(tx, b[2]); pick3, ev3 = decide(lm3, tx["margin"])
print(f"gasoline spread 1 own inputs: coded takes {pick} (f(x1) {ev['f(x1)']:+.2f}, margin {tx['margin']:.2f}); with the third start takes {pick3} (f(x1) {ev3['f(x1)']:+.2f}); third start more than {F.MODE} above the kept fit in {used[0]} of {used[1]} fold fits", flush=True)
for item, idc, xc, yc in (("lme4__sleepstudy.csv", "Subject", "Days", "Reaction"), ("agridat__kenward.cattle.csv", "animal", "day", "weight")):
    subj = R17.load(os.path.join(DATA, item), idc, xc, yc); N, keep = R17.plan(subj)
    for mode, seed in (("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)):
        Xtr, ytr, Xte, yte, ok, _ = R17.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); tx = tool_x(Xtr, ytr, Xte, Xtr[..., 0], Xte[..., 0], seed); pick, ev = decide(evidence(tx, ytr), tx["margin"]); lm3, used = third(tx, ytr); pick3, ev3 = decide(lm3, tx["margin"]); re, _ = recheck(tx, ytr, "f(x1)", tight=False)
        print(f"{item[:-4]} {mode} {seed} ({len(keep)} subjects, N {N}): coded takes {pick} (f(x1) {ev['f(x1)']:+.2f}, margin {tx['margin']:.2f}); third start: {pick3} ({ev3['f(x1)']:+.2f}); line and curve at the best of six starts: {re['best']:+.2f}; fold fits with a missed higher optimum {re['missed']} of 8", flush=True)
