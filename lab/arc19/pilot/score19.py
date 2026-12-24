"""ARC-19 pilot: score the readers' choices by looking them up in the saved fits of every menu shape (no new fit).
  python3 -s -B score19.py <ceiling dir> <readers dir>
For each reader folder <arm><r>/answers.csv: the error of the chosen shape beyond the window against SMOOTH's, as
log(SMOOTH's RMSE / the shape's RMSE), errors floored at 0.001. An answer that is not in the menu counts as the line."""
import csv
import json
import math
import os
import sys

import numpy as np

ceil, rd = sys.argv[1], sys.argv[2]; RES = 0.001; TIE = 1e-6
cases = {}
for f in sorted(os.listdir(ceil)):
    d = json.load(open(os.path.join(ceil, f))); laws = {}
    for l in d["laws"]:
        dial = l["dial"]; laws[(l["family"], "" if dial is None else ("/".join(f"{x:g}" for x in dial) if isinstance(dial, list) else f"{dial:g}"))] = l
    cases[f[:3]] = {"name": d["dataset"], "laws": laws, "smooth": dict(d["saved"])["SMOOTH"]}
keys = sorted(cases)


def adv(k, fam, dial):
    c = cases[k]; l = c["laws"].get((fam, dial)) or c["laws"][("line", "")]
    return math.log(max(c["smooth"], RES) / max(l["rmse"], RES))


def boot(v, seed=19, n=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]
    return f"{v.mean():+.3f} [{np.quantile(m, 0.025):+.3f}, {np.quantile(m, 0.975):+.3f}] ahead {int((v > TIE).sum())}, behind {int((v < -TIE).sum())} of {len(v)}; median {np.median(v):+.3f}"


readers = {}
for d in sorted(os.listdir(rd)):
    p = os.path.join(rd, d, "answers.csv")
    if not os.path.isfile(p):
        continue
    rows = {r["key"].strip().zfill(3): r for r in csv.DictReader(open(p, newline=""))}; a = {}; bad = 0
    for k in keys:
        r = rows.get(k, {}); fam = (r.get("family") or "").strip(); dial = (r.get("dial") or "").strip()
        try:
            dial = "/".join(f"{float(x):g}" for x in dial.split("/")) if dial else ""
        except ValueError:
            dial = "?"
        ok = (fam, dial) in cases[k]["laws"]; bad += not ok
        try:
            conf = float(r.get("confidence") or "nan")
        except ValueError:
            conf = float("nan")
        a[k] = {"fam": fam if ok else "line", "dial": dial if ok else "", "adv": adv(k, fam, dial), "conf": conf, "rec": (r.get("recognised") or "").strip()}
    readers[d] = a
    print(f"{d}: answers not in the menu (counted as the line) {bad}; forced choice against SMOOTH {boot([a[k]['adv'] for k in keys])}")
    print(f"     families chosen: " + ", ".join(f"{f} {sum(a[k]['fam'] == f for k in keys)}" for f in ("line", "sat", "mm", "pow", "log", "logis", "exp")) + f"; said recognised in {sum(bool(a[k]['rec']) for k in keys)}")
arms = sorted({d[0] for d in readers}); per = {}
print()
for arm in arms:
    rs = [readers[d] for d in sorted(readers) if d[0] == arm]; per[arm] = np.array([np.mean([a[k]["adv"] for a in rs]) for k in keys])
    sw = np.array([np.mean([a[k]["adv"] if a[k]["conf"] >= 0.5 else 0.0 for a in rs]) for k in keys])
    same = sum(len({a[k]["fam"] for a in rs}) == 1 for k in keys)
    print(f"arm {arm} ({len(rs)} readers, each dataset the mean over readers): against SMOOTH {boot(per[arm])}")
    print(f"     with the switch (the shape where confidence is at least 0.5, SMOOTH otherwise): {boot(sw)}; shapes used in {np.mean([[a[k]['conf'] >= 0.5 for k in keys] for a in rs]):.2f} of answers")
    print(f"     all readers chose the same family in {same} of {len(keys)} cases")
print()
for a, b in (("K", "N"), ("K", "S"), ("N", "S")):
    if a in per and b in per:
        print(f"{a} minus {b}: {boot(per[a] - per[b])}")
if "K" in per:
    rs = [readers[d] for d in sorted(readers) if d[0] == "K"]; rec = [k for k in keys if sum(bool(a[k]["rec"]) for a in rs) * 2 > len(rs)]
    print(f"\ncases most K readers said they recognised: {len(rec)}" + (f"; K against SMOOTH on those {np.mean([per['K'][keys.index(k)] for k in rec]):+.3f}, on the other {len(keys) - len(rec)} {np.mean([per['K'][keys.index(k)] for k in keys if k not in rec]):+.3f}" if rec and len(rec) < len(keys) else ""))
    print("K, dataset by dataset (mean over readers): " + ", ".join(f"{cases[k]['name']} {per['K'][i]:+.2f}" for i, k in enumerate(keys)))
