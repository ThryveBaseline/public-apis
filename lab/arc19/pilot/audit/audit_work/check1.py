"""Check 1: headline figures of sections 1, 2 and 5 recomputed with the auditor's own loader."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); A = answers(C); keys = sorted(C)
print("datasets", len(keys), "; readers", sorted(A), "; rows per reader", {r: len(A[r]) for r in A}, "; answers outside menu", sum(not A[r][k]["inmenu"] for r in A for k in keys))
print("N (window points) counts:", {n: sum(C[k]["N"] == n for k in keys) for n in sorted({C[k]["N"] for k in keys})}, "; subjects min", min(C[k]["subjects"] for k in keys))
per = {arm: np.array([np.mean([A[r][k]["law"]["adv"] for r in sorted(A) if r[0] == arm]) for k in keys]) for arm in "KNS"}
for r in sorted(A):
    print(r, fmt([A[r][k]["law"]["adv"] for k in keys]), "; recognised non-empty", sum(bool(A[r][k]["rec"]) for k in keys))
for arm in "KNS":
    print("arm", arm, fmt(per[arm]))
    rs = [r for r in sorted(A) if r[0] == arm]
    sw = np.array([np.mean([A[r][k]["law"]["adv"] if A[r][k]["conf"] >= 0.5 else 0.0 for r in rs]) for k in keys])
    print("   switch", fmt(sw), "; same family all three", sum(len({A[r][k]["law"]["family"] for r in rs}) == 1 for k in keys))
for a, b in (("K", "N"), ("K", "S"), ("N", "S")):
    print(a, "minus", b, fmt(per[a] - per[b]))
# ceiling figures
best = np.array([max(l["adv"] for l in C[k]["laws"].values()) for k in keys]); print("best in hindsight", fmt(best))
crit = np.array([max(C[k]["laws"].values(), key=lambda l: l["J"])["adv"] for k in keys]); print("criterion all 35", fmt(crit))
shapes = sorted(C[keys[0]]["laws"]); fixed = {s: np.array([C[k]["laws"][s]["adv"] for k in keys]) for s in shapes}
top = sorted(shapes, key=lambda s: -fixed[s].mean())[:3]; print("best fixed shapes:", [(s, round(float(fixed[s].mean()), 3)) for s in top]); print("   best fixed", top[0], fmt(fixed[top[0]]))
print("random shape (mean over 35 shapes and 36 datasets): %+.3f" % np.mean([fixed[s].mean() for s in shapes]), "; number of shapes", len(shapes))
# sensitivity of intervals to the resampling seed and count
for lab, v in (("K", per["K"]), ("N", per["N"]), ("K-N", per["K"] - per["N"]), ("K-S", per["K"] - per["S"])):
    print("interval sensitivity", lab, "seed19/2000:", "[%+.3f, %+.3f]" % boot(v)[1:], " seed 7/20000:", "[%+.3f, %+.3f]" % boot(v, 7, 20000)[1:], " seed 123/20000:", "[%+.3f, %+.3f]" % boot(v, 123, 20000)[1:])
# paired: arms against the best fixed shape
for arm in "KN":
    print("arm", arm, "minus best fixed shape", top[0], fmt(per[arm] - fixed[top[0]]))
# saved ARC-18 forms against SMOOTH
print("\nsaved forms of the ceiling files, against SMOOTH:")
for f in ("MEAN", "MEANF", "ALONE", "LINE", "CV", "T18", "T18line", "T18curve"):
    print("  ", f, fmt([L(C[k]["smooth"], C[k]["saved"][f]) for k in keys]))
print("largest |saved LINE - forward DRIFT| over datasets: %.3e" % max(abs(C[k]["saved"]["LINE"] - C[k]["classical"]["DRIFT"]) for k in keys))
print("largest |saved T18line - menu line| over datasets: %.3e" % max(abs(C[k]["saved"]["T18line"] - C[k]["laws"][("line", "")]["rmse"]) for k in keys))
for f in ("MEAN", "CV", "LINE"):
    v = np.array([L(C[k]["smooth"], C[k]["saved"][f]) for k in keys]); print("arm N minus", f, fmt(per["N"] - v))
