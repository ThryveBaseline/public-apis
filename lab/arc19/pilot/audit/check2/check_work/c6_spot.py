"""Second check, c6: spot re-computation, with this check's own loader, of figures the text marks with a dagger.
Reads saved files only."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from load import *
P = sys.argv[1]; C = load(P); R = readers(P, C); keys = sorted(C); ix = {k: i for i, k in enumerate(keys)}
arm = lambda a: [R[a + str(i)] for i in (1, 2, 3)]; N, K, S = arm("N"), arm("K"), arm("S")
per = lambda A: np.array([np.mean([a[k]["adv"] for a in A]) for k in keys]); pn, pk = per(N), per(K)
FS = [min((l for l in C[k]["list"] if slow(l) and l["fw"] is not None), key=lambda l: l["fw"]) for k in keys]; fs = np.array([l["adv"] for l in FS])
cnt = np.array([sum(a[k]["right"] for a in N) for k in keys]); g0, g1, g2 = cnt == 0, cnt == 1, cnt >= 2
ans = [(k, a[k]) for a in N for k in keys]
r = lambda t: [x for k, x in ans if t(x)]
d = lambda v: f"{np.mean(v):+.3f}, median {np.median(v):+.3f}, ahead in {np.mean(np.array(v) > TIE):.2f}"
print("44:", len(r(lambda x: x["right"])), d([x["adv"] for x in r(lambda x: x["right"])]), "| 39:", d([x["adv"] for x in r(lambda x: x["mech"])]), "| 63:", len(r(lambda x: not x["named"])), d([x["adv"] for x in r(lambda x: not x["named"])]))
print("best five, median rank: right", f"{np.mean([x['law']['rank'] <= 5 for x in r(lambda x: x['right'])]):.2f}", np.median([x['law']['rank'] for x in r(lambda x: x['right'])]), "| none", f"{np.mean([x['law']['rank'] <= 5 for x in r(lambda x: not x['named'])]):.2f}", np.median([x['law']['rank'] for x in r(lambda x: not x['named'])]))
t5 = np.array([np.mean([a[k]["law"]["rank"] <= 5 for a in N]) for k in keys]); print(f"share by dataset: {t5[g2].mean():.2f} | {t5[g0].mean():.2f}")
kn = pk - pn; o = np.sort(kn[g0])[::-1]; print(f"K minus N: {kn[g0].mean():+.3f} | {kn[g2].mean():+.3f}; two largest {o[:2].sum():+.2f} of {o.sum():+.2f}; without them {o[2:].mean():+.3f}; K named on {sum(sum(a[k]['named'] for a in K) >= 2 for i, k in enumerate(keys) if g0[i])} of {g0.sum()}")
out = [(k, x) for k, x in ans if not slow(x["law"])]; print(f"outside the slowing set: {len(out)} answers on {len({k for k, x in out})} datasets, {sum((x['adv'] - fs[ix[k]]) / 3 for k, x in out):+.2f} of {(pn - fs).sum():+.2f}")
crit = lambda k, fam: max((l for l in C[k]["list"] if l["family"] == fam), key=lambda l: l["J"]); dial = pn - np.array([np.mean([crit(k, a[k]["law"]["family"])["adv"] for a in N]) for k in keys]); o = np.sort(dial)
print(f"dial: two largest {o[-2:].sum():+.2f} of {dial.sum():+.2f}; without two at each end {o[2:-2].mean():+.3f}")
lo = [x["adv"] for k, x in ans if x["conf"] < 0.5]; print(f"confidence under 0.5: {len(lo)} answers, mean {np.mean(lo):+.3f}")
lead = pn - fs; print(f"within 0.05: {int((abs(lead) <= 0.05).sum())}; within 0.10: {int((abs(lead) <= 0.10).sum())}; sum {lead.sum():+.3f}; six largest {np.sort(lead)[-6:].sum():+.3f}, six lowest {np.sort(lead)[:6].sum():+.3f}, the 24 between {np.sort(lead)[6:-6].sum():+.3f}")
adv = lambda s: np.array([C[k]["adv"](C[k]["saved"][s]) for k in keys]); print(f"T18 {adv('T18').mean():+.3f}; CV {adv('CV').mean():+.3f}; LINE equals DRIFT on {sum(abs(C[k]['saved']['LINE'] - C[k]['w']['classical']['DRIFT']) < 1e-9 for k in keys)}")
swap = json.load(open(os.path.join(P, "readers", "swap.json")))
print(f"arm S: named {sum(a[k]['named'] for a in S for k in keys)}, own dataset {sum(a[k]['mech'] for a in S for k in keys)}, the description's dataset {sum(names_it(C[swap[k]]['name'], a[k]['rec']) for a in S for k in keys)}; arm N named {sum(a[k]['named'] for a in N for k in keys)}")
print(f"medians: arm N {np.median(pn):+.3f}, best {np.median([max(l['adv'] for l in C[k]['list']) for k in keys]):+.3f}")
