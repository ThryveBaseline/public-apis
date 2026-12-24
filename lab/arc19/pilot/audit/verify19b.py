"""ARC-19 pilot: the author's own re-computation of figures first given by the second check of the result text
(audit/check2/CHECK_REPORT.md). Written after that report had been read, so nothing here was predicted: each line sets
the value computed here beside the figure the report gives and says whether the two agree at the printed precision.
Fits nothing, asks no reader.   python3 -s -B verify19b.py <pilot dir>
The loaders, the judged answers, the rules and the intervals are those of verify19.py, copied unchanged."""
import collections
import csv
import json
import math
import os
import re
import sys

import numpy as np

P = sys.argv[1]; RES = 0.001; TIE = 1e-6; bad = 0
JUDGED = {("015", "N1"), ("015", "N2"), ("015", "N3"), ("028", "N3"), ("031", "N1")}
SLOW = lambda l: l["family"] in ("line", "sat", "mm", "log") or (l["family"] == "pow" and l["dial"] < 1)
dstr = lambda dial: "" if dial is None else ("/".join(f"{x:g}" for x in dial) if isinstance(dial, list) else f"{dial:g}")
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

cases = {}
for f in sorted(os.listdir(os.path.join(P, "ceiling"))):
    if not f.endswith(".json"):
        continue
    d = json.load(open(os.path.join(P, "ceiling", f))); sv = dict(d["saved"]); sm = sv["SMOOTH"]; w = json.load(open(os.path.join(P, "posthoc2", "forward", f)))
    L = lambda r, sm=sm: math.log(max(sm, RES) / max(r, RES))
    laws = [dict(l, key=(l["family"], dstr(l["dial"])), adv=L(l["rmse"])) for l in d["laws"]]
    for i, l in enumerate(sorted(laws, key=lambda l: l["rmse"])):
        l["rank"] = i + 1
    fw = {(r["family"], dstr(r["dial"])): r for r in w["forward"]}
    for l in laws:
        l["fw"] = fw[l["key"]].get("fw_rmse")
    cases[f[:3]] = {"name": d["dataset"], "laws": {l["key"]: l for l in laws}, "list": laws, "L": L, "w": w, "saved": sv, "held": d["held_out"], "subjects": d["subjects"]}
keys = sorted(cases); n = len(keys); name = lambda k: cases[k]["name"]


def names_it(k, rec):
    item = name(k).split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a:
        return False
    if b.replace(" ", "") in a.replace(" ", ""):
        return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)


readers = {}
for d in sorted(os.listdir(os.path.join(P, "readers"))):
    p = os.path.join(P, "readers", d, "answers.csv")
    if not os.path.isfile(p):
        continue
    rows = {r["key"].strip().zfill(3): r for r in csv.DictReader(open(p, newline=""))}; a = {}
    for k in keys:
        r = rows.get(k, {}); fam = (r.get("family") or "").strip(); dial = (r.get("dial") or "").strip()
        try:
            dial = "/".join(f"{float(x):g}" for x in dial.split("/")) if dial else ""
        except ValueError:
            dial = "?"
        try:
            conf = float(r.get("confidence") or "nan")
        except ValueError:
            conf = float("nan")
        rec = (r.get("recognised") or "").strip(); l = cases[k]["laws"].get((fam, dial)) or cases[k]["laws"][("line", "")]
        a[k] = {"law": l, "adv": l["adv"], "conf": conf, "rec": rec, "named": bool(rec), "mech": names_it(k, rec), "right": names_it(k, rec) or (k, d) in JUDGED}
    readers[d] = a
R = {arm: [readers[d] for d in sorted(readers) if d[0] == arm] for arm in "KNS"}
per = {arm: np.array([np.mean([a[k]["adv"] for a in R[arm]]) for k in keys]) for arm in "KNS"}
pick = lambda k, test, by: (max if by == "J" else min)((l for l in cases[k]["list"] if test(l) and l[by] is not None), key=lambda l: l[by])
ALL = lambda l: True
FS = [pick(k, SLOW, "fw") for k in keys]; fs = np.array([l["adv"] for l in FS]); best = np.array([max(l["adv"] for l in cases[k]["list"]) for k in keys])
rule = {"NAIVE": None, "DRIFT": None, "DAMPED": None, "DAMPEDP": None}
for lab in list(rule):
    rule[lab] = np.array([cases[k]["L"](cases[k]["w"]["classical"][lab]) for k in keys])
rule.update({"CRIT": np.array([pick(k, ALL, "J")["adv"] for k in keys]), "CRITslow": np.array([pick(k, SLOW, "J")["adv"] for k in keys]), "FORWARD": np.array([pick(k, ALL, "fw")["adv"] for k in keys]),
             "FORWARDslow": fs, "FORWARDls": np.array([pick(k, lambda l: l["family"] in ("line", "sat"), "fw")["adv"] for k in keys])})


def ci(v, seed=19, B=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)]
    return f"{v.mean():+.3f} [{np.quantile(m, 0.025):+.3f}, {np.quantile(m, 0.975):+.3f}]"


def ci2(a, b, seed=19, B=2000, f="+.3f"):
    a, b = np.asarray(a, float), np.asarray(b, float); rng = np.random.default_rng(seed); m = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(B)]
    return f"{a.mean() - b.mean():{f}} [{np.quantile(m, 0.025):{f}}, {np.quantile(m, 0.975):{f}}]"


def abl(v):
    v = np.asarray(v, float); return f"ahead {int((v > TIE).sum())}, behind {int((v < -TIE).sum())}, level {int((abs(v) <= TIE).sum())}"


