"""ARC-19 pilot: the author's own re-computation of figures given by the audit of the result text (AUDIT_REPORT.md).
Written after the audit's report had been read, so nothing here was predicted: each line sets the value computed here
beside the figure the report gives and says whether the two agree at the printed precision. Fits nothing, asks no reader.
  python3 -s -B verify19.py <pilot dir>
Advantage = log(SMOOTH's RMSE beyond the window / the choice's), errors floored at 0.001, as in score19.py.
JUDGED: the five numbers-only answers the result text counts as naming the right dataset under another name, beyond the
39 the mechanical match of posthoc1/read19.py accepts. Intervals: 2,000 resamples of datasets, seed 19; for the
difference of two groups of datasets each group is resampled on its own."""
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
    ok = str(here) == str(audit); bad += not ok; print(f"   {label}: {here}   | the audit: {audit}   | {'agrees' if ok else 'DIFFERS'}")


N = R["N"]; ans = [(k, i, a[k]) for i, a in enumerate(N) for k in keys]; ix = {k: i for i, k in enumerate(keys)}
desc = lambda v: f"{np.mean(v):+.3f}, median {np.median(v):+.3f}, ahead in {np.mean(np.array(v) > TIE):.2f}"
print("1. Numbers-only answers by whether they name the dataset (means over answers)")
v44 = [x["adv"] for k, i, x in ans if x["right"]]; v39 = [x["adv"] for k, i, x in ans if x["mech"]]; v63 = [x["adv"] for k, i, x in ans if not x["named"]]; v5 = [x["adv"] for k, i, x in ans if x["right"] and not x["mech"]]
chk(f"named and right by the text's judgment ({len(v44)} answers)", desc(v44), "+0.157, median -0.023, ahead in 0.43")
chk(f"named and right by the mechanical match ({len(v39)})", desc(v39), "+0.078, median -0.024, ahead in 0.38")
chk(f"naming nothing ({len(v63)})", desc(v63), "+0.375, median +0.313, ahead in 0.83")
chk(f"the {len(v5)} answers judged right beyond the match, mean", f"{np.mean(v5):+.3f}", "+0.775")
dm = [np.mean([a[k]["adv"] for a in N if a[k]["mech"]]) for k in keys if any(a[k]["mech"] for a in N)]; dn = [np.mean([a[k]["adv"] for a in N if not a[k]["named"]]) for k in keys if any(not a[k]["named"] for a in N)]
chk("by dataset: datasets with a mechanically matched answer, and their mean", f"{len(dm)}, {np.mean(dm):+.3f}", "16, +0.083"); chk("by dataset: datasets with an answer naming nothing, and their mean", f"{len(dn)}, {np.mean(dn):+.3f}", "24, +0.343")

print("\n2. Datasets by how many numbers-only readers named them right")
cnt = np.array([sum(a[k]["right"] for a in N) for k in keys]); cm = np.array([sum(a[k]["mech"] for a in N) for k in keys]); g0, g1, g2 = cnt == 0, cnt == 1, cnt >= 2; m0, m2 = cm == 0, cm >= 2; kn = per["K"] - per["N"]
chk("by the text's judgment: datasets none / one / two or three", f"{g0.sum()}, {g1.sum()}, {g2.sum()}", "18, 4, 14"); chk("   arm N on each", f"{per['N'][g0].mean():+.3f}, {per['N'][g1].mean():+.3f}, {per['N'][g2].mean():+.3f}", "+0.432, +0.073, +0.159")
chk("   K minus N on none / two or three", f"{kn[g0].mean():+.3f}, {kn[g2].mean():+.3f}", "+0.086, -0.039")
chk("by the mechanical match: datasets none / two or three, arm N", f"{m0.sum()}, {m2.sum()}, {per['N'][m0].mean():+.3f}, {per['N'][m2].mean():+.3f}", "20, 13, +0.447, +0.072")
chk("the datasets the judgment moves out of 'none'", ", ".join(name(k) for i, k in enumerate(keys) if m0[i] and not g0[i]), "usdatasets/voter_count_spec_tbl_df, agridat/miguez.biomass")

