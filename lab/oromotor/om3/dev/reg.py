# DEVELOPMENT ONLY: v2 on the ORO-MOTOR-02 cases (already seen), same world seeds as run_arms.py
import json, sys, time
sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M
from planner2 import Planner2
cases = json.load(open("/home/user/public-apis/lab/oromotor/om2/cases.json"))
for rep in (1, 2):
    for c in cases:
        k = int(c["case"][1:]); t = time.time()
        p = Planner2(M.MotorWorld(c["truth"], c["cands"], 1000 * rep + k, actions=c["actions"], budget=16))
        v = p.run()
        print(json.dumps(dict(case=c["case"], rep=rep, kind=c["kind"], key=c["correct"], verdict=v["verdict"],
              alts=v["alternatives"], reason=v["abstain_reason"][:90], cost=v["cost_spent"], actions=v["actions"],
              sec=round(time.time() - t, 1))), flush=True)
