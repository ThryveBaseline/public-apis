"""Harness, not part of the frozen set: agent folders and the serving plan for the first pass.

    python3 -s -P x_prepare.py <agents dir> <plan.json out> <organon repo>
"""
import json, os, shutil, sys

agents, plan_path, repo = sys.argv[1:4]
plan = []
for n in range(1, 13):
    for k in (1, 2):
        run = "x%02d_r%d" % (n, k)
        d = os.path.join(agents, run)
        os.makedirs(d)
        for f in ("AGENT_BRIEF.md", "client.py"):
            shutil.copy(os.path.join(repo, f), os.path.join(d, f))
        plan.append({"run": run, "world": "x%02d" % n, "port": 48000 + 100 * k + n, "world_seed": 1999 + k, "budget": 0})
json.dump(plan, open(plan_path, "w"), indent=1)
print(len(plan), "folders")