print("\n3. What every chooser does on those groups (two or three named it right | none did)")
chk("best shape in hindsight", f"{best[g2].mean():+.3f} | {best[g0].mean():+.3f}", "+0.270 | +0.614"); chk("FORWARDslow", f"{fs[g2].mean():+.3f} | {fs[g0].mean():+.3f}", "+0.023 | +0.340")
chk("the same with the mechanical grouping", f"{best[m2].mean():+.3f} and {fs[m2].mean():+.3f} | {best[m0].mean():+.3f} and {fs[m0].mean():+.3f}", "+0.191 and -0.075 | +0.619 and +0.372")
chk("arm N as a share of the best in hindsight", f"{per['N'][g2].mean() / best[g2].mean():.2f} | {per['N'][g0].mean() / best[g0].mean():.2f}", "0.59 | 0.70")

print("\n4. Standing among the 35 shapes (rank 1 = lowest error beyond the window)")
r44 = [x["law"]["rank"] for k, i, x in ans if x["right"]]; r63 = [x["law"]["rank"] for k, i, x in ans if not x["named"]]; f44 = [FS[ix[k]]["rank"] for k, i, x in ans if x["right"]]; f63 = [FS[ix[k]]["rank"] for k, i, x in ans if not x["named"]]
chk("answers naming the right dataset: in the best five, median rank", f"{np.mean(np.array(r44) <= 5):.2f}, {np.median(r44):.0f}", "0.68, 3"); chk("answers naming nothing: in the best five, median rank", f"{np.mean(np.array(r63) <= 5):.2f}, {np.median(r63):.0f}", "0.35, 7")
chk("FORWARDslow's pick on the same cells: in the best five", f"{np.mean(np.array(f44) <= 5):.2f}, {np.mean(np.array(f63) <= 5):.2f}", "0.39, 0.30")
t5 = np.array([np.mean([a[k]["law"]["rank"] <= 5 for a in N]) for k in keys]); f5 = np.array([float(l["rank"] <= 5) for l in FS])
chk("by dataset, share of the arm's answers in the best five (named | not)", f"{t5[g2].mean():.2f} | {t5[g0].mean():.2f}; difference {ci2(t5[g2], t5[g0], f='+.2f')}", "0.69 | 0.33; difference +0.36 [+0.07, +0.62]")
chk("   FORWARDslow's pick on those datasets", f"{f5[g2].mean():.2f} | {f5[g0].mean():.2f}", "0.36 | 0.28"); chk("   the same with the mechanical grouping", f"{t5[m2].mean():.2f} | {t5[m0].mean():.2f}; difference {ci2(t5[m2], t5[m0], f='+.2f')}", "0.67 | 0.38; difference +0.28 [-0.01, +0.56]")

