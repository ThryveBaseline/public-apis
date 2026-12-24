"""ARC-18 post-hoc 1: the two cubic variants of the rival on the cells of the registered run, several inputs.

  python3 -s -B ph1.py fit    <results/multi of the registered run> <folder with the fetched files> <out folder> [workers]
  python3 -s -B ph1.py report <results/multi of the registered run> <out folder>

fit: for every dataset the registered run took in (status "in" in its pool.json) the fetched file is checked against
the SHA-256 the registered run recorded (a file that is not there is fetched from the same index at the same commit
and then checked), the cells are built again by the frozen harness (its reader, its plan, its modes and seeds) and three
forms are fitted in each: GAMM0, the frozen rival again under another name (so that the harness does not also refit it
for the classical chooser), and GAMMC and GAMMQ of gammc18.py. Nothing else is fitted: the learner's figures and the
frozen rival's are read from the registered run's result files.

report: the registered run's cells with the two variants added, summarised with the registered analysis's own
functions (the mean over the cells of a dataset of log(error of the rival / error of the form), then the mean over
datasets with a resampling interval; a dataset where the form itself failed in a cell has no value and is counted
behind). It also says whether GAMM0 gave the registered run's figure for GAMM in every cell, and scores the
expectations of EXPECT.md. The classical chooser is not run again with the variants.

This decides nothing: the verdicts of ARC-18 stay with the registered run and its rival as frozen."""
import hashlib
import json
import math
import multiprocessing as mp
import os
import subprocess
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gammc18 as G  # noqa: E402  (puts the folder of the frozen files on the path)
import analyse18 as A  # noqa: E402
import fleet18 as F  # noqa: E402
import pool18  # noqa: E402
import real18 as R  # noqa: E402

NEW = {"GAMM0": R.gamm, **G.FORMS}; FROZEN_RUN = R.run
PROB = {"Q1": 0.35, "Q2": 0.55, "Q3": 0.75, "Q4": 0.60, "Q5": 0.15, "Q6": 0.95, "Q7": 0.80, "Q8": 0.40}; OUTSIDE = {"Q1": 0.40}


def run(form, Xtr, otr, ytr, Xte, ote, seed, memo=None):
    """the frozen dispatch, with the three forms of this file given the frozen rival's own call"""
    if form in NEW:
        Z, Ze, _, _ = F.coords(Xtr, Xte); info = {}
        return NEW[form](Z, otr, ytr, Ze, ote, info=info), info
    return FROZEN_RUN(form, Xtr, otr, ytr, Xte, ote, seed, memo)


def fit_one(job):
    path, c, out = job; R.run = run
    try:
        R.main(path, c["id"], c["t"], c["inputs"], c["y"], out, name=f"{c['package']}/{c['item']}", forms=list(NEW))
    except Exception as ex:
        return c["order"], repr(ex)[:300]
    return c["order"], None


