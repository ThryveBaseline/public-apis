"""First half of the hybrid arm: the engine works with part of the budget and writes a report.

    python3 -s -P hybrid_prepare.py <world.py> <budget_fraction> <out_dir>

Writes <out_dir>/engine_report.json and prints one JSON line with the engine's
own score at that budget. If the engine withholds a claim, a language-model
agent receives the report and the rest of the budget.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench       # noqa: E402
import organon     # noqa: E402
import run_arms    # noqa: E402

if __name__ == "__main__":
    path, frac, out_dir = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    factory = bench.factory_of(bench.load_module(path), 0)
    man = factory(0).manual()
    T, B = man["horizon"], man["budget"]
    part = max(int(frac * B) // T * T, 4 * T)
    lab = bench.Lab(factory(run_arms.WORLD_SEED), part)
    out = organon.Engine(lab, "full", 0, False, None).run()
    res = run_arms.score_delivery(factory, man, out["predict"], out["answers"], out["design"], out["claims"])
    report = {"budget_total": B, "budget_spent_by_engine": lab.spent, "budget_left": B - lab.spent,
              "claims": out["claims"], "expected_inside": out["expected_inside"],
              "expected_outside": out["expected_outside"], "class": out["state"], "laws": out["laws"],
              "unexplained": out["unexplained"], "answers": out["answers"], "design": out["design"],
              "trace": out["trace"], "experiments": lab.episodes}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "engine_report.json"), "w") as f:
        f.write(run_arms.dumps(report))
    res.update({"world": path, "mode": "engine_part", "fraction": frac, "spent": lab.spent,
                "budget_left": B - lab.spent, "est_in": out["expected_inside"], "est_out": out["expected_outside"]})
    print(run_arms.dumps(res))
