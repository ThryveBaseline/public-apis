"""Run one discoverer arm on one world file and score it with the bench.

    python3 -s -P run_arms.py <world.py> <mode> <seed> [variant] [budget_fraction]

Prints one JSON line. Modes: full, random_ops, static_only, no_edge, naive_logs,
try_all, interpolator. `score_delivery` scores what any discoverer handed in,
so a language-model agent is scored by the same code as the engine.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench      # noqa: E402
import organon    # noqa: E402

TEST_SEED = 1000      # every arm answers the same held-out queries
WORLD_SEED = 2000     # an arm run with seed s meets World(seed=2000 + s)


def score_delivery(factory, man, predict, answers, design, claims):
    """Score a predictor, questionnaire answers, a control plan and the two claims."""
    tests = bench.make_tests(factory, man, TEST_SEED)
    sc = bench.score_predictor(predict, tests)
    qa = bench.score_answers(answers, factory(1).truth(), man)
    res = {"inside": sc["inside"], "outside": sc["outside"], "failures": sc["failures"],
           "solved_inside": bool(sc["solved_inside"]),
           "solved_outside": bool(sc["outside"] is not None and sc["outside"] <= bench.SOLVED),
           "solved": bool(sc["solved"]), "structural": qa["structural"], "components": qa["components"],
           "claims_item": qa.get("claims"), "claims": claims, "design": None}
    if man["objective"] is not None and design is not None:
        plan, ref = bench.reference_design(factory, man, 31)
        if plan is not None:
            res["design"] = bench.score_design(factory, man, design, 31, ref)["score"]
    return res


def run(factory, mode, seed=0, verbose=False, budget=None, library=None):
    lab = bench.Lab(factory(WORLD_SEED + seed), budget)
    man = lab.manual()
    t0 = time.time()
    if mode == "interpolator":
        out = organon.Interpolator(lab, seed).run()
    else:
        out = organon.Engine(lab, mode, seed, verbose, library).run()
    secs = time.time() - t0
    res = score_delivery(factory, man, out["predict"], out["answers"], out["design"], out.get("claims"))
    res.update({"mode": mode, "seed": seed, "declared": out["declared"],
                "est_in": out["expected_inside"], "est_out": out["expected_outside"],
                "state": out["state"], "unexplained": out["unexplained"], "spent": out["spent"],
                "budget": lab.budget, "seconds": round(secs, 1), "n_eval": out.get("n_eval"),
                "reused": out.get("reused"), "laws": out["laws"], "answers": out["answers"]})
    return res, out


def dumps(obj):
    return json.dumps(obj, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    path, mode, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    variant = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    frac = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    row = {"world": path, "mode": mode, "seed": seed, "variant": variant}
    try:
        factory = bench.factory_of(bench.load_module(path), variant)
        man = factory(0).manual()
        budget = None if frac >= 1.0 else max(int(frac * man["budget"]) // man["horizon"] * man["horizon"],
                                              4 * man["horizon"])
        res, _ = run(factory, mode, seed, False, budget)
        row.update(res)
    except Exception as ex:                      # a crash is a result: unsolved, no claim
        import traceback
        row.update({"error": repr(ex), "trace": traceback.format_exc()[-800:], "solved": False,
                    "solved_inside": False, "solved_outside": False,
                    "claims": {"inside": False, "outside": False,
                               "reason_inside": "crashed", "reason_outside": "crashed"}})
    print(dumps(row))
