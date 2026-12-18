"""Post hoc: how far apart are the two independent agent deliveries for one world?

    ORGANON_REPO=<lab/organon> python3 -s -P pair_post.py <world.py> <delivery folder 1> <delivery folder 2> <label>

Both predictors answer the bench's test queries (seed 1000). The distance is the root-mean-square
difference between their answers divided by the spread of the true answers, per part: the same
scale as the scored error. Also printed: each predictor's own error, and the error of their mean.
"""
import importlib.util, json, os, sys
import numpy as np
sys.path.insert(0, os.environ["ORGANON_REPO"])
import bench, run_arms


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(folder, "predictor.py"))
    m = importlib.util.module_from_spec(spec)
    cwd = os.getcwd(); os.chdir(folder)
    spec.loader.exec_module(m)
    def predict(hu, hy, fu):
        os.chdir(folder)
        try:
            return m.predict(hu, hy, fu)
        finally:
            os.chdir(cwd)
    os.chdir(cwd)
    return predict


world, fa, fb, label = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), sys.argv[4]
factory = bench.factory_of(bench.load_module(world), 0)
man = factory(0).manual()
pa, pb = load(fa, "pa"), load(fb, "pb")
tests = bench.make_tests(factory, man, run_arms.TEST_SEED)
sd = np.maximum(np.concatenate([t["fy"] for t in tests]).std(axis=0), 1e-12)
acc = {"inside": [], "outside": []}
for t in tests:
    ya = np.asarray(pa(t["hu"].copy(), t["hy"].copy(), t["fu"].copy()), float).reshape(t["fy"].shape)
    yb = np.asarray(pb(t["hu"].copy(), t["hy"].copy(), t["fu"].copy()), float).reshape(t["fy"].shape)
    acc[t["part"]].append((((ya - yb) / sd) ** 2, ((ya - t["fy"]) / sd) ** 2, ((yb - t["fy"]) / sd) ** 2,
                           (((ya + yb) / 2 - t["fy"]) / sd) ** 2))
out = {"world": label}
for part, rows in acc.items():
    for j, key in enumerate(("apart", "err_1", "err_2", "err_mean")):
        out["%s_%s" % (key, part)] = round(float(np.sqrt(np.mean(np.concatenate([r[j].ravel() for r in rows])))), 4)
print(json.dumps(out))
