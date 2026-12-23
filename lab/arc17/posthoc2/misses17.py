"""ARC-17 post-hoc 2: where the tool's large misses are, from the per-subject errors the registered run stored.

    python3 -s -B misses17.py ../results > report.txt

Reads only the committed outputs of the registered run (pool.json, real/*.json). Fits nothing. Every result file holds,
for every form in every cell, each subject's own root mean square error on its held-out observations outside its window
(per_subject, four decimals). A subject-cell is one subject in one spread cell with a stored error for TOOL, SMOOTH, MEAN
and ALONE. The number of held-out observations per subject is not stored, so sums here weigh subjects equally, which the
registered error does not; section 1 prints both so the difference can be seen.

A large miss of form A against form B in a subject-cell: A's error is more than twice B's and more than 0.25 above it
(0.25 is the frozen tolerance, in units of the fleet's spread of window values)."""
import json
import math
import os
import sys

import numpy as np

FORMS = ("TOOL", "SMOOTH", "MEAN", "ALONE")


def big(a, b):
    return (a > 2 * b) & (a - b > 0.25)


def rms(v):
    return float(np.sqrt(np.mean(np.square(v))))


def main(res):
    pool = json.load(open(os.path.join(res, "pool.json")))
    data = [(r, json.load(open(os.path.join(res, "real", r["result"])))) for r in pool["candidates"] if r["status"] == "in"]
    cells = []  # (dataset, adopted, {form: array over subjects})
    for r, d in data:
        for c in d["cells"]:
            if c["mode"] != "spread":
                continue
            ps = [c["forms"][f]["per_subject"] for f in FORMS]; keep = [i for i in range(len(ps[0])) if all(p[i] is not None for p in ps)]
            cells.append((d["dataset"], bool(c["forms"]["TOOL"]["terms"]), {f: np.array([p[i] for i in keep], float) for f, p in zip(FORMS, ps)}, c))
    names = [d["dataset"] for r, d in data]; D = len(names); n_sc = sum(len(e["TOOL"]) for _, _, e, _ in cells)
    print(f"{len(cells)} spread cells in {D} datasets; {n_sc} subject-cells")

    print("\n1. The advantage of the tool, registered and rebuilt from per-subject errors (mean over datasets of the mean over spread cells)")
    for R in ("SMOOTH", "MEAN", "ALONE"):
        reg = np.mean([np.mean([math.log(c["forms"][R]["rmse"] / c["forms"]["TOOL"]["rmse"]) for n, a, e, c in cells if n == nm]) for nm in names])
        sub = np.mean([np.mean([math.log(rms(e[R]) / rms(e["TOOL"])) for n, a, e, c in cells if n == nm]) for nm in names])
        med = np.mean([np.mean([float(np.median(np.log(np.maximum(e[R], 1e-6) / np.maximum(e["TOOL"], 1e-6)))) for n, a, e, c in cells if n == nm]) for nm in names])
        print(f"   against {R:<6} registered (every held-out point) {reg:+.3f}; from per-subject errors, subjects weighed equally {sub:+.3f}; median over subjects of the log ratio {med:+.3f}")

    print("\n2. Large misses (M1)")
    for A, B in (("TOOL", "SMOOTH"), ("SMOOTH", "TOOL"), ("TOOL", "MEAN"), ("MEAN", "TOOL"), ("ALONE", "SMOOTH")):
        k = sum(int(big(e[A], e[B]).sum()) for _, _, e, _ in cells)
        per = [np.mean(np.concatenate([big(e[A], e[B]) for n, a, e, c in cells if n == nm])) for nm in names]
        print(f"   {A:<6} against {B:<6}: {k} of {n_sc} subject-cells ({100 * k / n_sc:.1f}%); mean over datasets of the dataset's share {100 * float(np.mean(per)):.1f}%; datasets with a share above 20%: {sum(p > 0.2 for p in per)}")

    print("\n3. Trimming the largest errors of either form (M2): in each cell the subjects whose larger error of the two is in the top tenth are left out")
    for R in ("SMOOTH", "MEAN"):
        full, trim, trim25 = [], [], []
        for nm in names:
            f1, t1, t2 = [], [], []
            for n, a, e, c in cells:
                if n != nm:
                    continue
                m = np.maximum(e["TOOL"], e[R]); f1.append(math.log(rms(e[R]) / rms(e["TOOL"])))
                for q, out in ((0.9, t1), (0.75, t2)):
                    k = m <= np.quantile(m, q); out.append(math.log(rms(e[R][k]) / rms(e["TOOL"][k])))
            full.append(np.mean(f1)); trim.append(np.mean(t1)); trim25.append(np.mean(t2))
        print(f"   against {R:<6} all subjects {np.mean(full):+.3f}; top tenth left out {np.mean(trim):+.3f} (tool ahead on {sum(x > 0 for x in trim)} of {D} datasets); top quarter left out {np.mean(trim25):+.3f} (ahead on {sum(x > 0 for x in trim25)})")

    print("\n4. Are the tool's large misses the per-system model's? (M3) Cells where the tool adopted a term")
    for B in ("SMOOTH", "MEAN"):
        tb, both, ratio = 0, 0, []
        for n, a, e, c in cells:
            if not a:
                continue
            t = big(e["TOOL"], e[B]); al = big(e["ALONE"], e[B]); tb += int(t.sum()); both += int((t & al).sum()); ratio += (e["TOOL"][t] / np.maximum(e["ALONE"][t], 1e-6)).tolist()
        ratio = np.array(ratio)
        print(f"   against {B:<6}: {tb} large misses of the tool; in {both} of them ({100 * both / max(tb, 1):.0f}%) ALONE has a large miss too. TOOL's error over ALONE's in those {tb}: median {float(np.median(ratio)):.2f}; "
              f"below 0.8 in {int((ratio < 0.8).sum())}, from 0.8 to 1.25 in {int(((ratio >= 0.8) & (ratio <= 1.25)).sum())}, above 1.25 in {int((ratio > 1.25).sum())}")
    na = sum(len(e["TOOL"]) for n, a, e, c in cells if a); nn = n_sc - na
    for lab, sel in (("cells with a term", True), ("cells with no term", False)):
        k = sum(int(big(e["TOOL"], e["SMOOTH"]).sum()) for n, a, e, c in cells if a == sel); tot = na if sel else nn
        print(f"   large misses of the tool against SMOOTH in {lab}: {k} of {tot} subject-cells ({100 * k / tot:.1f}%)")

    print("\n5. Where the squared error sits: share of each form's summed squared per-subject error carried by its own worst tenth of subject-cells, mean over datasets")
    for f in FORMS:
        sh = []
        for nm in names:
            v = np.concatenate([e[f] for n, a, e, c in cells if n == nm]) ** 2; sh.append(float(v[v >= np.quantile(v, 0.9)].sum() / v.sum()))
        print(f"   {f:<6} {np.mean(sh):.3f}")

    print("\n6. Per dataset: large misses of the tool against SMOOTH, and of SMOOTH against the tool (share of subject-cells), with the registered advantage")
    for nm in names:
        cs = [(a, e, c) for n, a, e, c in cells if n == nm]; t = np.concatenate([big(e["TOOL"], e["SMOOTH"]) for a, e, c in cs]); s = np.concatenate([big(e["SMOOTH"], e["TOOL"]) for a, e, c in cs])
        adv = np.mean([math.log(c["forms"]["SMOOTH"]["rmse"] / c["forms"]["TOOL"]["rmse"]) for a, e, c in cs])
        print(f"   {nm:<34} {adv:+.2f}   tool's {100 * t.mean():5.1f}%   SMOOTH's {100 * s.mean():5.1f}%   adopted in {sum(a for a, e, c in cs)} of {len(cs)}")


if __name__ == "__main__":
    main(sys.argv[1])
