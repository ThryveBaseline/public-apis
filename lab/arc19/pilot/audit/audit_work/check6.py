"""Check 6: figures for the auditor's replacement sentences, and a few last checks."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); A = answers(C); keys = sorted(C); NR = ["N1", "N2", "N3"]; KR = ["K1", "K2", "K3"]
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def mech(k, rec):
    item = C[k]["name"].split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a: return False
    if b.replace(" ", "") in a.replace(" ", ""): return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)
JUDGED = {("015", "N1"), ("015", "N2"), ("015", "N3"), ("028", "N3"), ("031", "N1")}
right = lambda k, r: mech(k, A[r][k]["rec"]) or (k, r) in JUDGED
per = {arm: np.array([np.mean([A[r][k]["law"]["adv"] for r in sorted(A) if r[0] == arm]) for k in keys]) for arm in "KNS"}
pick = lambda k, by, test: (max if by == "J" else min)((l for l in C[k]["laws"].values() if test(l)), key=lambda l: l[by])
FS = [pick(k, "fw", lambda l: l["slow"]) for k in keys]; fs = np.array([l["adv"] for l in FS]); best = np.array([max(l["adv"] for l in C[k]["laws"].values()) for k in keys]); lead = per["N"] - fs
in5 = np.array([np.mean([A[r][k]["law"]["rank"] <= 5 for r in NR]) for k in keys]); fin5 = np.array([l["rank"] <= 5 for l in FS], float)
for lab, cnt in (("mechanical", np.array([sum(mech(k, A[r][k]["rec"]) for r in NR) for k in keys])), ("draft's judgment", np.array([sum(right(k, r) for r in NR) for k in keys]))):
    print("grouping by", lab)
    for g, m in (("none named right", cnt == 0), ("one", cnt == 1), ("two or three", cnt >= 2)):
        print(f"   {g:<17} {int(m.sum()):2d} datasets: N {per['N'][m].mean():+.3f}; hindsight best {best[m].mean():+.3f}; FORWARDslow {fs[m].mean():+.3f}; N minus FORWARDslow {fmt(lead[m])}; sum {lead[m].sum():+.3f}; N answers in best five {in5[m].mean():.2f}, FORWARDslow's pick in best five {fin5[m].mean():.2f}; shortfall of N from hindsight best {(best - per['N'])[m].mean():.3f}")
    a, b = lead[cnt >= 2], lead[cnt == 0]; rng = np.random.default_rng(19); dd = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(2000)]
    print("   difference of the lead, two-or-three minus none: %+.3f [%+.3f, %+.3f] (each group resampled)" % (a.mean() - b.mean(), np.quantile(dd, 0.025), np.quantile(dd, 0.975)))

print("\nnumbers-only answers inside and outside the slowing set")
cells = [(r, k) for r in NR for k in keys]; idx = {k: i for i, k in enumerate(keys)}
for lab, sel in (("slowing-shape answers", lambda r, k: A[r][k]["law"]["slow"]), ("other answers (pow above 1, logis, exp)", lambda r, k: not A[r][k]["law"]["slow"])):
    cc = [(r, k) for r, k in cells if sel(r, k)]; adv = np.array([A[r][k]["law"]["adv"] for r, k in cc]); ld = np.array([A[r][k]["law"]["adv"] - fs[idx[k]] for r, k in cc])
    print(f"   {lab:<40} {len(cc):3d}: advantage {adv.mean():+.3f}, ahead of SMOOTH in {np.mean(adv > TIE):.2f}; minus FORWARDslow mean {ld.mean():+.3f}; share of the arm's summed lead {ld.sum() / 3:+.3f} of {lead.sum():+.3f}")
print("   the other answers by case:", sorted((k, C[k]["name"].split("/")[1], r, A[r][k]["law"]["family"], round(A[r][k]["law"]["adv"], 2), round(A[r][k]["law"]["adv"] - fs[idx[k]], 2)) for r, k in cells if not A[r][k]["law"]["slow"]))
print("   datasets where FORWARDslow's pick is not the best slowing shape but N readers' mean beats the best slowing shape in hindsight:", [(C[k]["name"], round(float(per["N"][i]), 2), round(max(l["adv"] for l in C[k]["laws"].values() if l["slow"]), 2)) for i, k in enumerate(keys) if per["N"][i] > max(l["adv"] for l in C[k]["laws"].values() if l["slow"]) + TIE])
bs = np.array([max(l["adv"] for l in C[k]["laws"].values() if l["slow"]) for k in keys]); print("   best slowing shape in hindsight", fmt(bs))

print("\nK minus N on the none-named-right datasets, draft's judgment (18):")
cnt = np.array([sum(right(k, r) for r in NR) for k in keys]); d = per["K"] - per["N"]; m = cnt == 0; o = [i for i in np.argsort(d) if m[i]]
print("   mean %+.3f; sum %+.3f; two largest %s sum %+.3f; without them %+.3f over %d; K readers naming a dataset on at least two of three: %d of %d" % (d[m].mean(), d[m].sum(), [C[keys[i]]["name"] for i in o[-2:]], d[o[-2:]].sum(), np.mean([d[i] for i in o[:-2]]), len(o) - 2, sum(sum(bool(A[r][keys[i]]["rec"]) for r in KR) >= 2 for i in range(36) if m[i]), m.sum()))
print("   14 datasets two or three named right: K minus N %+.3f; 4 datasets one: %+.3f" % (d[cnt >= 2].mean(), d[cnt == 1].mean()))
print("\nP-statement paired figures not printed by the scorer: K minus random-shape n/a; arm S against SMOOTH", fmt(per["S"]))
print("probability sums: P %.2f" % sum((0.60, 0.30, 0.35, 0.45, 0.50, 0.40, 0.85, 0.45, 0.40, 0.50)), "E %.2f" % sum((0.80, 0.45, 0.55, 0.70, 0.10, 0.50, 0.55, 0.75, 0.60, 0.50)), "G %.2f" % sum((0.45, 0.60, 0.25, 0.70, 0.55, 0.25, 0.90, 0.55, 0.70, 0.60)))
