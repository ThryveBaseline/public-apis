"""Second check, c5: arm N's gap to the best shape in hindsight by group (the same figures as the 'share' of the text),
by dataset and by answer; and how often an answer beats FORWARDslow's pick, by naming. Reads saved files only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from load import *
P = sys.argv[1]; C = load(P); R = readers(P, C); keys = sorted(C); N = [R[d] for d in ("N1", "N2", "N3")]; ix = {k: i for i, k in enumerate(keys)}
perN = np.array([np.mean([a[k]["adv"] for a in N]) for k in keys]); best = np.array([max(l["adv"] for l in C[k]["list"]) for k in keys])
fs = np.array([min((l for l in C[k]["list"] if slow(l) and l["fw"] is not None), key=lambda l: l["fw"])["adv"] for k in keys])
cnt = np.array([sum(a[k]["right"] for a in N) for k in keys]); g0, g2 = cnt == 0, cnt >= 2
gap = best - perN
print(f"by dataset: best in hindsight minus arm N: 14 named: {gap[g2].mean():+.3f} (median {np.median(gap[g2]):+.3f}); 18 not: {gap[g0].mean():+.3f} (median {np.median(gap[g0]):+.3f}); share 14: {perN[g2].mean()/best[g2].mean():.2f}, 18: {perN[g0].mean()/best[g0].mean():.2f}")
ans = [(k, a[k]) for a in N for k in keys]
for lab, test in (("naming it right (44)", lambda x: x["right"]), ("naming nothing (63)", lambda x: not x["named"])):
    v = [(best[ix[k]] - x["adv"], x["adv"] - fs[ix[k]]) for k, x in ans if test(x)]; g = np.array([a for a, b in v]); d = np.array([b for a, b in v])
    print(f"by answer, {lab}: gap to the best shape mean {g.mean():+.3f}, median {np.median(g):+.3f}; answer minus FORWARDslow's pick mean {d.mean():+.3f}, median {np.median(d):+.3f}, ahead in {np.mean(d > TIE):.2f}, behind in {np.mean(d < -TIE):.2f}")
