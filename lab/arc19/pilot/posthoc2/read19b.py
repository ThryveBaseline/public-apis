"""ARC-19 pilot, post-hoc 2, the reading: the rules that use no reader, against SMOOTH and against the readers.
  python3 -s -B read19b.py <ceiling dir> <forward dir> <readers dir>
Advantage = log(SMOOTH's RMSE beyond the window / the rule's), errors floored at 0.001, as in score19.py. Fits nothing."""
import collections
import csv
import json
import math
import os
import sys

import numpy as np

ceil, fwd, rd = sys.argv[1:4]; RES = 0.001; TIE = 1e-6; TAUS = ("0", "0.03", "0.06", "0.1", "0.2", "0.4", "0.8", "none")
SLOW = lambda l: l["family"] in ("line", "sat", "mm", "log") or (l["family"] == "pow" and l["dial"] < 1)
dstr = lambda dial: "" if dial is None else ("/".join(f"{x:g}" for x in dial) if isinstance(dial, list) else f"{dial:g}")

cases = {}
for f in sorted(os.listdir(ceil)):
    if not f.endswith(".json"):
        continue
    d = json.load(open(os.path.join(ceil, f))); sm = dict(d["saved"])["SMOOTH"]; w = json.load(open(os.path.join(fwd, f)))
    L = lambda r, sm=sm: math.log(max(sm, RES) / max(r, RES))
    laws = [dict(l, key=(l["family"], dstr(l["dial"])), adv=L(l["rmse"])) for l in d["laws"]]
    for i, l in enumerate(sorted(laws, key=lambda l: l["rmse"])):
        l["rank"] = i + 1
    fw = {(r["family"], dstr(r["dial"])): r for r in w["forward"]}
    for l in laws:
        l["fw"] = fw[l["key"]].get("fw_rmse")
    cases[f[:3]] = {"name": d["dataset"], "laws": {l["key"]: l for l in laws}, "list": laws, "L": L, "w": w, "held": d["held_out"],
                    "line_diff": abs(fw[("line", "")]["rmse_check"] - [l for l in laws if l["family"] == "line"][0]["rmse"])}
keys = sorted(cases); n = len(keys)


def boot(v, seed=19, B=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)]
    return f"{v.mean():+.3f} [{np.quantile(m, 0.025):+.3f}, {np.quantile(m, 0.975):+.3f}] ahead {int((v > TIE).sum())}, behind {int((v < -TIE).sum())} of {len(v)}; median {np.median(v):+.3f}"


def both(v):
    v = np.asarray(v, float); o = np.argsort(v); return f"without 2 at each end {v[o[2:-2]].mean():+.3f}"


print("Checks")
print(f"   datasets {n}; held-out counts equal to the saved fits' in {sum(cases[k]['w']['held_out'] == cases[k]['held'] for k in keys)}; windows in order in {sum(cases[k]['w']['sorted_windows'] for k in keys)}")
print(f"   the full-window line fitted again against the saved one: largest difference in RMSE {max(cases[k]['line_diff'] for k in keys):.2e}")
print(f"   forward fits that failed: {sum(l['fw'] is None for k in keys for l in cases[k]['list'])} of {sum(len(cases[k]['list']) for k in keys)}")

rule = {}
print("\nA. Classical forecasting rivals, each subject from its own window, against SMOOTH")
for lab in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP"):
    rule[lab] = np.array([cases[k]["L"](cases[k]["w"]["classical"][lab]) for k in keys]); print(f"   {lab:<8} {boot(rule[lab])}; {both(rule[lab])}")
for lab in ("DAMPED", "DAMPEDP"):
    cnt = collections.Counter("none" if cases[k]["w"]["classical"][lab + "_inf"] else f"{cases[k]['w']['classical'][lab + '_rate']:g}" for k in keys)
    print(f"   {lab}: rate taken (0 = flat, none = no damping): " + ", ".join(f"{t} {cnt.get(t, 0)}" for t in TAUS))
    hind = np.array([max(cases[k]["L"](r) for r in cases[k]["w"]["classical"][lab + "_by_rate"]) for k in keys]); print(f"   {lab} with the best rate in hindsight: {boot(hind)}")
    for i, t in enumerate(TAUS):
        v = np.array([cases[k]["L"](cases[k]["w"]["classical"][lab + "_by_rate"][i]) for k in keys]); print(f"      {lab} with rate {t:<5} for every dataset: {v.mean():+.3f}, median {np.median(v):+.3f}")