print("\n5. Arm N's lead over the rules on those groups")
lead = per["N"] - fs
chk("over FORWARDslow where two or three named it right", f"{ci(lead[g2])} {abl(lead[g2])}, median {np.median(lead[g2]):+.3f}", "+0.136 [+0.015, +0.276] ahead 8, behind 4, level 2, median +0.073")
chk("over FORWARDslow where none did", f"{ci(lead[g0])} {abl(lead[g0])}, median {np.median(lead[g0]):+.3f}", "+0.092 [+0.001, +0.216] ahead 9, behind 7, level 2, median +0.000")
chk("the difference of the two leads", ci2(lead[g2], lead[g0]), "+0.044 [-0.125, +0.224]"); chk("with the mechanical grouping", f"{ci(lead[m2])} | {ci(lead[m0])} {abl(lead[m0])}", "+0.147 [+0.012, +0.308] | +0.075 [-0.009, +0.187] ahead 9, behind 9, level 2")
big = [r for r in rule if (per["N"] - rule[r])[g2].mean() > (per["N"] - rule[r])[g0].mean()]
chk("rules against which the lead is larger on the named datasets", f"{len(big)} of {len(rule)}; smaller against " + ", ".join(f"{r} ({(per['N'] - rule[r])[g2].mean():+.3f} against {(per['N'] - rule[r])[g0].mean():+.3f})" for r in rule if r not in big), "7 of 9; smaller against CRIT (+0.384 against +0.931), CRITslow (+0.135 against +0.225)")
six = ("agridat/hanks.sprinkler", "agridat/diggle.cow", "AER/USSeatBelts", "fpp3/aus_fertility", "fishdata/juvenile_growth", "wooldridge/mathpnl")
chk("of the six datasets with the largest lead, those all three numbers-only readers named right", ", ".join(name(k) for i, k in enumerate(keys) if name(k) in six and cnt[i] == 3), "agridat/diggle.cow, AER/USSeatBelts, wooldridge/mathpnl")
within = [(np.mean([a[k]["adv"] for a in N if a[k]["right"]]) - np.mean([a[k]["adv"] for a in N if not a[k]["named"]])) for k in keys if any(a[k]["right"] for a in N) and any(not a[k]["named"] for a in N)]
chk("datasets with both a right-naming answer and one naming nothing; the naming answer", f"{len(within)}; {abl(within)}", "6; ahead 2, behind 2, level 2")

print("\n6. K minus N where no numbers-only reader named the dataset right")
o = sorted(((kn[i], name(k)) for i, k in enumerate(keys) if g0[i]), reverse=True); knamed = sum(sum(a[k]["named"] for a in R["K"]) >= 2 for i, k in enumerate(keys) if g0[i])
chk("the two largest", ", ".join(f"{b} {a:+.2f}" for a, b in o[:2]), "agridat/hanks.sprinkler +0.68, agridat/pederson.lettuce.repeated +0.34")
chk("their sum, the sum over the group, the mean without them", f"{o[0][0] + o[1][0]:+.2f}, {sum(a for a, b in o):+.2f}, {np.mean([a for a, b in o[2:]]):+.3f}", "+1.02, +1.56, +0.034")
chk("datasets of the group where at least two description-arm readers named a dataset", f"{knamed} of {g0.sum()}", "16 of 18")
o = sorted(((kn[i], name(k)) for i, k in enumerate(keys) if m0[i]), reverse=True)
chk("with the mechanical grouping: sum of the two, sum over the group, mean without them", f"{o[0][0] + o[1][0]:+.2f}, {sum(a for a, b in o):+.2f}, {np.mean([a for a, b in o[2:]]):+.3f}", "+1.02, +1.67, +0.036")

print("\n7. Keeping a rule to the slowing shapes")
c, cs, f, n_ = rule["CRIT"], rule["CRITslow"], rule["FORWARD"], per["N"]
chk("criterion: the step, and the distance to arm N", f"{cs.mean() - c.mean():.3f} of {n_.mean() - c.mean():.3f}", "0.510 of 0.675"); chk("criterion: medians before and after", f"{np.median(c):+.3f}, {np.median(cs):+.3f}", "-0.041, -0.008")
chk("criterion, paired step", ci(cs - c), "+0.510 [+0.185, +0.892]"); chk("forward error, paired step", ci(fs - f), "+0.213 [+0.039, +0.462]")

print("\n8. Numbers-only answers outside the slowing set")
out = [(k, i, x) for k, i, x in ans if not SLOW(x["law"])]; share = lambda rows: sum((x["adv"] - fs[ix[k]]) / len(N) for k, i, x in rows); three = ("agridat/hanks.sprinkler", "AER/USSeatBelts", "fishdata/juvenile_growth")
chk("answers, datasets", f"{len(out)} of {len(ans)}, {len({k for k, i, x in out})}", "16 of 108, 8"); chk("their part of the summed lead over FORWARDslow", f"{share(out):+.2f} of {lead.sum():+.2f}", "+1.37 of +3.61")
sub = [r for r in out if name(r[0]) in three]; chk("those on " + ", ".join(three), f"{len(sub)} answers, {share(sub):+.2f}", "7 answers, +1.36")
print("      families of the 16: " + ", ".join(f"{a} {b}" for a, b in collections.Counter(x["law"]["family"] for k, i, x in out).most_common()))

