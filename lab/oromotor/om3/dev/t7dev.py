# DEVELOPMENT ONLY: T7 template on development seeds (not the secret seed), v2 and v1.1
import json, sys, time
import numpy as np
sys.path.insert(0, "/home/user/public-apis/lab/oromotor"); sys.path.insert(0, "/home/user/public-apis/lab/oromotor/om3/code")
import motor as M
from planner import Planner
from planner2 import Planner2
import fresh3
rng = np.random.default_rng(777)
for k in range(3):
    c = fresh3.draw("T7", rng)
    for arm, cls in (("v2", Planner2), ("v1", Planner)):
        t = time.time()
        p = cls(M.MotorWorld(c["truth"], c["cands"], 500 + k, actions=c["actions"], budget=16))
        v = p.run()
        print(json.dumps(dict(k=k, arm=arm, truth=c["truth"], verdict=v["verdict"], alts=v["alternatives"],
              cost=v["cost_spent"], actions=v["actions"], sec=round(time.time() - t, 1),
              purposes=sorted({r.get("purpose", "") for r in p.rows_a if r.get("chosen") == 1}))), flush=True)
