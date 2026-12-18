"""Post hoc: what does a world's own reference solver score on given test seeds (with a given lab seed)?"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.environ["ORGANON_REPO"])
import bench, run_arms
world = sys.argv[1]
mod = bench.load_module(world)
factory = bench.factory_of(mod, 0)
man = factory(0).manual()
for lab_seed in (2000, 2001):
    lab = bench.Lab(factory(lab_seed))
    predict = mod.reference_solver(lab)
    for seed in (run_arms.TEST_SEED, 5, 6):
        tests = bench.make_tests(factory, man, seed)
        sc = bench.score_predictor(predict, tests)
        truth = np.concatenate([t["fy"] for t in tests]); sd = truth.std(axis=0)
        e = {"inside": [], "outside": []}
        for t in tests:
            yh = np.asarray(predict(t["hu"].copy(), t["hy"].copy(), t["fu"].copy()), float).reshape(t["fy"].shape)
            e[t["part"]].append(np.sqrt(np.mean(((yh - t["fy"]) / sd) ** 2)))
        print("lab seed", lab_seed, "test seed", seed, {k: (round(float(v), 3) if isinstance(v, float) else v) for k, v in sc.items() if k in ("inside", "outside")},
              "worst inside", np.round(np.sort(e["inside"])[-2:], 2), "worst outside", np.round(np.sort(e["outside"])[-2:], 2))
