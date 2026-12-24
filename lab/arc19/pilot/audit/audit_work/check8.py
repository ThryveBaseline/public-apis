"""Check 8: is the larger lead on named datasets particular to FORWARDslow? Arm N minus each rule, by naming group. And a search of pilot/ for -0.192."""
import sys, os, re, glob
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
N = np.array([np.mean([A[r][k]["law"]["adv"] for r in NR]) for k in keys])
rule = {"FORWARDslow": np.array([pick(k, "fw", lambda l: l["slow"])["adv"] for k in keys]), "FORWARDls": np.array([pick(k, "fw", lambda l: l["family"] in ("line", "sat"))["adv"] for k in keys]),
        "CRITslow": np.array([pick(k, "J", lambda l: l["slow"])["adv"] for k in keys]), "FORWARD": np.array([pick(k, "fw", lambda l: True)["adv"] for k in keys]), "CRIT": np.array([pick(k, "J", lambda l: True)["adv"] for k in keys])}
for lab in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP"):
    rule[lab] = np.array([L(C[k]["smooth"], C[k]["classical"][lab]) for k in keys])
rule["best in hindsight"] = np.array([max(l["adv"] for l in C[k]["laws"].values()) for k in keys])
for lab, cnt in (("mechanical", np.array([sum(mech(k, A[r][k]["rec"]) for r in NR) for k in keys])), ("draft's judgment", np.array([sum(mech(k, A[r][k]["rec"]) or (k, r) in JUDGED for r in NR) for k in keys]))):
    hi, lo = cnt >= 2, cnt == 0; print(f"{lab}: two or three named right ({hi.sum()}) | none ({lo.sum()})")
    for r, v in rule.items():
        d = N - v; print(f"   arm N minus {r:<18} {d[hi].mean():+.3f} (median {np.median(d[hi]):+.3f}) | {d[lo].mean():+.3f} (median {np.median(d[lo]):+.3f});  the rule itself {v[hi].mean():+.3f} | {v[lo].mean():+.3f}")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); hits = []
for p in glob.glob(os.path.join(ROOT, "pilot", "**", "*"), recursive=True):
    if os.path.isfile(p) and not p.endswith(".json"):
        t = open(p, errors="replace").read()
        if "0.192" in t: hits.append(os.path.relpath(p, ROOT))
print("non-json files under pilot/ that hold '0.192':", hits)
print("files under pilot/ holding 'A9':", sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "pilot", "**", "*"), recursive=True) if os.path.isfile(p) and not p.endswith(".json") and "A9" in open(p, errors="replace").read()))
