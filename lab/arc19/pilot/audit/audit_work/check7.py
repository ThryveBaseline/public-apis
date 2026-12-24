"""Check 7: intervals for the rank contrast between named and un-named datasets (numbers-only arm), by dataset; details in the
readers' 'recognised' texts that the case files do not show."""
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
FS = [pick(k, "fw", lambda l: l["slow"]) for k in keys]
in5 = np.array([np.mean([A[r][k]["law"]["rank"] <= 5 for r in NR]) for k in keys]); f5 = np.array([l["rank"] <= 5 for l in FS], float)
rkN = np.array([np.mean([A[r][k]["law"]["rank"] for r in NR]) for k in keys]); rkF = np.array([l["rank"] for l in FS], float)
def two(a, b, seed=19, B=2000):
    rng = np.random.default_rng(seed); d = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(B)]
    return "%+.2f [%+.2f, %+.2f]" % (a.mean() - b.mean(), np.quantile(d, 0.025), np.quantile(d, 0.975))
for lab, cnt in (("mechanical", np.array([sum(mech(k, A[r][k]["rec"]) for r in NR) for k in keys])), ("draft's judgment", np.array([sum(mech(k, A[r][k]["rec"]) or (k, r) in JUDGED for r in NR) for k in keys]))):
    hi, lo = cnt >= 2, cnt == 0
    print(f"{lab}: datasets two or three named right {hi.sum()}, none {lo.sum()}")
    print("   share of N answers in the best five: %.2f against %.2f; difference %s" % (in5[hi].mean(), in5[lo].mean(), two(in5[hi], in5[lo])))
    print("   FORWARDslow's pick in the best five: %.2f against %.2f; difference %s" % (f5[hi].mean(), f5[lo].mean(), two(f5[hi], f5[lo])))
    print("   N share minus FORWARDslow's, by dataset: %.2f against %.2f; difference %s" % ((in5 - f5)[hi].mean(), (in5 - f5)[lo].mean(), two((in5 - f5)[hi], (in5 - f5)[lo])))
    print("   mean rank of N answers %.1f against %.1f; of FORWARDslow's pick %.1f against %.1f" % (rkN[hi].mean(), rkN[lo].mean(), rkF[hi].mean(), rkF[lo].mean()))
print()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
w1 = open(os.path.join(ROOT, "pilot", "windows", "001.txt")).read(); w3 = open(os.path.join(ROOT, "pilot", "windows", "003.txt")).read()
print("windows/001.txt holds the token '23':", bool(re.search(r"(?<!\d)23(?!\d)", w1)), "; N readers' texts for 001:", [A[r]["001"]["rec"] for r in NR])
print("ceiling 001: subjects", C["001"]["subjects"], "window points", C["001"]["N"], "held-out values", C["001"]["raw"]["held_out"], "=> held-out per subject %.2f, occasions per subject about %.2f" % (C["001"]["raw"]["held_out"] / C["001"]["subjects"], C["001"]["raw"]["held_out"] / C["001"]["subjects"] + C["001"]["N"]))
print("windows/003.txt holds 'totfatrte':", "totfatrte" in w3, "; holds '2004':", "2004" in w3, "; N2 text for 003:", A["N2"]["003"]["rec"])
allw = "".join(open(os.path.join(ROOT, "pilot", "windows", k + ".txt")).read() for k in keys)
print("any letters-only column name of tools/doclist.txt present in any window file:", [t for t in ("totfatrte", "lwage", "LBSTRESN", "crmrte", "math4", "uclms", "bmprison", "logSize") if t in allw])
