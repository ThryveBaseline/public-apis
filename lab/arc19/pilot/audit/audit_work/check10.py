"""Check 10: among every rule with no reader that the files hold and that beats SMOOTH by the mean, the best count and the best median."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); keys = sorted(C)
pick = lambda k, by, test: (max if by == "J" else min)((l for l in C[k]["laws"].values() if test(l)), key=lambda l: l[by])
R = {}
for s in sorted(C[keys[0]]["laws"]):
    R["fixed shape %s %s" % s] = [C[k]["laws"][s]["adv"] for k in keys]
for fam in ("sat", "mm", "pow", "log", "logis", "exp"):
    R["criterion among " + fam] = [pick(k, "J", lambda l: l["family"] == fam)["adv"] for k in keys]
    R["forward error among " + fam + " (not in any pilot output)"] = [pick(k, "fw", lambda l: l["family"] == fam)["adv"] for k in keys]
R["criterion among line and sat"] = [pick(k, "J", lambda l: l["family"] in ("line", "sat"))["adv"] for k in keys]
R["CRIT"] = [pick(k, "J", lambda l: True)["adv"] for k in keys]; R["CRITslow"] = [pick(k, "J", lambda l: l["slow"])["adv"] for k in keys]
R["FORWARD"] = [pick(k, "fw", lambda l: True)["adv"] for k in keys]; R["FORWARDslow"] = [pick(k, "fw", lambda l: l["slow"])["adv"] for k in keys]; R["FORWARDls"] = [pick(k, "fw", lambda l: l["family"] in ("line", "sat"))["adv"] for k in keys]
for lab in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP"):
    R[lab] = [L(C[k]["smooth"], C[k]["classical"][lab]) for k in keys]
    if lab.startswith("DAMPED"):
        for i, t in enumerate(("0", "0.03", "0.06", "0.1", "0.2", "0.4", "0.8", "none")):
            R[f"{lab} fixed rate {t}"] = [L(C[k]["smooth"], C[k]["classical"][lab + "_by_rate"][i]) for k in keys]
for f in ("MEAN", "MEANF", "ALONE", "LINE", "CV", "T18", "T18line", "T18curve"):
    R["saved form " + f] = [L(C[k]["smooth"], C[k]["saved"][f]) for k in keys]
rows = [(lab, float(np.mean(v)), int((np.array(v) > TIE).sum()), int((np.array(v) < -TIE).sum()), float(np.median(v))) for lab, v in R.items()]
pos = [r for r in rows if r[1] > 0]
print("rules held in the files:", len(rows), "; above SMOOTH by the mean:", len(pos), "; highest mean:", max(rows, key=lambda r: r[1]))
print("by count (ahead minus behind), the first six of those above SMOOTH by the mean:")
for r in sorted(pos, key=lambda r: -(r[2] - r[3]))[:6]:
    print("   %-58s mean %+.3f  ahead %d behind %d  median %+.3f" % r)
print("by median, the first six:")
for r in sorted(pos, key=lambda r: -r[4])[:6]:
    print("   %-58s mean %+.3f  ahead %d behind %d  median %+.3f" % r)
