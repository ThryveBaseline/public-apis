"""ARC-17: further descriptive readings of the registered outputs, added after a fresh instance audited a draft of the
results text and asked for them.

    python3 -s -B summary17b.py results > results/summary17b.txt

Like summary17.py it reads only the committed outputs and fits nothing, and nothing printed here is a registered
expectation. Every reading was chosen after the outcome was seen, most of them by the auditor. The auditor computed its
own versions in its own scripts; this file recomputes them so that every figure the results text quotes comes from
committed code. Intervals resample datasets 2,000 times with this file's own generator, so their last digit can differ
from the auditor's."""
import json
import math
import os
import sys

import numpy as np

from summary17 import CLASSIC, adv, err, mean

TIE = 1e-6


def ival(v, rng):
    v = np.array(v, float); b = v[rng.integers(0, len(v), (2000, len(v)))].mean(1)
    return f"{v.mean():+.3f} [{np.quantile(b, 0.025):+.3f}, {np.quantile(b, 0.975):+.3f}]  ahead {int((v > TIE).sum())} behind {int((v < -TIE).sum())} level {int((abs(v) <= TIE).sum())}"


def rank(v):
    v = np.array(v, float); o = np.argsort(v, kind="stable"); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for x in set(v.tolist()):
        m = v == x; r[m] = r[m].mean()
    return r


def lr(c, num, den, key="rmse"):
    return math.log(c["forms"][num][key] / c["forms"][den][key])


