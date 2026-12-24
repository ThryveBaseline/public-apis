"""ARC-19 pilot, post-hoc 1: readings of the nine readers' answers made after the scores were seen. Fits nothing and
asks no reader: every figure is a lookup in the saved fits of the 35 menu shapes and in the answers files.
  python3 -s -B read19.py <ceiling dir> <readers dir>
Advantage = log(SMOOTH's RMSE beyond the window / the shape's), errors floored at 0.001, as in score19.py."""
import collections
import csv
import json
import math
import os
import re
import sys

import numpy as np

ceil, rd = sys.argv[1], sys.argv[2]; RES = 0.001; TIE = 1e-6
SLOW = lambda l: l["family"] in ("line", "sat", "mm", "log") or (l["family"] == "pow" and l["dial"] < 1)


def dstr(dial):
    return "" if dial is None else ("/".join(f"{x:g}" for x in dial) if isinstance(dial, list) else f"{dial:g}")


cases = {}
for f in sorted(os.listdir(ceil)):
    if not f.endswith(".json"):
        continue
    d = json.load(open(os.path.join(ceil, f))); sm = dict(d["saved"])["SMOOTH"]
    laws = [dict(l, key=(l["family"], dstr(l["dial"])), adv=math.log(max(sm, RES) / max(l["rmse"], RES))) for l in d["laws"]]
    order = sorted(laws, key=lambda l: l["rmse"])
    for i, l in enumerate(order):
        l["rank"] = i + 1
    cases[f[:3]] = {"name": d["dataset"], "laws": {l["key"]: l for l in laws}, "list": laws, "best": order[0]}
keys = sorted(cases); n = len(keys)


def boot(v, seed=19, B=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)]
    return f"{v.mean():+.3f} [{np.quantile(m, 0.025):+.3f}, {np.quantile(m, 0.975):+.3f}] ahead {int((v > TIE).sum())}, behind {int((v < -TIE).sum())} of {len(v)}; median {np.median(v):+.3f}"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def names_it(k, rec):
    """True when the reader's text holds the dataset's item name: as one string, or every word of it of 3 letters or more."""
    item = cases[k]["name"].split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a:
        return False
    if b.replace(" ", "") in a.replace(" ", ""):
        return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)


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
        l = cases[k]["laws"].get((fam, dial)) or cases[k]["laws"][("line", "")]
        try:
            conf = float(r.get("confidence") or "nan")
        except ValueError:
            conf = float("nan")
        rec = (r.get("recognised") or "").strip()
        a[k] = {"law": l, "conf": conf, "rec": rec, "named": bool(rec), "right": names_it(k, rec)}
    readers[d] = a
arms = sorted({d[0] for d in readers}); R = {arm: [readers[d] for d in sorted(readers) if d[0] == arm] for arm in arms}
per = {arm: np.array([np.mean([a[k]["law"]["adv"] for a in R[arm]]) for k in keys]) for arm in arms}

print("A. Both ends left out (the two highest and the two lowest datasets of each row's own values)")
rowsA = [(f"arm {arm} against SMOOTH", per[arm]) for arm in arms] + [(f"{a} minus {b}", per[a] - per[b]) for a, b in (("K", "N"), ("K", "S"), ("N", "S")) if a in per and b in per]
for lab, v in rowsA:
    o = np.argsort(v); cut = v[o[2:-2]]
    print(f"   {lab:<22} all {v.mean():+.3f}; without 2 at each end {boot(cut)}")
    print(f"   {'':<22} lowest: " + ", ".join(f"{cases[keys[i]]['name']} {v[i]:+.2f}" for i in o[:2]) + "; highest: " + ", ".join(f"{cases[keys[i]]['name']} {v[i]:+.2f}" for i in o[-2:]))

print("\nB. Naming the dataset. 'right' = the reader's text holds the item name of the case's dataset (a mechanical match; the")
print("   named answers it does not match are listed below for the numbers-only arm, to be judged by eye)")
for arm in arms:
    for cls, test in (("named and right", lambda x: x["right"]), ("named, not matched", lambda x: x["named"] and not x["right"]), ("not named", lambda x: not x["named"])):
        v = [a[k]["law"]["adv"] for a in R[arm] for k in keys if test(a[k])]
        print(f"   arm {arm} {cls:<19} {len(v):3d} of {len(R[arm]) * n} answers; advantage {np.mean(v):+.3f}, median {np.median(v):+.3f}, ahead of SMOOTH in {np.mean(np.array(v) > TIE):.2f}" if v else f"   arm {arm} {cls:<19}   0")
    print(f"   arm {arm} per reader, named and right: " + ", ".join(str(sum(a[k]["right"] for k in keys)) for a in R[arm]))
if "N" in R:
    nr = np.array([sum(a[k]["right"] for a in R["N"]) for k in keys])
    for lab, m in (("no numbers-only reader named it right", nr == 0), ("one did", nr == 1), ("two or three did", nr >= 2)):
        if m.any():
            print(f"   datasets where {lab}: {int(m.sum())}; arm N {per['N'][m].mean():+.3f}" + (f", arm K {per['K'][m].mean():+.3f}, K minus N {(per['K'] - per['N'])[m].mean():+.3f}" if "K" in per else ""))
    print("   numbers-only answers that name something the match does not accept (case, dataset, reader, text):")
    for i, a in enumerate(R["N"]):
        for k in keys:
            if a[k]["named"] and not a[k]["right"]:
                print(f"      {k} {cases[k]['name']:<38} N{i + 1}: {a[k]['rec'][:90]}")

