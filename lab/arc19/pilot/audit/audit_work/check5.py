"""Check 5: remaining items (naming in arms K and S, saved forms against the classical rules, the dial's worth, trimming, the swap table)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); A = answers(C); keys = sorted(C); NR = ["N1", "N2", "N3"]; KR = ["K1", "K2", "K3"]; SR = ["S1", "S2", "S3"]
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def mech(k, rec, name=None):
    item = (name or C[k]["name"]).split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a: return False
    if b.replace(" ", "") in a.replace(" ", ""): return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)
per = {arm: np.array([np.mean([A[r][k]["law"]["adv"] for r in sorted(A) if r[0] == arm]) for k in keys]) for arm in "KNS"}
pick = lambda k, by, test: (max if by == "J" else min)((l for l in C[k]["laws"].values() if test(l)), key=lambda l: l[by])
fs = np.array([pick(k, "fw", lambda l: l["slow"])["adv"] for k in keys])
nrN = np.array([sum(mech(k, A[r][k]["rec"]) for r in NR) for k in keys]); g20 = nrN == 0; g13 = nrN >= 2
knamed = np.array([sum(bool(A[r][k]["rec"]) for r in KR) for k in keys]); kright = np.array([sum(mech(k, A[r][k]["rec"]) for r in KR) for k in keys])
print("(1) the 20 datasets no numbers-only reader named right (mechanical): description-arm answers that name a dataset %d of %d; matched mechanically %d; datasets where at least two K readers name one: %d of 20; where none does: %s" % (knamed[g20].sum(), 3 * g20.sum(), kright[g20].sum(), (knamed[g20] >= 2).sum(), [C[keys[i]]["name"] for i in range(36) if g20[i] and knamed[i] == 0]))
d = per["K"] - per["N"]
print("    K minus N on those 20: where at least two K readers name a dataset (%d): %+.3f; elsewhere (%d): %+.3f" % ((g20 & (knamed >= 2)).sum(), d[g20 & (knamed >= 2)].mean(), (g20 & (knamed < 2)).sum(), d[g20 & (knamed < 2)].mean()))
lead = per["N"] - fs
print("(2) arm N minus FORWARDslow, summed: all %+.3f; the 13 datasets two or three N readers named right (mechanical) %+.3f (mean %+.3f); the 20 none named right %+.3f (mean %+.3f); the 3 one named %+.3f" % (lead.sum(), lead[g13].sum(), lead[g13].mean(), lead[g20].sum(), lead[g20].mean(), lead[nrN == 1].sum()))
o = np.argsort(lead)[::-1][:6]; print("    the six largest leads and how many N readers named the dataset right (mechanical):", [(C[keys[i]]["name"], int(nrN[i])) for i in o])
print("    N minus FORWARDslow on the 13:", fmt(lead[g13])); print("    N minus FORWARDslow on the 20:", fmt(lead[g20]))

print("(3) saved ARC-18 forms against the classical rules of posthoc2 (largest absolute difference in RMSE over the 36 datasets)")
for rule in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP"):
    print("   ", rule, {f: "%.2e" % max(abs(C[k]["saved"][f] - C[k]["classical"][rule]) for k in keys) for f in ("MEAN", "MEANF", "ALONE", "LINE", "CV", "SMOOTH")})
print("    datasets where saved CV equals saved SMOOTH:", sum(abs(C[k]["saved"]["CV"] - C[k]["saved"]["SMOOTH"]) < 1e-9 for k in keys))

print("(4) the reader's own dial against the criterion's dial in the same family, arm N, by dataset")
crit_in = lambda k, fam: max((l for l in C[k]["laws"].values() if l["family"] == fam), key=lambda l: l["J"])
own = per["N"]; cd = np.array([np.mean([crit_in(k, A[r][k]["law"]["family"])["adv"] for r in NR]) for k in keys]); dd = own - cd; o = np.argsort(dd)
print("    family with criterion's dial", fmt(cd)); print("    own minus criterion's dial", fmt(dd))
print("    sum %+.3f; two largest %+.3f %s; four largest %+.3f; two lowest %+.3f; without 2 at each end mean %+.3f; without 4 largest only mean %+.3f" % (dd.sum(), dd[o[-2:]].sum(), [(C[keys[i]]["name"], round(float(dd[i]), 2)) for i in o[-2:]], dd[o[-4:]].sum(), dd[o[:2]].sum(), dd[o[2:-2]].mean(), dd[o[:-4]].mean()))
cs = np.array([pick(k, "J", lambda l: l["slow"])["adv"] for k in keys]); print("    reader's family with criterion's dial minus CRITslow", fmt(cd - cs))
# answers in a slowing family only
sl = [(r, k) for r in NR for k in keys]; v_s = [A[r][k]["law"]["adv"] - crit_in(k, A[r][k]["law"]["family"])["adv"] for r, k in sl if A[r][k]["law"]["slow"]]; v_n = [A[r][k]["law"]["adv"] - crit_in(k, A[r][k]["law"]["family"])["adv"] for r, k in sl if not A[r][k]["law"]["slow"]]
print("    per answer: slowing-shape answers %d, own minus criterion's dial mean %+.3f (sum %+.2f); other answers %d, mean %+.3f (sum %+.2f)" % (len(v_s), np.mean(v_s), np.sum(v_s), len(v_n), np.mean(v_n), np.sum(v_n)))

print("(5) trimming two at each end: interval when the trimming is done again inside every resample")
def trim_boot(v, seed=19, B=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = []
    for _ in range(B):
        s = np.sort(v[rng.integers(0, len(v), len(v))]); m.append(s[2:-2].mean())
    s = np.sort(v); return s[2:-2].mean(), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))
for lab, v in (("arm N", per["N"]), ("arm K", per["K"]), ("K minus N", per["K"] - per["N"]), ("N minus FORWARDslow", lead)):
    print("    %-20s %+.3f [%+.3f, %+.3f]" % ((lab,) + trim_boot(v)))
print("    K trimmed minus N trimmed (each its own four): %+.3f; K minus N on N's 32: %+.3f" % (np.sort(per["K"])[2:-2].mean() - np.sort(per["N"])[2:-2].mean(), (per["K"] - per["N"])[np.argsort(per["N"])[2:-2]].mean()))

print("(6) E1/E2 by dataset instead of by answer (numbers-only arm)")
un = [np.mean([A[r][k]["law"]["adv"] for r in NR if not A[r][k]["rec"]]) for k in keys if any(not A[r][k]["rec"] for r in NR)]
ri = [np.mean([A[r][k]["law"]["adv"] for r in NR if mech(k, A[r][k]["rec"])]) for k in keys if any(mech(k, A[r][k]["rec"]) for r in NR)]
print("    answers naming none: %d datasets, mean of dataset means %+.3f; answers naming it right (mechanical): %d datasets, mean of dataset means %+.3f" % (len(un), np.mean(un), len(ri), np.mean(ri)))

print("(7) swap table and arm S")
sw = json.load(open(os.path.join(RD, "swap.json"))); print("    keys", len(sw), "; a permutation:", sorted(sw.values()) == sorted(sw), "; fixed points:", sum(k == v for k, v in sw.items()))
own_n = sum(mech(k, A[r][k]["rec"]) for r in SR for k in keys); other = sum(mech(k, A[r][k]["rec"], C[sw[k]]["name"]) for r in SR for k in keys)
print("    arm S answers naming the case's own dataset (mechanical) %d of 108; naming the dataset of the swapped-in description %d; named at all %d" % (own_n, other, sum(bool(A[r][k]["rec"]) for r in SR for k in keys)))
print("    answers naming a dataset: K %d, N %d, S %d of 108" % tuple(sum(bool(A[r][k]["rec"]) for r in rs for k in keys) for rs in (KR, NR, SR)))
print("    S minus N", fmt(per["S"] - per["N"]))
print("(8) arm N minus FORWARDslow near the 0.05 line (unrounded):", [(C[keys[i]]["name"], round(float(lead[i]), 4)) for i in range(36) if 0.04 < abs(lead[i]) < 0.065])
print("(9) the switch: K with minus K without", fmt(np.array([np.mean([A[r][k]["law"]["adv"] if A[r][k]["conf"] >= 0.5 else 0.0 for r in KR]) for k in keys]) - per["K"]), "; N", fmt(np.array([np.mean([A[r][k]["law"]["adv"] if A[r][k]["conf"] >= 0.5 else 0.0 for r in NR]) for k in keys]) - per["N"]))
print("(10) family agreement: pairs of readers within an arm choosing the same shape (family and dial):", {arm: round(float(np.mean([[A[a][k]["law"] is A[b][k]["law"] for k in keys] for a in rs for b in rs if a < b])), 2) for arm, rs in (("K", KR), ("N", NR), ("S", SR))})