def chk(label, here, audit):
    global bad
    ok = str(here) == str(audit); bad += not ok; print(f"   {label}: {here}   | the second check: {audit}   | {'agrees' if ok else 'DIFFERS'}")



N = R["N"]; ix = {k: i for i, k in enumerate(keys)}
nright = {k: sum(a[k]["right"] for a in N) for k in keys}; g14 = [ix[k] for k in keys if nright[k] >= 2]; g18 = [ix[k] for k in keys if nright[k] == 0]; g4 = [ix[k] for k in keys if nright[k] == 1]
lead = per["N"] - fs; short = lambda k: name(k)
print(f"Groups by how many numbers-only readers named the dataset right (the text's judgment): none {len(g18)}, one {len(g4)}, two or three {len(g14)}")

print("\n1. Every chooser on the two groups (mean against SMOOTH on the 14 | on the 18)")
table = [("arm K", per["K"]), ("arm N", per["N"]), ("arm S", per["S"])] + [(k, v) for k, v in rule.items()] + [("the best shape in hindsight", best)]
lower = []
for lab, v in table:
    m14, m18 = v[g14].mean(), v[g18].mean(); lower.append(m14 < m18); print(f"   {lab:<28} {m14:+.3f} | {m18:+.3f}   {'lower on the 14' if m14 < m18 else 'HIGHER on the 14'}")
chk("the criterion among all 35 shapes on the 14 | on the 18", f"{rule['CRIT'][g14].mean():+.3f} | {rule['CRIT'][g18].mean():+.3f}", "-0.225 | -0.499")
chk("choosers lower on the 14, of the " + str(len(table)), sum(lower), 12)
chk("rules of the nine that are lower on the 14", sum(rule[k][g14].mean() < rule[k][g18].mean() for k in rule), 8)

print("\n2. The arm's gap to the best shape in hindsight")
chk("by dataset, on the 14 | on the 18", f"{(best - per['N'])[g14].mean():.3f} | {(best - per['N'])[g18].mean():.3f}", "0.110 | 0.182")
ans = [(k, a[k]) for a in N for k in keys]
chk("by answer, the 44 named right | the 63 naming nothing", f"{np.mean([best[ix[k]] - x['adv'] for k, x in ans if x['right']]):.3f} | {np.mean([best[ix[k]] - x['adv'] for k, x in ans if not x['named']]):.3f}", "0.098 | 0.183")

print("\n3. Where arm N's lead over FORWARDslow sits inside each group")
for lab, g, want in (("the 18 none named right", g18, ("+1.65", "+1.65", "+0.031")), ("the 14 two or three named right", g14, (None, None, "+0.067"))):
    v = lead[g]; o = np.argsort(-v); top = [(keys[g[i]], v[i]) for i in o[:3]]; tr = np.sort(v)[2:-2].mean()
    print(f"   {lab}: sum {v.sum():+.2f}; three largest " + ", ".join(f"{short(k)} {x:+.2f}" for k, x in top) + f" (sum {sum(x for _, x in top):+.2f}); without two at each end {tr:+.3f}; median {np.median(v):+.3f}; {abl(v)}")
    if want[0]:
        chk("   the group's sum", f"{v.sum():+.2f}", want[0]); chk("   its three largest summed", f"{sum(x for _, x in top):+.2f}", want[1])
        chk("   the three", ", ".join(sorted(short(k) for k, _ in top)), ", ".join(sorted(["agridat/hanks.sprinkler", "fpp3/aus_fertility", "fishdata/juvenile_growth"])))
    chk("   without two at each end", f"{tr:+.3f}", want[2])

print("\n4. The six datasets with the largest lead, by how many numbers-only readers named each right")
o = np.argsort(-lead)[:6]; s3 = 0.0; s0 = 0.0
for i in o:
    k = keys[i]; print(f"   {short(k):<40} lead {lead[i]:+.2f}   named right by {nright[k]} of 3"); s3 += lead[i] * (nright[k] == 3); s0 += lead[i] * (nright[k] == 0)
chk("named right by all three, by none, by one or two (datasets)", f"{sum(nright[keys[i]] == 3 for i in o)}, {sum(nright[keys[i]] == 0 for i in o)}, {sum(nright[keys[i]] in (1, 2) for i in o)}", "3, 3, 0")
chk("their summed leads (all three | none) and the six together", f"{s3:+.2f} | {s0:+.2f}; {lead[o].sum():+.2f}", "+1.73 | +1.65; +3.38")

print("\n5. Column names of the public documentation index in the numbers-only readers' notes")
doc = {}
for i, line in enumerate(open(os.path.join(P, "tools", "doclist.txt"))):
    t = line.split()
    if len(t) >= 3:
        doc[f"{t[0]}/{t[1]}"] = t[2:]
hits = []
for d in sorted(readers):
    if d[0] != "N":
        continue
    for k in keys:
        rec = readers[d][k]["rec"]; win = open(os.path.join(P, "windows", k + ".txt")).read()
        for col in doc.get(name(k), []):
            if len(col) >= 5 and re.search(r"(?<![A-Za-z0-9_])" + re.escape(col) + r"(?![A-Za-z0-9_])", rec) and col not in win:
                hits.append((d, k, name(k), col)); print(f"   {d}, case {k} ({name(k)}): the note has the column name '{col}', which is not in the case file")
chk("column names of five letters or more found so, as reader/dataset/name", "; ".join(f"{d} {nm} {c}" for d, k, nm, c in hits), "N2 wooldridge/driving totfatrte; N2 wooldridge/mathpnl math4")
print(f"\n{bad} line(s) differ from the second check's figures")
