"""Check 9: the numbers-only answers outside the slowing set, by dataset, and their part of the arm's lead over FORWARDslow."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); A = answers(C); keys = sorted(C); NR = ["N1", "N2", "N3"]
pick = lambda k, by, test: (max if by == "J" else min)((l for l in C[k]["laws"].values() if test(l)), key=lambda l: l[by])
fs = {k: pick(k, "fw", lambda l: l["slow"])["adv"] for k in keys}
tot = sum(A[r][k]["law"]["adv"] - fs[k] for r in NR for k in keys) / 3
out = {}
for k in keys:
    v = [(A[r][k]["law"]["adv"] - fs[k]) / 3 for r in NR if not A[r][k]["law"]["slow"]]
    if v:
        out[k] = (len(v), sum(v))
print("arm's summed lead over FORWARDslow %+.3f; answers outside the slowing set %d on %d datasets, their part %+.3f" % (tot, sum(n for n, s in out.values()), len(out), sum(s for n, s in out.values())))
for k, (n, s) in sorted(out.items(), key=lambda x: -x[1][1]):
    print(f"   {k} {C[k]['name']:<36} answers {n}  part of the summed lead {s:+.3f}  (arm N {np.mean([A[r][k]['law']['adv'] for r in NR]):+.2f}, FORWARDslow {fs[k]:+.2f}, best slowing shape in hindsight {max(l['adv'] for l in C[k]['laws'].values() if l['slow']):+.2f})")
top = [k for k in out if C[k]["name"] in ("AER/USSeatBelts", "agridat/hanks.sprinkler", "fishdata/juvenile_growth")]
print("   on USSeatBelts, hanks.sprinkler, juvenile_growth: answers %d, part %+.3f" % (sum(out[k][0] for k in top), sum(out[k][1] for k in top)))
slow_share = np.mean([A[r][k]["law"]["slow"] for r in NR for k in keys]); print("share of slowing answers %.3f (%d of 108)" % (slow_share, sum(A[r][k]["law"]["slow"] for r in NR for k in keys)))
