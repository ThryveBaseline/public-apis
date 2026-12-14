"""ASM-01 section 43.2: the size limit of envelope.exact2, checked on the case of the other lab's review and on random tables.

Written after the repair of envelope.py (3c3ccc98) and committed before this file's first run. Synthetic. No reader, no benchmark.

  states     envelope._states against the size of the grids envelope._sides actually lays out, on random tables of the
             section 39.4 layout (four participants, 84 units, two programs) with about 3 reads in 100 missing.
  stress     the review's case: every read missing. The number of end states a program, whether exact2 refuses, how long it
             takes and the peak of memory traced while it runs; then the whole conclusion, which must fall back to the
             relaxation and say so.

Expectations, written before any run of this file (all follow from the definitions):
  T1 S  _states equals the grids laid out on every random table.
  T2 S  in the stress case, each program has 85^4 = 52,200,625 end states, and exact2 returns None.
  T3 S  in the stress case, exact2 refuses with less than 100 MB of memory traced at its peak.
  T4 S  in the stress case, the conclusion is labelled exact: False and gives a range inside [-1, 1].

usage: python3 envelope_stress.py [tables=60] [seed=20270110]
"""
import json
import os
import sys
import time
import tracemalloc

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envelope as env  # noqa: E402
import rule_sim2 as old  # noqa: E402
import one_unit_sim as ou  # noqa: E402


def grid_sizes(X, vendor, prog):
    sides, _ = env._sides(X, vendor, prog)
    return [int(np.prod([int(k) + 1 for k in s["m"]])) for s in sides]


def main(a):
    tables = int(a[0]) if a else 60
    seed = int(a[1]) if len(a) > 1 else 20270110
    rng = np.random.default_rng(seed)
    vendor = list(range(env.F))
    equal, tried = 0, 0
    while tried < tables:
        X, prog, _ = old.gen(rng, env.N, env.F, ou.P, ou.K, dict(old.BASE["null, re-run noise only"]))
        gone = np.broadcast_to((rng.random((env.F, env.N)) < 0.03)[:, None, :], X.shape)
        Xo = np.where(gone, np.nan, X)
        if sum(env._states(Xo, vendor, prog)) > env.EXACT2_LIMIT:
            continue                                     # _sides would build a grid past the limit: not laid out here
        tried += 1
        equal += env._states(Xo, vendor, prog) == grid_sizes(Xo, vendor, prog)

    X, prog, _ = old.gen(np.random.default_rng(seed + 1), env.N, env.F, ou.P, ou.K, dict(old.BASE["null, re-run noise only"]))
    Xo = np.full(X.shape, np.nan)
    states = env._states(Xo, vendor, prog)
    tracemalloc.start()
    t = time.perf_counter()
    ex = env.exact2(Xo, vendor, prog)
    t_exact = time.perf_counter() - t
    peak_exact = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    tracemalloc.start()
    t = time.perf_counter()
    r = env.conclusion(Xo, vendor, prog, np.random.default_rng(seed + 2), 1000)
    t_all = time.perf_counter() - t
    peak_all = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    out = dict(seed=seed, tables=tried, states_equal_grids=int(equal), stress_states=states, stress_exact2_returned_none=ex is None,
               stress_exact2_seconds=round(t_exact, 4), stress_exact2_peak_traced_mb=round(peak_exact / 2 ** 20, 2),
               stress_conclusion_exact=bool(r["exact"]), stress_conclusion_range=[round(float(x), 4) for x in r["range"]],
               stress_conclusion_word=r["conclusion"], stress_conclusion_seconds=round(t_all, 2),
               stress_conclusion_peak_traced_mb=round(peak_all / 2 ** 20, 2))
    out["expectations_written_before_the_run"] = {
        "T1 S _states equals the grids laid out on every random table": bool(equal == tried),
        "T2 S stress: 52,200,625 end states a program, and exact2 returns None": bool(states == [85 ** 4] * 2 and ex is None),
        "T3 S stress: exact2 refuses with less than 100 MB traced at its peak": bool(peak_exact < 100 * 2 ** 20),
        "T4 S stress: the conclusion is labelled exact False and its range lies inside [-1, 1]":
            bool(not r["exact"] and -1 <= r["range"][0] <= r["range"][1] <= 1),
    }
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "envelope_stress.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
