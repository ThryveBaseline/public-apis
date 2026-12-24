"""Check 3: (a) headroom-free measures for named against un-named numbers-only answers; (b) where the lead over FORWARDslow sits,
from unrounded values; (c) rules with no reader that are in the files but not in the draft's table; (d) small arithmetic."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); A = answers(C); keys = sorted(C); NR = ["N1", "N2", "N3"]
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def mech(k, rec):
    item = C[k]["name"].split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a: return False
    if b.replace(" ", "") in a.replace(" ", ""): return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)
JUDGED = {("015", "N1"), ("015", "N2"), ("015", "N3"), ("028", "N3"), ("031", "N1")}
pick = lambda k, by, test: (max if by == "J" else min)((l for l in C[k]["laws"].values() if test(l)), key=lambda l: l[by])
best = {k: max(l["adv"] for l in C[k]["laws"].values()) for k in keys}
FS = {k: pick(k, "fw", lambda l: l["slow"]) for k in keys}; CS = {k: pick(k, "J", lambda l: l["slow"]) for k in keys}
print("(a) numbers-only answers, by naming; for each answer also the rule's pick on the same dataset")
for lab, sel in (("named right, mechanical (39)", lambda k, r: mech(k, A[r][k]["rec"])), ("named right, draft's judgment (44)", lambda k, r: mech(k, A[r][k]["rec"]) or (k, r) in JUDGED), ("none named (63)", lambda k, r: not A[r][k]["rec"])):
    cells = [(k, r) for r in NR for k in keys if sel(k, r)]
    adv = np.array([A[r][k]["law"]["adv"] for k, r in cells]); rk = np.array([A[r][k]["law"]["rank"] for k, r in cells]); reg = np.array([best[k] - A[r][k]["law"]["adv"] for k, r in cells])
    frk = np.array([FS[k]["rank"] for k, r in cells]); fadv = np.array([FS[k]["adv"] for k, r in cells]); crk = np.array([CS[k]["rank"] for k, r in cells]); b = np.array([best[k] for k, r in cells])
    print(f"   {lab:<36} answers: adv {adv.mean():+.3f}; in best 5 {np.mean(rk <= 5):.2f}, median rank {np.median(rk):.0f}; shortfall from hindsight best mean {reg.mean():.3f} median {np.median(reg):.3f}; hindsight best {b.mean():+.3f}")
    print(f"   {'':<36} FORWARDslow same cells: adv {fadv.mean():+.3f}; in best 5 {np.mean(frk <= 5):.2f}, median rank {np.median(frk):.0f}; CRITslow in best 5 {np.mean(crk <= 5):.2f}, median rank {np.median(crk):.0f}; answer minus FORWARDslow {np.mean(adv - fadv):+.3f}; answer beats FORWARDslow in {np.mean(adv - fadv > TIE):.2f}, behind in {np.mean(adv - fadv < -TIE):.2f}")

per = {arm: np.array([np.mean([A[r][k]["law"]["adv"] for r in sorted(A) if r[0] == arm]) for k in keys]) for arm in "KNS"}
fs = np.array([FS[k]["adv"] for k in keys]); d = per["N"] - fs; o = np.argsort(d)
print("\n(b) arm N minus FORWARDslow, unrounded: sum %+.3f, mean %+.3f; positive differences %d summing to %+.3f; negative %d summing to %+.3f; level %d" % (d.sum(), d.mean(), (d > TIE).sum(), d[d > TIE].sum(), (d < -TIE).sum(), d[d < -TIE].sum(), (abs(d) <= TIE).sum()))
for w in (0.05, 0.10):
    print("   within %.2f on %d datasets (unrounded)" % (w, (abs(d) <= w).sum()))
for n in (2, 4, 6):
    rest = d[o[n:-n]]; print(f"   {n} largest sum {d[o[-n:]].sum():+.3f}; {n} lowest sum {d[o[:n]].sum():+.3f}; the other {36 - n} after dropping the {n} largest only: sum {d[o[:-n]].sum():+.3f} mean {d[o[:-n]].mean():+.3f}; after dropping {n} at each end: {len(rest)} datasets sum {rest.sum():+.3f} mean {rest.mean():+.3f} median {np.median(rest):+.3f}")
print("   six largest:", [(C[keys[i]]["name"], round(float(d[i]), 3)) for i in o[-6:][::-1]])
print("   six lowest:", [(C[keys[i]]["name"], round(float(d[i]), 3)) for i in o[:6]])
print("   same for arm K minus FORWARDslow: sum %+.3f; six largest %+.3f; six lowest %+.3f" % ((per["K"] - fs).sum(), np.sort(per["K"] - fs)[-6:].sum(), np.sort(per["K"] - fs)[:6].sum()))
dkn = per["K"] - per["N"]; o2 = np.argsort(dkn)
print("   K minus N: sum %+.3f; two largest %+.3f (%s); two lowest %+.3f; positives sum %+.3f negatives %+.3f" % (dkn.sum(), dkn[o2[-2:]].sum(), [C[keys[i]]["name"] for i in o2[-2:]], dkn[o2[:2]].sum(), dkn[dkn > 0].sum(), dkn[dkn < 0].sum()))

print("\n(c) rules with no reader that the files hold; against SMOOTH")
rules = {"CRIT all 35": lambda k: pick(k, "J", lambda l: True), "CRITslow": lambda k: pick(k, "J", lambda l: l["slow"]), "FORWARD all 35": lambda k: pick(k, "fw", lambda l: True), "FORWARDslow": lambda k: pick(k, "fw", lambda l: l["slow"]),
         "FORWARDls": lambda k: pick(k, "fw", lambda l: l["family"] in ("line", "sat")), "criterion among sat (read19_out C)": lambda k: pick(k, "J", lambda l: l["family"] == "sat"), "criterion among line and sat (read19_out C)": lambda k: pick(k, "J", lambda l: l["family"] in ("line", "sat"))}
for fam in ("mm", "log", "pow", "logis", "exp"):
    rules[f"criterion among {fam} (ceiling/report.txt)"] = lambda k, fam=fam: pick(k, "J", lambda l: l["family"] == fam)
for lab, f in rules.items():
    v = np.array([f(k)["adv"] for k in keys]); print(f"   {lab:<44} {fmt(v)}")
for lab in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP"):
    v = np.array([L(C[k]["smooth"], C[k]["classical"][lab]) for k in keys]); print(f"   {lab:<44} {fmt(v)}")
for i, t in enumerate(("0", "0.03", "0.06", "0.1", "0.2", "0.4", "0.8", "none")):
    v = np.array([L(C[k]["smooth"], C[k]["classical"]["DAMPEDP_by_rate"][i]) for k in keys]); print(f"   DAMPEDP fixed rate {t:<26} {fmt(v)}")
for f in ("CV", "MEANF", "MEAN", "ALONE", "LINE"):
    v = np.array([L(C[k]["smooth"], C[k]["saved"][f]) for k in keys]); print(f"   saved ARC-18 form {f:<26} {fmt(v)}")

print("\n(d) arithmetic")
print("   criterion: -0.389 -> +0.121 is %+.3f; forward: -0.028 -> +0.186 is %+.3f" % (0.121 + 0.389, 0.186 + 0.028))
c35 = np.array([pick(k, "J", lambda l: True)["adv"] for k in keys]); cs = np.array([CS[k]["adv"] for k in keys]); f35 = np.array([pick(k, "fw", lambda l: True)["adv"] for k in keys])
print("   paired CRITslow - CRIT", fmt(cs - c35)); print("   paired FORWARDslow - FORWARD", fmt(fs - f35)); print("   paired FORWARDslow - CRITslow", fmt(fs - cs)); print("   paired FORWARD - CRIT", fmt(f35 - c35))
print("   arm N / hindsight best: by mean %.2f, by median %.2f; arm K: %.2f, %.2f" % (per["N"].mean() / np.mean(list(best.values())), np.median(per["N"]) / np.median(list(best.values())), per["K"].mean() / np.mean(list(best.values())), np.median(per["K"]) / np.median(list(best.values()))))
b = np.array([best[k] for k in keys]); print("   hindsight best minus arm N", fmt(b - per["N"]), "; minus arm K", fmt(b - per["K"]))
print("   from criterion (-0.389) to arm N (+0.286): %.3f; share covered by the slowing restriction %.2f" % (per["N"].mean() - c35.mean(), (cs.mean() - c35.mean()) / (per["N"].mean() - c35.mean())))
print("   medians: CRIT %+.3f CRITslow %+.3f arm N %+.3f" % (np.median(c35), np.median(cs), np.median(per["N"])))
print("   datasets with fewer than 10 subjects:", [(C[k]["name"], C[k]["subjects"]) for k in keys if C[k]["subjects"] < 10])
# the switch in arm N
lowN = [(r, k) for r in NR for k in keys if A[r][k]["conf"] < 0.5]; v = np.array([A[r][k]["law"]["adv"] for r, k in lowN])
print("   arm N answers with confidence under 0.5: %d; ahead of SMOOTH %d, behind %d; mean advantage %+.3f; sum %+.3f (the switch gives these up: change in arm mean %+.4f)" % (len(v), (v > TIE).sum(), (v < -TIE).sum(), v.mean(), v.sum(), -v.sum() / 3 / 36))
for arm in "KS":
    low = [(r, k) for r in sorted(A) if r[0] == arm for k in keys if A[r][k]["conf"] < 0.5]; v = np.array([A[r][k]["law"]["adv"] for r, k in low]); print("   arm %s under 0.5: %d answers, mean %+.3f, sum %+.3f" % (arm, len(v), v.mean(), v.sum()))
