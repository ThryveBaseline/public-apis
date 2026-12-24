"""Second check, c3: where arm N's lead over FORWARDslow sits inside each group of datasets (none / two or three
numbers-only readers named it right, by the text's judgment and by the mechanical match). Both ends are shown.
Reads saved files only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from load import *
P = sys.argv[1]; C = load(P); R = readers(P, C); keys = sorted(C); name = lambda k: C[k]["name"]
N = [R[d] for d in ("N1", "N2", "N3")]
perN = np.array([np.mean([a[k]["adv"] for a in N]) for k in keys])
fs = np.array([min((l for l in C[k]["list"] if slow(l) and l["fw"] is not None), key=lambda l: l["fw"])["adv"] for k in keys])
lead = perN - fs
cnt = np.array([sum(a[k]["right"] for a in N) for k in keys]); cm = np.array([sum(a[k]["mech"] for a in N) for k in keys])
nons = np.array([sum(not slow(a[k]["law"]) for a in N) for k in keys])
def show(lab, g, m):
    idx = [i for i in np.argsort(lead) if g[i]]; v = lead[idx]
    print(f"{lab}: {len(v)} datasets, sum {v.sum():+.2f}, mean {ci(v)}, median {np.median(v):+.3f}, {abl(v)}")
    for q in (2, 3):
        top, bot, mid = v[-q:], v[:q], v[q:-q]
        print(f"   {q} largest sum {top.sum():+.2f}; {q} lowest {bot.sum():+.2f}; the {len(mid)} between sum {mid.sum():+.2f}, mean {mid.mean():+.3f}, median {np.median(mid):+.3f}, {abl(mid)}")
    print("   without the largest %d only: sum %+.2f, mean %+.3f" % (3, v[:-3].sum(), v[:-3].mean()))
    print("   largest: " + "; ".join(f"{name(keys[i])} {lead[i]:+.2f} (non-slowing answers {nons[i]})" for i in idx[::-1][:3]))
    print("   lowest: " + "; ".join(f"{name(keys[i])} {lead[i]:+.2f}" for i in idx[:3]))
show("none named right, text's judgment", cnt == 0, None)
show("two or three named right, text's judgment", cnt >= 2, None)
show("one named right", cnt == 1, None)
show("none, mechanical match", cm == 0, None)
show("two or three, mechanical match", cm >= 2, None)
show("all 36", np.ones(len(keys), bool), None)
# the non-slowing answers' part of the lead, by group
ans = [(k, i, a[k]) for i, a in enumerate(N) for k in keys]; ix = {k: i for i, k in enumerate(keys)}
for lab, g in (("none", cnt == 0), ("one", cnt == 1), ("two or three", cnt >= 2)):
    part = sum((x["adv"] - fs[ix[k]]) / 3 for k, i, x in ans if not slow(x["law"]) and g[ix[k]]); nn = sum(1 for k, i, x in ans if not slow(x["law"]) and g[ix[k]])
    print(f"non-slowing answers on datasets where {lab} named it right: {nn} answers, {part:+.2f} of the group's summed lead {lead[g].sum():+.2f}")
