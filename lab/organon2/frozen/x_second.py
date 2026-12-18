"""Pick the deliveries for the second pass and prepare their folders. Run after x_analyze.py.

    python3 -s -P x_second.py <results dir> <agents dir> <server log dir> <first free port>

A delivery is picked when the loop withdrew its outside claim (X) or its inside claim (X-in).
If more than CAP are picked, a shuffle with a fixed seed keeps CAP of them. Each picked delivery
gets two copies of the first agent's folder:

  <run>_z    with the checker's report and experiments, and a lab holding one fifth of the budget
  <run>_z0   with no report, and a lab holding two fifths of the budget

Writes <results dir>/second_plan.json: one row per folder with its world, port and budget.
"""
import json
import math
import os
import random
import shutil
import sys

import x_report

CAP = 6
HERE = os.path.dirname(os.path.abspath(__file__))


def main(res, agents, logs, port0):
    D = json.load(open(os.path.join(res, "deliveries.json")))
    sel = sorted(d["run"] for d in D if d["delivered"] and (d["X"] or d["X_in"]))
    random.Random(2).shuffle(sel)
    sel = sorted(sel[:CAP])
    plan, port = [], int(port0)
    for run in sel:
        w = run.split("_")[0]
        fifth = int(math.ceil(0.2 * json.load(open(os.path.join(res, "manual", w + ".json")))["budget"]))
        for arm, brief, budget in (("z", "SECOND_PASS.md", fifth), ("z0", "SECOND_PASS_PLAIN.md", 2 * fifth)):
            dst = os.path.join(agents, "%s_%s" % (run, arm))
            if os.path.exists(dst):
                raise SystemExit("exists: " + dst)
            shutil.copytree(os.path.join(agents, run), dst, ignore=shutil.ignore_patterns("__pycache__"))
            notes = os.path.join(dst, "NOTES.md")
            if os.path.exists(notes):
                shutil.copy(notes, os.path.join(dst, "NOTES_first.md"))
            shutil.copy(os.path.join(HERE, brief), os.path.join(dst, "SECOND_PASS.md"))
            if arm == "z":
                x_report.main(res, run, os.path.join(logs, run + "_settle.log.episodes.json"), dst)
            plan.append({"run": "%s_%s" % (run, arm), "first": run, "arm": arm, "world": w, "port": port,
                         "world_seed": 2004, "budget": budget, "folder": dst})
            port += 1
    json.dump(plan, open(os.path.join(res, "second_plan.json"), "w"), indent=1)
    print(json.dumps({"picked": sel, "folders": len(plan)}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
