#!/usr/bin/env python3
"""ASM-01, POST HOC: one check assembled from three tests of drift, each blind to something.

SYNTHETIC and POST HOC. Designed after drift_power.json was read. No model is called. Nothing is adopted.

    drift_power_more.py [reps=400] [R=799] [seed=20270107] [jobs=4]        Output: drift_power_more.json

drift_power.py showed that no single test sees every kind of drift: the scan sees a window lost, and sees
it better on verdicts than on convictions; the cumulative sum on convictions is the only test that sees a
step to a weaker reader; the sentinel count is the only one that sees fatigue. This file joins three parts
into one check, each at a third of the level 0.05 / 4, in the worlds of drift_power.py with sentinels at
1 in 8:
  scan on verdicts with sentinels   the scan on accusations, with the sentinels as a second stratum
                                    (new here; it needs the sentinels' answers and no key)
  cusum                             on convictions, as before (needs the key)
  sentinel count                    as before
A participant is flagged if any part is at or under its third.

Written before any run of this file (2026-12-14), after drift_power.json was read:
  M1 S  With no drift the assembled check flags at no more than its level allows (0.0125 plus three
        standard errors, pooled over the cells with no drift).
  M2 P  At 168 reads and recall 0.6 it reaches 0.5 on five of the six kinds of drift, and not on the step
        to a weaker reader.
  M3 P  At 84 reads and recall 0.6 it reaches 0.5 on exactly three: an eighth lost, a quarter lost, fatigue.
  M4 P  At 48 reads it reaches 0.5 on a lost quarter only, at recall 0.6.
  M5 P  At 168 reads and recall 0.6, on every kind of drift, it is within 0.20 of the best single part
        used alone at the full level.
  M6 P  Used alone at the full level, the scan on verdicts with sentinels beats the scan on convictions
        with sentinels on a lost eighth in every cell where the latter is under 0.95.
"""
import json
import math
import multiprocessing
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drift_power as dp  # noqa: E402

PARTS = ("scan on verdicts with sentinels", "cusum", "sentinel count")
KINDS = dp.DRIFTS[1:]


def cell(job):
    i, n, r, drift, reps, R, seed = job
    m = n // 8
    rng = np.random.default_rng([seed, i])
    flagged = dict.fromkeys(PARTS + ("scan with sentinels", "assembled"), 0)
    for _ in range(reps):
        tot, missed, M = {}, 0, 0
        for kind, y, a in dp.sample(rng, n, m, r, drift):
            N = len(kind)
            perm = np.vstack([np.arange(N)[None, :], rng.random((R, N)).argsort(axis=1)])
            K, Y, A_ = kind[perm], y[perm], a[perm]
            real = (K == 0).astype(float)
            sent = 1.0 - real
            Ls = dp.lengths(N)
            st = {"scan on verdicts with sentinels": dp.scan([(real, A_ * real), (sent, Y * sent)], Ls), "cusum": dp.cusum(real, Y * real),
                  "scan with sentinels": dp.scan([(real, Y * real), (sent, Y * sent)], Ls)}
            for k, v in st.items():
                tot[k] = tot.get(k, 0.0) + v
            s = kind == 1
            M += int(s.sum())
            missed += int((s & (y == 0)).sum())
        p = {k: float((1 + np.sum(v[1:] >= v[0] - 1e-9)) / (R + 1)) for k, v in tot.items()}
        p["sentinel count"] = dp.binom_tail(M, missed, dp.P0)
        for k in p:
            flagged[k] += int(p[k] <= dp.ALPHA + 1e-12)
        flagged["assembled"] += int(any(p[k] <= dp.ALPHA / 3 + 1e-12 for k in PARTS))
    return i, dict(reads=n, sentinels=m, recall=r, drift=drift, samples=reps, flagged=flagged)


def run(a):
    reps = int(a[0]) if a else 400
    R = int(a[1]) if len(a) > 1 else 799
    seed = int(a[2]) if len(a) > 2 else 20270107
    jobs = int(a[3]) if len(a) > 3 else 4
    todo = [(i, n, r, d, reps, R, seed) for i, (n, r, d) in enumerate((n, r, d) for n in dp.SIZES for r in dp.RECALLS for d in dp.DRIFTS)]
    t0 = time.time()
    rows = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for i, row in pool.imap_unordered(cell, todo):
            rows[i] = row
    rows = [rows[i] for i in sorted(rows)]
    by = {(x["reads"], x["recall"], x["drift"]): x for x in rows}
    pw = lambda n, r, d, t: by[(n, r, d)]["flagged"][t] / by[(n, r, d)]["samples"]
    null = [x for x in rows if x["drift"] == "none"]
    tot = sum(x["samples"] for x in null)
    level = {k: dict(samples=tot, flagged=sum(x["flagged"][k] for x in null), rate=round(sum(x["flagged"][k] for x in null) / tot, 5)) for k in ("assembled",) + PARTS + ("scan with sentinels",)}
    allowed = dp.ALPHA + 3 * math.sqrt(dp.ALPHA * (1 - dp.ALPHA) / tot)
    seen = lambda n, r: [d for d in KINDS if pw(n, r, d, "assembled") >= 0.5]
    grid = [(n, r) for n in dp.SIZES for r in dp.RECALLS]
    expected = {
        "M1 S no drift: the assembled check within its level": bool(level["assembled"]["rate"] <= allowed),
        "M2 P 168 reads, recall 0.6: reaches 0.5 on five kinds, not on the step to a weaker reader":
            bool(sorted(seen(168, 0.6)) == sorted(d for d in KINDS if d != "step to a weaker reader")),
        "M3 P 84 reads, recall 0.6: reaches 0.5 on exactly an eighth lost, a quarter lost and fatigue": bool(sorted(seen(84, 0.6)) == sorted(["window 1/8", "window 1/4", "fatigue"])),
        "M4 P 48 reads: reaches 0.5 on a lost quarter only, at recall 0.6": bool(seen(48, 0.6) == ["window 1/4"] and seen(48, 0.3) == []),
        "M5 P 168 reads, recall 0.6: within 0.20 of the best single part at the full level, on every kind":
            bool(all(pw(168, 0.6, d, "assembled") >= max(pw(168, 0.6, d, k) for k in PARTS) - 0.20 for d in KINDS)),
        "M6 P alone at the full level, the scan on verdicts with sentinels beats the scan on convictions with sentinels on a lost eighth where the latter is under 0.95":
            bool(all(pw(n, r, "window 1/8", PARTS[0]) > pw(n, r, "window 1/8", "scan with sentinels") for n, r in grid if pw(n, r, "window 1/8", "scan with sentinels") < 0.95)),
    }
    out = dict(post_hoc=True, reps=reps, R=R, seed=seed, level=dp.ALPHA, level_of_each_part=dp.ALPHA / 3, expectations_written_before_this_run=expected,
               no_drift=level, no_drift_allowed=round(allowed, 5), seen_at_half={"%d, %.1f" % (n, r): seen(n, r) for n, r in grid}, cells=rows, seconds=round(time.time() - t0, 1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "drift_power_more.json"), "w"), indent=1)
    print(json.dumps(expected, indent=1))
    print("no drift:", json.dumps(level), "allowed", round(allowed, 5))
    print("seen at 0.5:", json.dumps(out["seen_at_half"]))
    print("seconds:", out["seconds"])


if __name__ == "__main__":
    run(sys.argv[1:])
