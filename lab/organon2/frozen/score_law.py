"""Score a law (predictor.py and params.json in a folder) on the bench's tests. No claims, no answers.

    ORGANON_REPO=<lab/organon> python3 -s -P score_law.py <world.py> <folder>

Same tests and same error as the registered scoring (test seed 1000). Prints one JSON line.
"""
import importlib.util
import json
import os
import sys

sys.path.insert(0, os.environ["ORGANON_REPO"])
import bench       # noqa: E402
import run_arms    # noqa: E402

world, folder = sys.argv[1], os.path.abspath(sys.argv[2])
factory = bench.factory_of(bench.load_module(world), 0)
man = factory(0).manual()
tests = bench.make_tests(factory, man, run_arms.TEST_SEED)
try:
    os.chdir(folder)
    spec = importlib.util.spec_from_file_location("law_predictor", os.path.join(folder, "predictor.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sc = bench.score_predictor(mod.predict, tests)
    print(json.dumps({"inside": float(sc["inside"]), "outside": float(sc["outside"]),
                      "failures": int(sc.get("failures", 0))}))
except Exception as ex:
    print(json.dumps({"inside": None, "outside": None, "error": repr(ex)[:200]}))
