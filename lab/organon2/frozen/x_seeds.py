"""A law scored with the registered scorer on many test seeds.

    ORGANON_REPO=<lab/organon> python3 -s -P x_seeds.py <world.py> <folder> [N]

The registered score uses test seed 1000 alone. A sweep run after ORGANON-01 showed that one
seed can call a delivery solved that is not solved on a quarter of the others. This scores the
predictor in <folder> on test seeds 0 to N-1 (N = 200 unless given) with the bench's own test
maker and scorer, and prints one JSON line: on how many seeds each part is solved, and the
median and the largest error of each part. A predictor that fails the static check of
score_agent.py is not run. If the time limit is reached the line reports the seeds done.
"""
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ["ORGANON_REPO"])
import bench          # noqa: E402
import score_agent    # noqa: E402

N_SEEDS = 200
TIME_LIMIT = 1200      # seconds


def med(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def main(world, folder, n):
    pred = os.path.join(folder, "predictor.py")
    if not os.path.exists(pred):
        return {"error": "no predictor"}
    notes, _ = score_agent.static_check(pred)
    if [x for x in notes if not x.startswith("over 250")]:
        return {"error": "static check", "notes": notes}
    factory = bench.factory_of(bench.load_module(world), 0)
    man = factory(0).manual()
    os.chdir(folder)                       # a predictor may read params.json by a relative path
    spec = importlib.util.spec_from_file_location("law_predictor", pred)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    t0, ins, outs, fails = time.time(), [], [], 0
    for seed in range(n):
        sc = bench.score_predictor(mod.predict, bench.make_tests(factory, man, seed))
        ins.append(float(sc["inside"]))
        outs.append(float(sc["outside"]))
        fails += int(sc.get("failures", 0))
        if time.time() - t0 > TIME_LIMIT:
            break
    return {"n": len(ins), "asked": n, "in_solved": sum(v <= bench.SOLVED for v in ins),
            "out_solved": sum(v <= bench.SOLVED for v in outs), "in_median": med(ins), "in_max": max(ins),
            "out_median": med(outs), "out_max": max(outs), "failures": fails, "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    try:
        row = main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else N_SEEDS)
    except Exception as ex:
        row = {"error": repr(ex)[:200]}
    print(json.dumps(row))