def fit(reg, data, out, workers=4):
    rows = [r for r in json.load(open(os.path.join(reg, "pool.json")))["candidates"] if r["status"] == "in"]; os.makedirs(os.path.join(out, "real"), exist_ok=True); os.makedirs(data, exist_ok=True); jobs = []
    for c in rows:
        path = os.path.join(data, f"{c['package']}__{c['item']}.csv")
        if not os.path.exists(path):
            r = subprocess.run(["curl", "-sS", "-f", "-L", "--max-time", "120", "-o", path, pool18.URL.format(package=c["package"], item=c["item"])], capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(f"{c['package']}/{c['item']}: could not be fetched: {r.stderr.strip()[:120]}")
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != c["sha256"]:
            sys.exit(f"{c['package']}/{c['item']}: the file is not the one the registered run read")
        jobs.append((path, c, os.path.join(out, "real", c["result"])))
    bad = {}
    with mp.Pool(int(workers)) as pool:
        for order, err in pool.imap_unordered(fit_one, jobs):
            if err:
                bad[order] = err; print(f"candidate {order}: the harness failed, {err}", flush=True)
    json.dump({"datasets": len(jobs), "harness_failed": bad}, open(os.path.join(out, "fit.json"), "w"), indent=1)
    return 1 if bad else 0


def report(reg, out):
    rows = [r for r in json.load(open(os.path.join(reg, "pool.json")))["candidates"] if r["status"] == "in"]; data = []; worst = 0.0; differ = 0; cells_n = 0; mism = []
    for r in rows:
        d = json.load(open(os.path.join(reg, "real", r["result"]))); p = json.load(open(os.path.join(out, "real", r["result"]))); new = {(c["mode"], c["seed"]): c for c in p["cells"]}
        for c in d["cells"]:
            n = new.get((c["mode"], c["seed"]))
            if n is None or (n["held_out"], n["subjects"], n["N"]) != (c["held_out"], c["subjects"], c["N"]):
                mism.append(f"{d['dataset']} {c['mode']} {c['seed']}"); continue
            for f in NEW:
                c["forms"][f] = n["forms"][f]
            a, b = c["forms"]["GAMM"].get("rmse"), n["forms"]["GAMM0"].get("rmse"); cells_n += 1
            if a is None or b is None:
                differ += a is not b
            else:
                rel = abs(a - b) / max(abs(a), 1e-300); worst = max(worst, rel); differ += rel > 1e-6
        data.append((r, d))
    print(f"POST-HOC 1 of ARC-18 (decides nothing). {len(data)} datasets of the registered run, several inputs; {cells_n} cells built again"
          + (f"; cells that are not the registered run's cells: {mism}" if mism else "; every cell has the registered run's subjects, window and held-out count"))
    print(f"the frozen rival fitted again (GAMM0) against the registered run's GAMM: {differ} of {cells_n} cells differ by more than 1e-6 of the figure; largest relative difference {worst:.2e}")
    fits = {f: [c["forms"][f] for _, d in data for c in d["cells"] if f in c["forms"]] for f in list(NEW) + ["GAMM"]}
    print("the fits: " + "; ".join(f"{f} ran in {sum(x.get('rmse') is not None for x in v)} of {len(v)} cells, {sum(bool(x.get('info', {}).get('capped')) for x in v)} at the cap, {sum(x.get('sec', 0) for x in v):.0f} s" for f, v in fits.items()))
    for _, d in data:
        for c in d["cells"]:
            for f in NEW:
                if f in c["forms"] and c["forms"][f].get("rmse") is None:
                    print(f"   failed: {d['dataset']} {c['mode']} {c['seed']} {f}: {c['forms'][f].get('error')}")

    def comp(rival, of, mode="spread", what="rmse", sel=None):
        use = [(r, d) for r, d in data if sel is None or d["inputs"] == sel]
        vals = [A.adv([c for c in d["cells"] if c["mode"] == mode], rival, of, what, R.CLASSIC) for _, d in use]
        lost = sum(1 for (_, d), v in zip(use, vals) if v is None and any(A.val(c, of, what, R.CLASSIC) is None for c in d["cells"] if c["mode"] == mode))
        return A.summary(vals, lost), vals
    cols = [("GAMM", "GAMMC"), ("GAMM", "GAMMQ"), ("GAMMC", "GAMMQ"), ("GAMM", "T18"), ("GAMMC", "T18"), ("GAMMQ", "T18")]
    head = ["GAMMC over GAMM", "GAMMQ over GAMM", "GAMMQ over GAMMC", "T18 over GAMM", "T18 over GAMMC", "T18 over GAMMQ"]
    print("\nadvantage on RMSE, spread cells: mean over the cells of log(error of the second named / error of the first named)")
    print(f"{'':<40}{'subj':>5}{'N':>3}{'in':>3}" + "".join(f"{h:>18}" for h in head) + "   smoothing found, first spread cell: GAMM | GAMMC")
    for r, d in data:
        sp = [c for c in d["cells"] if c["mode"] == "spread"]; line = ""
        for rv, of in cols:
            a = A.adv(sp, rv, of, "rmse", R.CLASSIC); line += f"{'none':>18}" if a is None else f"{a:>+18.3f}"
        sm = " | ".join(str(sp[0]["forms"][f].get("info", {}).get("smoothing")) for f in ("GAMM", "GAMMC")) if sp else ""
        print(f"{d['dataset'][:39]:<40}{d['subjects_kept']:>5}{d['N']:>3}{d['inputs']:>3}{line}   {sm}")
    res = {}
    for mode in ("spread", "shared"):
        print(f"\n{mode} cells (mean over datasets [interval] ahead:behind)")
        print(f"   {'':<18}{'RMSE':<38}{'median absolute error':<38}share within 0.25, difference")
        for (rv, of), h in zip(cols, head):
            s = {w: comp(rv, of, mode, w)[0] for w in ("rmse", "median", "hit")}; res[f"{mode}: {h}"] = s
            print(f"   {h:<18}" + "".join(f"{A.fmt(s[w]):<38}" for w in ("rmse", "median", "hit")))
    two, three = comp("GAMM", "GAMMC", sel=2)[0], comp("GAMM", "GAMMC", sel=3)[0]
    print(f"\nGAMMC over GAMM, spread cells, by the number of inputs: two inputs (7 knots a margin) {A.fmt(two)}; three inputs (6 knots a margin) {A.fmt(three)}")
    c1, c2, c3, q = res["spread: GAMMC over GAMM"]["rmse"], res["spread: T18 over GAMMC"]["rmse"], res["spread: GAMMQ over GAMMC"]["rmse"], res["spread: GAMMQ over GAMM"]["rmse"]
    ran = all(x.get("rmse") is not None for f in ("GAMMC", "GAMMQ") for x in fits[f]) and not mism
    ok = lambda s, test: None if s["mean"] is None else bool(test(s["mean"]))  # noqa: E731
    E = {"Q1": ("GAMMC lowers the rival's error by at least 0.03 (mean log, spread cells)", A.fmt(c1), ok(c1, lambda x: x >= 0.03)),
         "Q2": ("GAMMC over GAMM above 0", A.fmt(c1), ok(c1, lambda x: x > 0)),
         "Q3": ("T18 against GAMMC at most 0 (not ahead of the cubic rival either)", A.fmt(c2), ok(c2, lambda x: x <= 0)),
         "Q4": ("the gain of GAMMC over GAMM is larger with three inputs than with two", f"{'none' if three['mean'] is None else format(three['mean'], '+.3f')} against {'none' if two['mean'] is None else format(two['mean'], '+.3f')}", None if two["mean"] is None or three["mean"] is None else three["mean"] > two["mean"]),
         "Q5": ("GAMMQ over GAMMC above 0 (knots at ranks beat evenly spaced knots)", A.fmt(c3), ok(c3, lambda x: x > 0)),
         "Q6": ("the frozen rival fitted again gives the registered figure in every cell", f"{differ} of {cells_n} differ", differ == 0 and not mism),
         "Q7": ("GAMMC and GAMMQ both run in every cell", "yes" if ran else "no", ran),
         "Q8": ("GAMMC ahead of GAMM on more datasets than behind", f"{c1['ahead']}:{c1['behind']}", None if c1["mean"] is None else c1["ahead"] > c1["behind"])}
    print("\nEXPECTATIONS (EXPECT.md)")
    for k, (text, value, holds) in E.items():
        print(f"   {k}   p {PROB[k]:.2f}" + (f" (outside reviewer {OUTSIDE[k]:.2f})" if k in OUTSIDE else "") + f"  {'not scored' if holds is None else 'HOLDS' if holds else 'FAILS':<10} {text}: {value}")
    got = [k for k in E if E[k][2] is not None]
    if got:
        print(f"   held {sum(E[k][2] for k in got)} of {len(got)}; expected from the probabilities {sum(PROB[k] for k in got):.2f}; Brier score {float(np.mean([(PROB[k] - E[k][2]) ** 2 for k in got])):.3f}")
    print(f"   GAMMQ over GAMM, for the record: {A.fmt(q)}")
    json.dump({"comparisons": res, "by_inputs": {"two": two, "three": three}, "expectations": {k: {"p": PROB[k], "holds": E[k][2], "value": E[k][1]} for k in E}, "outside": OUTSIDE,
               "reproduction": {"cells": cells_n, "differ": differ, "largest_relative_difference": worst, "cells_not_the_same": mism}}, open(os.path.join(out, "report.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "fit":
        sys.exit(fit(*sys.argv[2:6]))
    if len(sys.argv) == 4 and sys.argv[1] == "report":
        sys.exit(report(sys.argv[2], sys.argv[3]))
    sys.exit(__doc__)
