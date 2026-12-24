"""Check 2 (section 4, memory): the mechanical match against the draft's own judgment of the six unmatched answers."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
C = load(); A = answers(C); keys = sorted(C); NR = ["N1", "N2", "N3"]; KR = ["K1", "K2", "K3"]
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def mech(k, rec):  # the pilot's rule, re-implemented: item name as one string, or every word of 3+ letters
    item = C[k]["name"].split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a:
        return False
    if b.replace(" ", "") in a.replace(" ", ""):
        return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)


# the draft's judgment of the six unmatched numbers-only answers (section 4): five right under another name, one right as to source only
JUDGED_RIGHT = {("015", "N1"), ("015", "N2"), ("015", "N3"), ("028", "N3"), ("031", "N1")}; SOURCE_ONLY = {("021", "N1")}
rows = []
for r in NR:
    for k in keys:
        a = A[r][k]; named = bool(a["rec"]); m = mech(k, a["rec"])
        cls = "none" if not named else ("mech" if m else ("judged" if (k, r) in JUDGED_RIGHT else ("source" if (k, r) in SOURCE_ONLY else "unmatched?")))
        rows.append((k, r, cls, a["law"]["adv"], a["law"]["rank"], a["law"]["family"]))
cnt = lambda c: sum(x[2] == c for x in rows)
print("numbers-only answers: named", sum(x[2] != "none" for x in rows), "; mechanical match", cnt("mech"), "; judged right by the draft", cnt("judged"), "; source only", cnt("source"), "; none named", cnt("none"), "; unclassified", cnt("unmatched?"))


def desc(lab, sel):
    v = np.array([x[3] for x in rows if sel(x)]); rk = np.array([x[4] for x in rows if sel(x)])
    print(f"   {lab:<58} n {len(v):3d}  mean {v.mean():+.3f}  median {np.median(v):+.3f}  ahead of SMOOTH in {np.mean(v > TIE):.2f}  in best 5 of 35 in {np.mean(rk <= 5):.2f}  median rank {np.median(rk):.0f}")


desc("mechanical match (the draft's +0.078)", lambda x: x[2] == "mech")
desc("the five the draft judges right under another name", lambda x: x[2] == "judged")
desc("right by the draft's own judgment (39 + 5 = 44)", lambda x: x[2] in ("mech", "judged"))
desc("right or right as to source (45)", lambda x: x[2] in ("mech", "judged", "source"))
desc("named, not matched mechanically (6)", lambda x: x[2] in ("judged", "source"))
desc("none named (63)", lambda x: x[2] == "none")
for x in rows:
    if x[2] in ("judged", "source"):
        print("      ", x[0], C[x[0]]["name"], x[1], x[2], f"adv {x[3]:+.3f} rank {x[4]} family {x[5]}")

per = {arm: np.array([np.mean([A[r][k]["law"]["adv"] for r in sorted(A) if r[0] == arm]) for k in keys]) for arm in "KNS"}
best = np.array([max(l["adv"] for l in C[k]["laws"].values()) for k in keys])
pick = lambda k, by, test: (max if by == "J" else min)((l for l in C[k]["laws"].values() if test(l)), key=lambda l: l[by])
fslow = np.array([pick(k, "fw", lambda l: l["slow"])["adv"] for k in keys]); cslow = np.array([pick(k, "J", lambda l: l["slow"])["adv"] for k in keys])
for lab, right in (("mechanical match (as printed in posthoc1/read19_out.txt)", {"mech"}), ("the draft's own judgment (mechanical + five judged right)", {"mech", "judged"}), ("judgment + source only", {"mech", "judged", "source"})):
    nr = np.array([sum(1 for x in rows if x[0] == k and x[2] in right) for k in keys])
    print("\ngrouping of datasets by", lab)
    for glab, m in (("no numbers-only reader named it right", nr == 0), ("one did", nr == 1), ("two or three did", nr >= 2)):
        d = (per["K"] - per["N"])[m]
        print(f"   {glab:<38} {int(m.sum()):2d} datasets: arm N {per['N'][m].mean():+.3f} (median {np.median(per['N'][m]):+.3f}, ahead {int((per['N'][m] > TIE).sum())}, behind {int((per['N'][m] < -TIE).sum())}); arm K {per['K'][m].mean():+.3f}; K minus N {d.mean():+.3f} [{boot(d)[1]:+.3f}, {boot(d)[2]:+.3f}] median {np.median(d):+.3f}; "
              f"hindsight best {best[m].mean():+.3f}; FORWARDslow {fslow[m].mean():+.3f}; CRITslow {cslow[m].mean():+.3f}; N minus FORWARDslow {(per['N'] - fslow)[m].mean():+.3f}; N / hindsight {per['N'][m].mean() / best[m].mean():.2f}")
    if lab.startswith("mechanical"):
        m = nr == 0; d = per["K"] - per["N"]; o = [i for i in np.argsort(d) if m[i]]
        print("      in the 'none named right' group, K minus N by dataset, largest:", [(C[keys[i]]["name"], round(float(d[i]), 2)) for i in o[-3:][::-1]], "; sum of the group %.2f" % d[m].sum(), "; without the two largest: mean %+.3f over %d" % (np.mean([d[i] for i in o[:-2]]), len(o) - 2))
        print("      datasets in the 'none named right' group:", [C[keys[i]]["name"] for i in range(len(keys)) if m[i]])

# within dataset: where some numbers-only readers named it right (mechanical or judged) and others named nothing
print("\nwithin a dataset, numbers-only answers that name it right against those that name nothing (datasets with both kinds):")
tot = []
for k in keys:
    a = [x[3] for x in rows if x[0] == k and x[2] in ("mech", "judged")]; b = [x[3] for x in rows if x[0] == k and x[2] == "none"]
    if a and b:
        tot.append(np.mean(a) - np.mean(b)); print(f"   {k} {C[k]['name']:<36} right {len(a)} mean {np.mean(a):+.3f}; none {len(b)} mean {np.mean(b):+.3f}; difference {np.mean(a) - np.mean(b):+.3f}")
print("   datasets", len(tot), "; mean difference %+.3f; median %+.3f; right ahead in %d, behind in %d" % (np.mean(tot), np.median(tot), sum(t > TIE for t in tot), sum(t < -TIE for t in tot)))
