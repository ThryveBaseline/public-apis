"""ARC-18, part A: one-input datasets through the frozen ARC-17 harness, with the rebuilt learner added to every cell.

  python3 -s -B one18.py <csv> <subject column(s)> <input column> <outcome column> <out.json> [name]

Everything about the data is the frozen harness's (../arc17/real17.py, unchanged): which rows are read, the window
length, the subjects kept, the cells (the first N observations shared, and three spread draws), the scaling, the held-out
observations (those outside the window's range of the input), every ARC-17 form with its chooser, and the rule that
drops a cell with too few held-out observations. To each cell this adds, on the same arrays:

  T18       the rebuilt learner (fleet18.py); with one input its choice is between the straight line and a curve
  T18line   the straight line only, no choice
  T18curve  the curve only, no choice
  T18d0     T18 without the systems' own drift

The order value of the rebuilt learner's drift is the input itself."""
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "arc17"))
import fleet18 as F  # noqa: E402
import real17 as R  # noqa: E402

VARIANTS = (("T18", {}), ("T18line", {"only": "line"}), ("T18curve", {"only": "f(x1)"}), ("T18d0", {"parts": ()}))


def add(c, subj, keep, N, mode, seed):
    """the rebuilt learner's forms on the arrays the frozen cell was built from (the same generator, so the same windows)"""
    Xtr, ytr, Xte, yte, ok, _ = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    for name, kw in VARIANTS:
        t1 = time.time()
        try:
            p, info = F.tool(Xtr, ytr, Xte, Xtr[..., 0], Xte[..., 0], seed, **kw)
            if not np.isfinite(p[ok]).all():
                raise FloatingPointError("a prediction is not a number")
        except Exception as ex:  # a form that fails is recorded, not repaired
            c["forms"][name] = {"error": repr(ex)[:200], "rmse": None, "info": {}}
            continue
        e = np.where(ok, p - yte, np.nan)
        with np.errstate(invalid="ignore"):
            per = np.sqrt(np.nanmean(e ** 2, 1)) if ok.any() else np.full(len(e), np.nan)
        c["forms"][name] = {"rmse": float(np.sqrt(np.nanmean(e ** 2))), "median": float(np.nanmedian(np.abs(e))), "hit": float(np.nanmean(np.where(ok, np.abs(e) <= R.TOL, np.nan))),
                            "per_subject": [None if not math.isfinite(v) else round(float(v), 4) for v in per], "info": info, "sec": round(time.time() - t1, 1)}
    return c


def main(path, idc, xc, yc, out, name=None):
    subj = R.load(path, idc, xc, yc); N, keep = R.plan(subj); name = name or os.path.basename(path)[:-4]
    rec = {"dataset": name, "columns": [idc, xc, yc], "subjects_read": len(subj), "observations_read": int(sum(len(v) for v in subj.values())), "N": N, "subjects_kept": len(keep),
           "obs_median": float(np.median([len(subj[k]) for k in keep])) if keep else None, "cells": []}
    if len(keep) < R.MINSUBJ:
        rec["not_eligible"] = f"{len(keep)} subjects with at least {N + 2} observations at {N + 2} distinct x; {R.MINSUBJ} are needed"
    else:
        for mode, seed in [("shared", 1)] + [("spread", s) for s in R.SEEDS]:
            try:
                c = add(R.cell(subj, keep, N, mode, seed), subj, keep, N, mode, seed)
            except Exception as ex:  # outside the per-form guards: this cell is lost and recorded, the others are still run
                rec.setdefault("cells_failed", []).append([mode, seed, repr(ex)[:200]]); print(f"{name} {mode} {seed}: the cell failed, {ex!r}", flush=True)
                continue
            if c["held_out_outside"] >= 2 * len(keep):
                rec["cells"].append(c)
            else:
                rec.setdefault("cells_dropped", []).append([mode, seed, c["held_out_outside"]])
            print(f"{name} {mode} {seed}: N {N}, {len(keep)} subjects, {c['held_out_outside']} held out | " + "  ".join(f"{f} " + ("failed" if c["forms"][f]["rmse"] is None else f"{c['forms'][f]['rmse']:.3f}") for f in ("SMOOTH", "MEAN", "LINE", "CV", "TOOL", "T18", "T18line", "T18curve", "T18d0"))
                  + f" | T18 took {c['forms']['T18']['info'].get('kind')}, CV took {c['forms']['CV'].get('picked')}", flush=True)
    json.dump(rec, open(out, "w"), indent=1)
    return rec


if __name__ == "__main__":
    if not 6 <= len(sys.argv) <= 7:
        sys.exit(__doc__)
    main(*sys.argv[1:7])
