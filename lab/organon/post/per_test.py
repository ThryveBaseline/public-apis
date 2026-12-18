import sys, os, json, importlib.util
import numpy as np
sys.path.insert(0, os.environ["ORGANON_REPO"])
import bench, run_arms
world, folder = sys.argv[1], sys.argv[2]
factory = bench.factory_of(bench.load_module(world), 0)
man = factory(0).manual()
spec = importlib.util.spec_from_file_location("pp", os.path.join(folder, "predictor.py")); m = importlib.util.module_from_spec(spec)
os.chdir(folder); spec.loader.exec_module(m)
for seed in (run_arms.TEST_SEED, 5, 6):
    tests = bench.make_tests(factory, man, seed)
    truth = np.concatenate([t["fy"] for t in tests]); sd = truth.std(axis=0)
    rows = {"inside": [], "outside": []}
    for t in tests:
        yh = np.asarray(m.predict(t["hu"].copy(), t["hy"].copy(), t["fu"].copy()), float).reshape(t["fy"].shape)
        rows[t["part"]].append(np.sqrt(np.mean(((yh - t["fy"]) / sd) ** 2)))
    for part in rows:
        e = np.array(rows[part]); print(seed, part, "rmse-of-rmse %.3f" % np.sqrt(np.mean(e**2)), "median %.3f" % np.median(e), "sorted top5", np.round(np.sort(e)[-5:], 2), "n>0.1:", int((e > 0.1).sum()), "of", len(e))
print("observables", man["observables"], "horizon", man["horizon"])