print("\n9. The reader's own dial against the criterion's dial in the reader's family (arm N)")
crit = lambda k, fam: max((l for l in cases[k]["list"] if l["family"] == fam), key=lambda l: l["J"]); dial = per["N"] - np.array([np.mean([crit(k, a[k]["law"]["family"])["adv"] for a in N]) for k in keys]); o = np.argsort(dial)
chk("the two largest", ", ".join(f"{name(keys[i])} {dial[i]:+.2f}" for i in o[::-1][:2]), "itsadug/eeg +1.46, agridat/diggle.cow +1.11"); chk("their sum, the sum over 36, the mean without two at each end", f"{dial[o[-2:]].sum():+.2f}, {dial.sum():+.2f}, {dial[o[2:-2]].mean():+.3f}", "+2.57, +4.39, +0.064")

print("\n10. Numbers-only answers with stated confidence under 0.5")
lo = [x["adv"] for k, i, x in ans if x["conf"] < 0.5]; chk("answers, ahead, behind, mean", f"{len(lo)}, {sum(v > TIE for v in lo)}, {sum(v < -TIE for v in lo)}, {np.mean(lo):+.3f}", "14, 6, 8, +0.092")

print("\n11. ARC-18's saved forms against the rules of post-hoc 2")
sv = {s: np.array([cases[k]["saved"][s] for k in keys]) for s in cases[keys[0]]["saved"]}; cl = {r: np.array([cases[k]["w"]["classical"][r] for k in keys]) for r in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP")}
chk("saved LINE against DRIFT, datasets with the same error to 1e-9, largest difference", f"{int((abs(sv['LINE'] - cl['DRIFT']) < 1e-9).sum())}, {abs(sv['LINE'] - cl['DRIFT']).max():.0e}", "36, 2e-14")
chk("saved forms with the error of NAIVE, DAMPED or DAMPEDP on all 36", str(sum(bool((abs(sv[s] - cl[r]) < 1e-9).all()) for s in sv for r in ("NAIVE", "DAMPED", "DAMPEDP"))), "0")
adv = lambda s: np.array([cases[k]["L"](cases[k]["saved"][s]) for k in keys]); t = adv("T18")
chk("the ARC-18 learner (T18) against SMOOTH", f"{ci(t)} ahead {int((t > TIE).sum())}, behind {int((t < -TIE).sum())}, median {np.median(t):+.3f}", "-0.192 [-0.462, +0.043] ahead 13, behind 23, median -0.031"); chk("saved CV against SMOOTH", ci(adv("CV")), "+0.099 [-0.019, +0.227]")

print("\n12. Where arm N's lead over FORWARDslow sits, from the unrounded values")
o = np.sort(lead); chk("within 0.05, within 0.10", f"{int((abs(lead) <= 0.05).sum())}, {int((abs(lead) <= 0.10).sum())}", "15, 26")
chk("positive differences and their sum, negative and theirs", f"{int((lead > TIE).sum())}, {lead[lead > TIE].sum():+.2f}, {int((lead < -TIE).sum())}, {lead[lead < -TIE].sum():+.2f}", "19, +4.26, 12, -0.65")
chk("six largest, six lowest, the 24 between and their mean", f"{o[-6:].sum():+.2f}, {o[:6].sum():+.2f}, {o[6:-6].sum():+.2f}, {o[6:-6].mean():+.3f}", "+3.38, -0.60, +0.84, +0.035")

print("\n13. Arm N against the best shape in hindsight")
chk("means, medians and their ratios", f"{per['N'].mean():+.3f} of {best.mean():+.3f} = {per['N'].mean() / best.mean():.2f}; {np.median(per['N']):+.3f} of {np.median(best):+.3f} = {np.median(per['N']) / np.median(best):.2f}", "+0.286 of +0.433 = 0.66; +0.095 of +0.378 = 0.25")

print("\n14. What the numbers-only readers wrote that is in no case file")
k = [x for x in keys if name(x) == "agridat/diggle.cow"][0]; w = open(os.path.join(P, "windows", k + ".txt")).read(); num = lambda t, s: len(re.findall(r"(?<![\d.])" + t + r"(?![\d.])", s))
chk("agridat/diggle.cow: readers whose note holds the number 23; times the number 23 stands in its case file; held-out values a subject", f"{sum(num('23', a[k]['rec']) > 0 for a in N)} of {len(N)}; {num('23', w)}; {cases[k]['held']}/{cases[k]['subjects']} = {cases[k]['held'] / cases[k]['subjects']:.1f}", "3 of 3; 0; 467/26 = 18.0")
for i, a in enumerate(N):
    print(f"      N{i + 1}: {a[k]['rec']}")
k = [x for x in keys if name(x) == "wooldridge/driving"][0]; allw = "".join(open(os.path.join(P, "windows", f)).read() for f in sorted(os.listdir(os.path.join(P, "windows"))) if f.endswith(".txt")); doc = open(os.path.join(P, "tools", "doclist.txt")).read()
chk("wooldridge/driving: readers whose note holds the outcome's column name 'totfatrte'; in any case file; in tools/doclist.txt", f"{sum('totfatrte' in a[k]['rec'] for a in N)}; {'totfatrte' in allw}; {'totfatrte' in doc}", "1; False; True")

print("\n15. The swapped-description arm")
swap = json.load(open(os.path.join(P, "readers", "swap.json"))); S = R["S"]
chk("answers that name a dataset: arm S, arm N", f"{sum(a[k]['named'] for a in S for k in keys)} of {len(S) * n}, {sum(a[k]['named'] for a in N for k in keys)}", "94 of 108, 45")
chk("arm S answers matched to the case's own dataset; to the dataset of the description the case carried", f"{sum(a[k]['mech'] for a in S for k in keys)}; {sum(names_it(swap[k], a[k]['rec']) for a in S for k in keys)}", "82; 0")
chk("cases the swap leaves in place", str(sum(swap[k] == k for k in keys)), "0")

print("\n16. Agreement inside the numbers-only arm, and other rules with no reader")
same = np.mean([[u[k]["law"]["key"] == v[k]["law"]["key"] for k in keys] for u in N for v in N if u is not v]); chk("pairs of numbers-only readers with the same shape", f"{same:.2f}", "0.40")
fixed = {key: np.array([cases[k]["laws"][key]["adv"] for k in keys]) for key in cases[keys[0]]["laws"]}; bm = max(fixed, key=lambda q: fixed[q].mean()); bmed = max(fixed, key=lambda q: np.median(fixed[q]))
chk("best single fixed shape by the mean", f"{fixed[bm].mean():+.3f}", "+0.067"); chk("best single fixed shape by the median, and its count", f"{np.median(fixed[bmed]):+.3f}, {abl(fixed[bmed])}", "+0.042, ahead 20, behind 16, level 0")
fam = lambda fa: np.array([crit(k, fa)["adv"] for k in keys]); mm = fam("mm"); chk("criterion among the mm shapes: median and count", f"{np.median(mm):+.3f}, {abl(mm)}", "+0.035, ahead 20, behind 16, level 0")
top = max([v.mean() for v in fixed.values()] + [fam(fa).mean() for fa in {l["family"] for l in cases[keys[0]]["list"]}] + [r.mean() for r in rule.values()] + [adv(s).mean() for s in sv if s != "SMOOTH"])
chk("highest mean of any rule with no reader computed here (single shapes, criterion in one family, the nine rules, ARC-18's saved forms)", f"{top:+.3f}", "+0.186")
print(f"\nlines that differ from the audit's figure: {bad}")