def main(res):
    pool = json.load(open(os.path.join(res, "pool.json"))); rng = np.random.default_rng([17, 99])
    data = [(r, json.load(open(os.path.join(res, "real", r["result"])))) for r in pool["candidates"] if r["status"] == "in"]
    sp = lambda d: [c for c in d["cells"] if c["mode"] == "spread"]; sh = lambda d: [c for c in d["cells"] if c["mode"] == "shared"]
    names = [d["dataset"] for r, d in data]; D = len(data); A = lambda R, den="TOOL": [adv(sp(d), R, den) for r, d in data]
    allsp = [(d, c) for r, d in data for c in sp(d)]; allsh = [(d, c) for r, d in data for c in sh(d)]
    ad = lambda c: bool(c["forms"]["TOOL"]["terms"])

    print("1. The learner as it left the synthetic work (OLD), spread cells: mean over datasets of log(rival's error / OLD's), positive when OLD is better")
    for R in ("ALONE", "SMOOTH", "MEAN"):
        print(f"   OLD against {R:<7} {ival(A(R, 'OLD'), rng)}")
    print(f"   TOOLC against OLD  {ival(A('OLD', 'TOOLC'), rng)}   (the two additions, curves only)")
    print(f"   SMOOTH against MEAN {ival(A('MEAN', 'SMOOTH'), rng)}   (positive when SMOOTH is better)")

    print("\n2. TOOL against MEAN (one curve for the fleet, a free level per subject), by what the tool did; mean over cells of log(MEAN's error / TOOL's)")
    for lab, cs in (("spread cells where TOOL adopted a term", [c for d, c in allsp if ad(c)]), ("spread cells where it adopted nothing", [c for d, c in allsp if not ad(c)])):
        v = [lr(c, "MEAN", "TOOL") for c in cs]
        print(f"   {lab}: {len(cs)} cells, mean {mean(v):+.3f}, TOOL better in {sum(x > 0 for x in v)}")

    print("\n3. Two other error measures stored in every result file and read by no registered analysis (spread cells, dataset as the unit)")
    print("   'median': the median absolute error on held-out points; the figure is the mean of log(rival's / TOOL's), as for the registered error")
    print("   'hit': the share of held-out points within 0.25 (in units of the fleet's spread of window values); the figure is TOOL's minus the rival's")
    for R in ("SMOOTH", "CV", "MEAN", "SCALE", "ALONE", "OLD"):
        med = [mean([lr(c, R, "TOOL", "median") for c in sp(d)]) for r, d in data]
        hit = [mean([c["forms"]["TOOL"]["hit"] - c["forms"][R]["hit"] for c in sp(d)]) for r, d in data]
        print(f"   {R:<7} registered {ival(A(R), rng)}\n           median     {ival(med, rng)}\n           hit        {ival(hit, rng)}")
    print("   mean hit rate over datasets: " + ", ".join(f"{R} {mean([mean([c['forms'][R]['hit'] for c in sp(d)]) for r, d in data]):.3f}" for R in ("SMOOTH", "TOOL", "CV", "OLD", "SCALE", "MEAN", "ALONE", "LINE")))

    print("\n4. Verdicts that one dataset or one cell decides")
    v = A("SCALE"); tot = sum(v); fl = [(n, (tot - x) / (D - 1)) for x, n in zip(v, names) if (tot - x) / (D - 1) < 0]
    b = np.array(v)[rng.integers(0, D, (20000, D))].mean(1)
    print(f"   E5 (TOOL against SCALE below zero) failed at {mean(v):+.3f}. With one dataset left out the mean is below zero for {len(fl)} of {D}: " + ", ".join(f"{n} ({m:+.3f})" for n, m in fl) + f". Below zero in {100 * float((b < 0).mean()):.0f}% of 20,000 resamples of datasets")
    fam = [(d, c) for d, c in allsp if any("curves" in t["name"] for t in c["forms"]["TOOL"]["terms"])]; fv = [lr(c, "TOOLC", "TOOL") for d, c in fam]
    by = {}
    for (d, c), x in zip(fam, fv):
        by.setdefault(d["dataset"], []).append(x)
    top = max(by, key=lambda k: max(by[k])); rest = [x for (d, c), x in zip(fam, fv) if d["dataset"] != top]; srt = sorted(fv, reverse=True)
    print(f"   E11b (family against curves above zero) held at {mean(fv):+.3f} on {len(fv)} cells. Without the highest cell ({srt[0]:+.3f}, {top}): {mean(srt[1:]):+.3f}. Without all {len(by[top])} cells of {top}: {mean(rest):+.3f} on {len(rest)} cells. "
          f"The dataset's mean is below zero in {sum(mean(x) < 0 for x in by.values())} of {len(by)} datasets")
    v = A("OLD"); b = np.array(v)[rng.integers(0, D, (20000, D))].mean(1)
    print(f"   E3 (TOOL against OLD at least +0.10) held at {mean(v):+.3f}; the mean is under +0.10 in {100 * float((b < 0.10).mean()):.0f}% of 20,000 resamples; with one dataset left out it is never under +0.10: {all((sum(v) - x) / (D - 1) >= 0.10 for x in v)}")

    print("\n5. Fleet size (E18 was registered against BESTC only)")
    subj = [d["subjects_kept"] for r, d in data]; pop = names.index("tidyr/population")
    for R in ("BESTC", "SMOOTH", "CV", "MEAN", "ALONE"):
        a = A(R); rho = float(np.corrcoef(rank(subj), rank(a))[0, 1]); rs = rank(subj); ra = rank(a)
        perm = np.array([np.corrcoef(rs, ra[rng.permutation(D)])[0, 1] for _ in range(20000)]); p = float((abs(perm) >= abs(rho) - 1e-12).mean())
        keep = [i for i in range(D) if i != pop]; rho2 = float(np.corrcoef(rank([subj[i] for i in keep]), rank([a[i] for i in keep]))[0, 1])
        print(f"   rank correlation of subjects kept with the advantage against {R:<6} {rho:+.3f} (two-sided permutation p {p:.2f}); without tidyr/population {rho2:+.3f}")
    for R in ("BESTC", "SMOOTH"):
        a = A(R)
        for lab, test in (("under 30 subjects", lambda s: s < 30), ("30 to 99", lambda s: 30 <= s < 100), ("100 or more", lambda s: s >= 100)):
            idx = [i for i in range(D) if test(subj[i])]; wo = [i for i in idx if i != pop]
            print(f"   against {R:<6} {lab:<18} n={len(idx):>2}  mean {mean([a[i] for i in idx]):+.3f}  median {float(np.median([a[i] for i in idx])):+.3f}" + (f"  without tidyr/population: mean {mean([a[i] for i in wo]):+.3f} (n={len(wo)})" if len(wo) < len(idx) else ""))
    big = [(d["dataset"], d["subjects_read"], d["subjects_kept"]) for r, d in data if d["subjects_kept"] >= 100]
    print("   the datasets of 100 subjects or more, subjects read and kept: " + ", ".join(f"{n} {a} -> {b}" for n, a, b in big))

    print("\n6. The chooser's own loss, log(CV's error / BESTC's), beside the tool's figure against CV, for the groupings the results text uses")
    nad = [sum(ad(c) for c in sp(d)) for r, d in data]; loss = A("CV", "BESTC"); cv = A("CV")
    for lab, idx in (("under 30 subjects", [i for i in range(D) if subj[i] < 30]), ("30 to 99", [i for i in range(D) if 30 <= subj[i] < 100]), ("100 or more", [i for i in range(D) if subj[i] >= 100]),
                     ("TOOL adopted in no spread cell", [i for i in range(D) if nad[i] == 0]), ("in some", [i for i in range(D) if 0 < nad[i] < 3]), ("in every one", [i for i in range(D) if nad[i] == 3])):
        print(f"   {lab:<32} n={len(idx):>2}  chooser's loss {mean([loss[i] for i in idx]):+.3f}   TOOL against CV {mean([cv[i] for i in idx]):+.3f}")
    ls = [adv(sh(d), "CV", "BESTC") for r, d in data]
    print(f"   shared cells, all {D}: chooser's loss {mean(ls):+.3f} (the registered analysis computes it for spread cells only); TOOL against CV there {mean([adv(sh(d), 'CV') for r, d in data]):+.3f}")

    print("\n7. How often an adopted term left the tool worse than each subject alone (log(ALONE's error / TOOL's) in cells where TOOL adopted a term)")
    for lab, cells in (("spread", allsp), ("shared", allsh), ("all", allsp + allsh)):
        cs = [(d, c) for d, c in cells if ad(c)]; v = [lr(c, "ALONE", "TOOL") for d, c in cs]; o = sorted(zip(v, [f"{d['dataset']} {c['mode']} {c['seed']}" for d, c in cs]))
        print(f"   {lab}: {len(cs)} cells with a term; TOOL better than ALONE in {sum(x > TIE for x in v)}, worse in {sum(x < -TIE for x in v)}; mean {mean(v):+.3f}, median {float(np.median(v)):+.3f}; lowest: " + ", ".join(f"{n} {x:+.3f}" for x, n in o[:4]))
        if lab == "shared":
            print(f"      without the three lowest the mean of the other {len(v) - 3} is {mean([x for x, n in o[3:]]):+.3f}")
        if lab == "spread":
            print("      in the same cells TOOL is better than " + ", ".join(f"{R} in {sum(math.log(err(c, R) / err(c, 'TOOL')) > TIE for d, c in cs)}" for R in ("SMOOTH", "MEAN", "BESTC")) + f" of {len(cs)}")
            whole = {}
            for d, c in cs:
                whole.setdefault(d["dataset"], []).append(lr(c, "ALONE", "TOOL"))
            print("      datasets where it adopted in all three cells and is worse than ALONE in all three: " + (", ".join(k for k, x in whole.items() if len(x) == 3 and all(y < -TIE for y in x)) or "none"))

    print("\n8. Shared cells: the additions and the family shape (the registered table for shared cells has both rows)")
    print(f"   TOOL against OLD   {ival([adv(sh(d), 'OLD') for r, d in data], rng)}")
    print(f"   TOOL against TOOLC {ival([adv(sh(d), 'TOOLC') for r, d in data], rng)}")
    fs = [lr(c, "TOOLC", "TOOL") for d, c in allsh if any("curves" in t["name"] for t in c["forms"]["TOOL"]["terms"])]
    print(f"   shared cells where TOOL adopted a family: {len(fs)}; log(TOOLC's error / TOOL's) mean {mean(fs):+.3f}; TOOL worse in {sum(x < -TIE for x in fs)}")

    print("\n9. The cells in which the shuffled control adopted a term: window length, and what the tool itself did there")
    for r, d in data:
        for c in d["cells"]:
            if c["forms"]["NULLT"]["terms"]:
                F = c["forms"]
                print(f"   {d['dataset']} {c['mode']} {c['seed']}: N = {c['N']}, {c['subjects']} subjects; errors: control {F['NULLT']['rmse']:.3f}, ALONE {F['ALONE']['rmse']:.3f}, TOOL {F['TOOL']['rmse']:.3f}; "
                      f"TOOL's own terms: " + (" ; ".join(f"{t['name']} (evidence {t['evidence']})" for t in F["TOOL"]["terms"]) or "none"))
    print(f"   a uniform shuffle of N points is in the right or the reversed order with chance 2/N!: N = 4, 1 in {math.factorial(4) // 2}; N = 5, 1 in {math.factorial(5) // 2}. N = 4 in {sum(d['N'] == 4 for r, d in data)} datasets, N = 5 in {sum(d['N'] == 5 for r, d in data)}")

    print("\n10. The tool's three configurations against each other, and beside the classical forms (spread cells; no registered statement compares the three)")
    three = ("OLD", "TOOLC", "TOOL"); ten = CLASSIC + list(three)
    best3 = [mean([math.log(c["forms"]["TOOL"]["rmse"] / min(c["forms"][f]["rmse"] for f in three)) for c in sp(d)]) for r, d in data]
    print(f"   the best of the three in hindsight against TOOL alone: {ival(best3, rng)}")
    pick = lambda c: min(three, key=lambda f: c["forms"]["CVALL"]["ends"][f])
    ch3 = [mean([math.log(c["forms"]["TOOL"]["rmse"] / c["forms"][pick(c)]["rmse"]) for c in sp(d)]) for r, d in data]
    print(f"   a chooser among the three by the registered held-back ends (lowest end error; ties to the first of OLD, TOOLC, TOOL) against TOOL alone: {ival(ch3, rng)}")
    b10 = [mean([math.log(min(c["forms"][f]["rmse"] for f in CLASSIC) / min(c["forms"][f]["rmse"] for f in ten)) for c in sp(d)]) for r, d in data]
    cells_tool = [(d, c) for d, c in allsp if min(c["forms"][f]["rmse"] for f in three) < min(c["forms"][f]["rmse"] for f in CLASSIC) - 1e-12]
    print(f"   the best of the ten forms in hindsight against the best of the seven classical: mean {mean(b10):+.3f}; one of the tool's forms is the best of the ten in {len(cells_tool)} of {len(allsp)} cells, in {len(set(d['dataset'] for d, c in cells_tool))} datasets")

    print("\n11. Datasets whose subject column is a country, a state or a firm and whose input column is a year (read from the column names in pool.json; no dataset was opened)")
    kind = [i for i, (r, d) in enumerate(data) if r["id"].lower() in ("country", "state", "firm") and r["x"].lower() == "year"]; other = [i for i in range(D) if i not in kind]
    print(f"   {len(kind)} of {D}: " + ", ".join(names[i] for i in kind))
    for R in ("SMOOTH", "CV", "BESTC", "ALONE"):
        a = A(R); print(f"   against {R:<6} on those {len(kind)}: {mean([a[i] for i in kind]):+.3f}; on the other {len(other)}: {mean([a[i] for i in other]):+.3f}")

    print("\n12. Datasets on which the tool is ahead of SMOOTH, with the spread cells in which it adopted a term")
    a = A("SMOOTH"); print("   " + ", ".join(f"{names[i]} {a[i]:+.3f} ({nad[i]} of 3)" for i in range(D) if a[i] > TIE))
    lp = [c["forms"]["LINE"]["rmse"] / c["forms"]["TOOL"]["rmse"] for c in sp(data[pop][1])]
    print("   tidyr/population, LINE's error over TOOL's in the three spread cells: " + ", ".join(f"{x:.3f}" for x in lp) + f"; geometric mean {math.exp(mean([math.log(x) for x in lp])):.3f}")

    print("\n13. Subject by subject (the result files store each subject's own error for every form): in spread cells, the share of subjects for whom TOOL's error is lower than the rival's (this one was my choice, not the auditor's)")
    for R in ("SMOOTH", "MEAN", "CV", "ALONE"):
        fr = []; tot = [0, 0]
        for r, d in data:
            w = [(t < v) for c in sp(d) for t, v in zip(c["forms"]["TOOL"]["per_subject"], c["forms"][R]["per_subject"]) if t is not None and v is not None and abs(t - v) > 1e-9]
            if w:
                fr.append(sum(w) / len(w)); tot[0] += sum(w); tot[1] += len(w)
        print(f"   against {R:<6} mean over {len(fr)} datasets of the share of subject-cells with TOOL lower (ties left out): {mean(fr):.3f}; TOOL lower for more than half in {sum(x > 0.5 for x in fr)} datasets; over all subject-cells {tot[0]} of {tot[1]}")


if __name__ == "__main__":
    main(sys.argv[1])
