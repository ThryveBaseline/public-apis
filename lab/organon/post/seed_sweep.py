"""Post hoc: one delivery scored with the bench's own scorer over many test seeds.

    ORGANON_REPO=<lab/organon> python3 -s -P seed_sweep.py <world.py> <delivery folder> <first seed> <n seeds>

The registered score uses test seed 1000 only. This script asks how often the same delivery
would have been solved had the test seed been another one. For every seed it prints

  inside, outside   the registered score (bench.score_predictor on bench.make_tests): per
                    observable, the error over all episodes of the part pooled, divided by the
                    spread of the truth, then averaged over observables
  ep_over           how many inside episodes have an error of their own above 0.10
                    (a diagnostic on another aggregation; never compared with the 0.10 bar
                    for a part)
  ep_max            the largest such episode error

and at the end the share of seeds with the registered inside score above 0.10, the same for
outside, and the share of single inside episodes above 0.10. Seed 1000 is always run first as
a check against the published row.
"""
import importlib.util
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.environ["ORGANON_REPO"])
import bench       # noqa: E402
import run_arms    # noqa: E402


def main(world, folder, first, n):
    factory = bench.factory_of(bench.load_module(world), 0)
    man = factory(0).manual()
    spec = importlib.util.spec_from_file_location("delivered", os.path.join(folder, "predictor.py"))
    mod = importlib.util.module_from_spec(spec)
    os.chdir(folder)                                   # a predictor may read params.json by a relative path
    spec.loader.exec_module(mod)
    rows = []
    for seed in [run_arms.TEST_SEED] + list(range(first, first + n)):
        tests = bench.make_tests(factory, man, seed)
        sc = bench.score_predictor(mod.predict, tests)
        sd = np.maximum(np.concatenate([t["fy"] for t in tests]).std(axis=0), 1e-12)
        ep = []
        for t in tests:
            if t["part"] != "inside":
                continue
            yh = np.asarray(mod.predict(t["hu"].copy(), t["hy"].copy(), t["fu"].copy()), float).reshape(t["fy"].shape)
            ep.append(float(np.sqrt(np.mean(((yh - t["fy"]) / sd) ** 2))))
        row = {"seed": seed, "inside": sc["inside"], "outside": sc["outside"], "failures": sc["failures"],
               "ep_n": len(ep), "ep_over": int(sum(e > 0.10 for e in ep)), "ep_max": max(ep)}
        rows.append(row)
        print(json.dumps(row), flush=True)
    sweep = rows[1:]
    print(json.dumps({
        "summary": os.path.basename(os.path.abspath(folder)), "seeds": len(sweep),
        "check_seed_1000": {"inside": rows[0]["inside"], "outside": rows[0]["outside"]},
        "inside_over_0.10": int(sum(r["inside"] > bench.SOLVED for r in sweep)),
        "outside_over_0.10": int(sum(r["outside"] > bench.SOLVED for r in sweep)),
        "inside_median": float(np.median([r["inside"] for r in sweep])),
        "inside_max": float(max(r["inside"] for r in sweep)),
        "episodes": int(sum(r["ep_n"] for r in sweep)),
        "episodes_over_0.10": int(sum(r["ep_over"] for r in sweep)),
        "seeds_with_an_episode_over": int(sum(r["ep_over"] > 0 for r in sweep)),
    }))


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
