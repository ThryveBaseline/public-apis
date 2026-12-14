#!/usr/bin/env python3
"""ASM-01: how many reads must be read again before the side of the margin is settled, and does choosing them help?

SYNTHETIC. No benchmark, no reader, no result of any study. analysis.py is a draft. Nothing here is adopted.

    reread.py [reps=300] [seed=20270105] [jobs=2]        Output: reread_F4.json

envelope.py gives, for a table with reads missing, the range of H1 over every filling. Where that range
straddles the margin the side is not settled, and the only cure is to read some of the missing reads again.
Which ones? Two orders are compared on the same tables:
  random   the missing reads of a (participant, unit) are read again in an order drawn by seed;
  swing    the next to be read again is a missing read of the unit whose score differs most between the
           fillings at the two ends of the current range. One range computation a step.
After each re-read the exact range is recomputed, and the count stops when the whole range lies on one side
of the margin. A re-read here returns what the simulation knows the read to be; in an experiment it would be
a new call, and could be void again.

Worlds: four participants, 84 units, one unit to a call; each participant loses both reads of a unit with
probability 0.05 or 0.10; the base with no complementarity and the base a quarter family-specific.

Written before any run of this file (2026-12-14), after envelope.py's results were read:
  R1 S  with every missing read re-read the range is a point, so the count never exceeds the number missing.
  R2 P  in every world the swing order needs fewer re-reads on average than the random order, by at least a
        quarter, over the samples whose side is not settled at the start.
  R3 P  with no complementarity the swing order settles the side with at most a third of the missing
        (participant, unit) reads re-read, on average.
  R4 P  on the base a quarter family-specific, whose value lies just under the margin, it needs more than
        half of them.
"""
import json
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import envelope as en  # noqa: E402
import rule_sim2 as old  # noqa: E402

DELTA = en.DELTA


def state(X, vendor, prog):
    r = en.exact2(X, vendor, prog)
    if r is None:
        r = en.bound(X, vendor, prog)
    lo, hi, Xlo, Xhi = r
    return lo, hi, Xlo, Xhi, (lo > DELTA or hi < DELTA)


def count(Xfull, gone, vendor, prog, order, rng):
    """Re-reads until the side is settled. gone[f, u]: both reads of unit u missing for participant f."""
    X = np.where(gone[:, None, :], np.nan, Xfull)
    left = [tuple(x) for x in np.argwhere(gone)]
    if order == "random":
        rng.shuffle(left)
    k = 0
    lo, hi, Xlo, Xhi, done = state(X, vendor, prog)
    while not done and left:
        if order == "random":
            f, u = left.pop()
        else:
            d = np.abs(analysis.H1(Xhi, vendor, prog, "mean").scores() - analysis.H1(Xlo, vendor, prog, "mean").scores())
            i = max(range(len(left)), key=lambda j: (d[left[j][1]], -j))
            f, u = left.pop(i)
        X[f, :, u] = Xfull[f, :, u]
        k += 1
        lo, hi, Xlo, Xhi, done = state(X, vendor, prog)
    return k, done


def world(job):
    w, key, base, rate, reps, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(en.F))
    rows = []
    for _ in range(reps):
        X, prog, _ = old.gen(rng, en.N, en.F, en.ou.P, en.ou.K, dict(old.BASE[base]))
        gone = rng.random((en.F, en.N)) < rate
        m = int(gone.sum())
        X0 = np.where(gone[:, None, :], np.nan, X)
        if state(X0, vendor, prog)[4]:
            rows.append((m, 0, 0, True, True))
            continue
        kr, dr = count(X, gone, vendor, prog, "random", rng)
        ks, ds = count(X, gone, vendor, prog, "swing", rng)
        rows.append((m, kr, ks, dr, ds))
    R = np.array([(m, kr, ks) for m, kr, ks, _, _ in rows], float)
    open_ = R[:, 1] + R[:, 2] > 0
    o = R[open_]
    return w, key, dict(base=base, rate=rate, samples=reps, settled_at_the_start=int((~open_).sum()), not_settled_at_the_start=int(open_.sum()),
                        mean_missing=round(float(o[:, 0].mean()), 2), mean_rereads_random=round(float(o[:, 1].mean()), 2), mean_rereads_swing=round(float(o[:, 2].mean()), 2),
                        median_rereads_random=float(np.median(o[:, 1])), median_rereads_swing=float(np.median(o[:, 2])),
                        swing_fewer=int((o[:, 2] < o[:, 1]).sum()), swing_more=int((o[:, 2] > o[:, 1]).sum()),
                        share_reread_random=round(float((o[:, 1] / o[:, 0]).mean()), 4), share_reread_swing=round(float((o[:, 2] / o[:, 0]).mean()), 4),
                        never_more_than_missing=bool((R[:, 1] <= R[:, 0]).all() and (R[:, 2] <= R[:, 0]).all()),
                        settled_in_the_end=int(sum(1 for r in rows if r[3] and r[4])))


def run(a):
    reps = int(a[0]) if a else 300
    seed = int(a[1]) if len(a) > 1 else 20270105
    jobs = int(a[2]) if len(a) > 2 else 2
    bases = ("null, re-run noise only", "25% family-specific")
    todo = [(w, f"{b} | {r}", b, r, reps, seed) for w, (b, r) in enumerate((b, r) for b in bases for r in (0.05, 0.10))]
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(world, todo)):
            out[key] = row
            print(key, json.dumps(row), flush=True)
    expected = {
        "R1 S the count never exceeds the number missing": bool(all(r["never_more_than_missing"] for r in out.values())),
        "R2 P swing needs fewer re-reads than random on average, by at least a quarter, in every world":
            bool(all(r["mean_rereads_swing"] <= 0.75 * r["mean_rereads_random"] for r in out.values())),
        "R3 P no complementarity: swing settles the side with at most a third of the missing reads re-read, on average":
            bool(all(out[f"{bases[0]} | {r}"]["share_reread_swing"] <= 1 / 3 for r in (0.05, 0.1))),
        "R4 P a quarter family-specific: swing needs more than half of them":
            bool(all(out[f"{bases[1]} | {r}"]["share_reread_swing"] > 0.5 for r in (0.05, 0.1))),
    }
    print("expectations:", json.dumps(expected, indent=1))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(reps=reps, seed=seed, delta=DELTA, expectations_written_before_the_run=expected, results=out), open(os.path.join(here, "reread_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    run(sys.argv[1:])