print("\nC. Rules that use no reader (from the saved fits; J is the learner's criterion inside the windows)")
crit = lambda k, test: max((l for l in cases[k]["list"] if test(l)), key=lambda l: l["J"])
rules = [("highest criterion among all 35", lambda l: True), ("highest criterion among the slowing shapes (line, sat, mm, log, pow below 1)", SLOW),
         ("highest criterion among sat", lambda l: l["family"] == "sat"), ("highest criterion among line and sat", lambda l: l["family"] in ("line", "sat"))]
for lab, test in rules:
    print(f"   {lab}: {boot([crit(k, test)['adv'] for k in keys])}")
    if test is SLOW:
        print("      families it takes: " + ", ".join(f"{f} {c}" for f, c in collections.Counter(crit(k, test)["family"] for k in keys).most_common()))
print(f"   best of the slowing shapes in hindsight: {boot([max(l['adv'] for l in cases[k]['list'] if SLOW(l)) for k in keys])}")
for arm in arms:
    cnt = collections.Counter(a[k]["law"]["key"] for a in R[arm] for k in keys); top = cnt.most_common(3)
    print(f"   arm {arm}: answers most often given " + ", ".join(f"{f} {d or '-'} ({c})" for (f, d), c in top) + f"; the first as one fixed shape for every dataset: {boot([cases[k]['laws'][top[0][0]]['adv'] for k in keys])}")
    slow = np.mean([SLOW(a[k]["law"]) for a in R[arm] for k in keys])
    own = np.array([np.mean([a[k]["law"]["adv"] for a in R[arm]]) for k in keys])
    cd = np.array([np.mean([crit(k, lambda l, f=a[k]["law"]["family"]: l["family"] == f)["adv"] for a in R[arm]]) for k in keys])
    print(f"   arm {arm}: share of answers that are slowing shapes {slow:.2f}; the reader's family with the criterion's dial {boot(cd)}")
    print(f"   arm {arm}: the reader's own dial minus the criterion's dial in the same family {boot(own - cd)}")

print("\nD. Where the answers stand among the 35 shapes (rank 1 = the lowest error beyond the window; a blind draw is in the best 5 in 0.14)")
for arm in arms:
    rk = np.array([a[k]["law"]["rank"] for a in R[arm] for k in keys]); fam = np.mean([a[k]["law"]["family"] == cases[k]["best"]["family"] for a in R[arm] for k in keys])
    print(f"   arm {arm}: in the best 5 in {np.mean(rk <= 5):.2f} of answers, in the best 10 in {np.mean(rk <= 10):.2f}, median rank {np.median(rk):.0f}; family of the best shape chosen in {fam:.2f}")
for lab, test in rules[:2]:
    rk = np.array([crit(k, test)["rank"] for k in keys]); print(f"   {lab}: in the best 5 in {np.mean(rk <= 5):.2f}, in the best 10 in {np.mean(rk <= 10):.2f}, median rank {np.median(rk):.0f}")

print("\nE. Stated confidence that the shape beats a flexible smoother, against what happened")
for arm in arms:
    c = np.array([a[k]["conf"] for a in R[arm] for k in keys]); y = np.array([a[k]["law"]["adv"] > TIE for a in R[arm] for k in keys], float); ok = ~np.isnan(c)
    hi = c[ok] >= 0.7; lo = c[ok] < 0.5
    print(f"   arm {arm}: mean confidence {c[ok].mean():.2f}, ahead of SMOOTH in {y[ok].mean():.2f}; squared error {np.mean((c[ok] - y[ok]) ** 2):.3f} (always saying the arm's own rate: {y[ok].var():.3f}; always 0.5: 0.250)")
    print(f"          confidence 0.7 or more: {int(hi.sum())} answers, ahead in {y[ok][hi].mean() if hi.any() else float('nan'):.2f}; under 0.5: {int(lo.sum())} answers, ahead in {y[ok][lo].mean() if lo.any() else float('nan'):.2f}")

print("\nF. Agreement on the family")
mode = {arm: [collections.Counter(a[k]["law"]["family"] for a in R[arm]).most_common(1)[0] for k in keys] for arm in arms}
for a, b in (("K", "N"), ("K", "S"), ("N", "S")):
    if a in mode and b in mode:
        both = [i for i in range(n) if mode[a][i][1] >= 2 and mode[b][i][1] >= 2]
        print(f"   {a} and {b}: a family taken by at least two readers in both arms in {len(both)} cases; the same family in {sum(mode[a][i][0] == mode[b][i][0] for i in both)} of them")
pairs = lambda x, y, same: np.mean([[u[k]["law"]["family"] == v[k]["law"]["family"] for k in keys] for u in x for v in y if (not same) or u is not v])
for arm in arms:
    print(f"   pairs of readers inside arm {arm}: same family in {pairs(R[arm], R[arm], True):.2f} of cases")
if "K" in R and "N" in R:
    print(f"   pairs of one K and one N reader: same family in {pairs(R['K'], R['N'], False):.2f} of cases")
