"""Second check, c1: every chooser on the datasets grouped by how many numbers-only readers named them right
(the text's judgment: mechanical match plus the five judged answers). Reads saved files only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from load import *
P = sys.argv[1]; C = load(P); R = readers(P, C); keys = sorted(C); name = lambda k: C[k]["name"]
N = [R[d] for d in ("N1", "N2", "N3")]
per = {arm: np.array([np.mean([R[arm + str(i)][k]["adv"] for i in (1, 2, 3)]) for k in keys]) for arm in "KNS"}
pick = lambda k, test, by: (max if by == "J" else min)((l for l in C[k]["list"] if test(l) and l[by] is not None), key=lambda l: l[by])
ALL = lambda l: True
ch = {}
for lab in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP"):
    ch[lab] = np.array([C[k]["adv"](C[k]["w"]["classical"][lab]) for k in keys])
ch["CRIT"] = np.array([pick(k, ALL, "J")["adv"] for k in keys]); ch["CRITslow"] = np.array([pick(k, slow, "J")["adv"] for k in keys])
ch["FORWARD"] = np.array([pick(k, ALL, "fw")["adv"] for k in keys]); ch["FORWARDls"] = np.array([pick(k, lambda l: l["family"] in ("line", "sat"), "fw")["adv"] for k in keys])
ch["FORWARDslow"] = np.array([pick(k, slow, "fw")["adv"] for k in keys])
ch["arm N"] = per["N"]; ch["arm K"] = per["K"]; ch["arm S"] = per["S"]
ch["best in hindsight"] = np.array([max(l["adv"] for l in C[k]["list"]) for k in keys])
ch["best slowing shape in hindsight"] = np.array([max(l["adv"] for l in C[k]["list"] if slow(l)) for k in keys])
for s in ("CV", "T18", "LINE", "MEAN"):
    ch["saved " + s] = np.array([C[k]["adv"](C[k]["saved"][s]) for k in keys])
ch["fixed sat 0.2"] = np.array([C[k]["laws"][("sat", "0.2")]["adv"] for k in keys])
cnt = np.array([sum(a[k]["right"] for a in N) for k in keys]); g0, g1, g2 = cnt == 0, cnt == 1, cnt >= 2
print(f"groups none / one / two or three: {g0.sum()}, {g1.sum()}, {g2.sum()}")
print("chooser: all 36 | two or three named right (14) | one (4) | none (18) | lower on the 14 than on the 18?  [medians 14 | 18]")
for lab, v in ch.items():
    print(f"   {lab:32s} {v.mean():+.3f} | {v[g2].mean():+.3f} | {v[g1].mean():+.3f} | {v[g0].mean():+.3f} | {'yes' if v[g2].mean() < v[g0].mean() else 'NO'}   [{np.median(v[g2]):+.3f} | {np.median(v[g0]):+.3f}]")
print("\narm N's lead over each rule: 14 | 4 | 18, with medians 14 | 18")
for lab in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP", "CRIT", "CRITslow", "FORWARD", "FORWARDls", "FORWARDslow"):
    v = per["N"] - ch[lab]
    print(f"   {lab:12s} {v[g2].mean():+.3f} | {v[g1].mean():+.3f} | {v[g0].mean():+.3f}   medians {np.median(v[g2]):+.3f} | {np.median(v[g0]):+.3f}   {abl(v[g2])} | {abl(v[g0])}")
lead = per["N"] - ch["FORWARDslow"]
print("\nlead over FORWARDslow, sums by group: 14: %+.2f, 4: %+.2f, 18: %+.2f, all %+.2f" % (lead[g2].sum(), lead[g1].sum(), lead[g0].sum(), lead.sum()))
print("lead over FORWARDslow on the 4 with one: " + ci(lead[g1]) + " " + abl(lead[g1]))
o = np.argsort(lead)
print("\nsix largest leads (dataset, lead, readers naming it right, non-slowing answers):")
for i in o[::-1][:6]:
    print(f"   {name(keys[i]):36s} {lead[i]:+.3f}  named right by {cnt[i]}  non-slowing answers {sum(not slow(a[keys[i]]['law']) for a in N)}")
print("six lowest:")
for i in o[:6]:
    print(f"   {name(keys[i]):36s} {lead[i]:+.3f}  named right by {cnt[i]}  non-slowing answers {sum(not slow(a[keys[i]]['law']) for a in N)}")
mid = o[6:-6]
print(f"the 24 between: named right by 2 or 3: {int((cnt[mid] >= 2).sum())}, by one: {int((cnt[mid] == 1).sum())}, by none: {int((cnt[mid] == 0).sum())}")
print(f"six largest: sum {lead[o[-6:]].sum():+.2f}; of it on datasets all three named right {lead[[i for i in o[-6:] if cnt[i]==3]].sum():+.2f}, on datasets none named right {lead[[i for i in o[-6:] if cnt[i]==0]].sum():+.2f}")
# share in best five, difference in differences against FORWARDslow, by dataset
t5 = np.array([np.mean([a[k]["law"]["rank"] <= 5 for a in N]) for k in keys]); FS = [pick(k, slow, "fw") for k in keys]; f5 = np.array([float(l["rank"] <= 5) for l in FS])
rng = np.random.default_rng(19); a_, b_ = (t5 - f5)[g2], (t5 - f5)[g0]
m = [a_[rng.integers(0, len(a_), len(a_))].mean() - b_[rng.integers(0, len(b_), len(b_))].mean() for _ in range(2000)]
print(f"\nshare in best five, arm N minus FORWARDslow's pick, by dataset: 14: {a_.mean():+.2f}, 18: {b_.mean():+.2f}, difference {a_.mean()-b_.mean():+.2f} [{np.quantile(m,0.025):+.2f}, {np.quantile(m,0.975):+.2f}]")