print(f"   shrink weight on a subject's own slope (1 = no shrinking): median {np.median([cases[k]['w']['shrink_weight'] for k in keys]):.2f}")

print("\nB. Choosing among the menu's shapes with no reader")
pick = lambda k, test, by: (max if by == "J" else min)((l for l in cases[k]["list"] if test(l) and l[by] is not None), key=lambda l: l[by])
for lab, test, by in (("CRIT, the criterion among all 35", lambda l: True, "J"), ("CRITslow, the criterion among the slowing shapes", SLOW, "J"),
                      ("FORWARD, the forward error among all 35", lambda l: True, "fw"), ("FORWARDslow, the forward error among the slowing shapes", SLOW, "fw"),
                      ("FORWARDls, the forward error among line and sat", lambda l: l["family"] in ("line", "sat"), "fw")):
    ch = [pick(k, test, by) for k in keys]; v = np.array([c["adv"] for c in ch]); rule[lab.split(",")[0]] = v; rk = np.array([c["rank"] for c in ch])
    print(f"   {lab}: {boot(v)}; {both(v)}")
    print(f"      families taken: " + ", ".join(f"{f} {c}" for f, c in collections.Counter(c["family"] for c in ch).most_common()) + f"; in the best 5 of 35 in {np.mean(rk <= 5):.2f}, median rank {np.median(rk):.0f}")
print(f"   best of the 35 in hindsight: {boot([max(l['adv'] for l in cases[k]['list']) for k in keys])}")

readers = {}
for d in sorted(os.listdir(rd)):
    p = os.path.join(rd, d, "answers.csv")
    if not os.path.isfile(p):
        continue
    rows = {r["key"].strip().zfill(3): r for r in csv.DictReader(open(p, newline=""))}; a = {}
    for k in keys:
        r = rows.get(k, {}); fam = (r.get("family") or "").strip(); dial = (r.get("dial") or "").strip()
        try:
            dial = "/".join(f"{float(x):g}" for x in dial.split("/")) if dial else ""
        except ValueError:
            dial = "?"
        a[k] = (cases[k]["laws"].get((fam, dial)) or cases[k]["laws"][("line", "")])["adv"]
    readers[d] = a
arms = sorted({d[0] for d in readers}); per = {arm: np.array([np.mean([readers[d][k] for d in sorted(readers) if d[0] == arm]) for k in keys]) for arm in arms}
order = sorted(rule, key=lambda r: -rule[r].mean()); best = order[0]
print("\nC. The readers against the rules (each dataset the mean over an arm's three readers)")
print("   rules by mean: " + ", ".join(f"{r} {rule[r].mean():+.3f}" for r in order))
for arm in arms:
    print(f"   arm {arm} against SMOOTH {per[arm].mean():+.3f}")
    for r in order:
        print(f"      arm {arm} minus {r:<12} {boot(per[arm] - rule[r])}; {both(per[arm] - rule[r])}")
print(f"\n   the rule with the highest mean is {best}; note that it is picked after the fact among {len(rule)}")
single = np.array([[readers[d][k] for k in keys] for d in sorted(readers)])
print(f"   single readers against {best}: ahead by mean in {int((single.mean(1) > rule[best].mean()).sum())} of {len(single)}; their means " + ", ".join(f"{d} {m:+.3f}" for d, m in zip(sorted(readers), single.mean(1))))
print("\nD. Dataset by dataset: SMOOTH is 0; arm N, arm K, then the rules")
for i, k in enumerate(keys):
    print(f"   {cases[k]['name']:<36} N {per['N'][i]:+.2f}  K {per['K'][i]:+.2f}  " + "  ".join(f"{r} {rule[r][i]:+.2f}" for r in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP", "CRITslow", "FORWARD", "FORWARDslow")))
