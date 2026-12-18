"""ORO-MOTOR-03, post hoc (written after scoring, after the other lab's review of 47eb6c65): a search over every
affordable design, in place of visc_mimic.py's three designs.

Question. With viscous drag as the truth, what is the largest power, over every design the budget of 16 allows, of
the planners' own absolute adequacy test (planner v2's `_detect`, under the world's stated reading noise) to reject
the best `load+quad` fit? Noiseless viscous-drag means give the noncentrality; the noise enters through the test.

Designs. The passive `hold12` once (as the planners run it), then
  A: any subset of the five paid actions (32 designs; the planners never repeat an action), and
  B: any multiset of paid actions with total cost <= 16 (467 designs, A included; repeats allowed).
Repeating the free `hold12` is left out: at cost 0 it would make the budget meaningless (a stated limit).

Strengths: N2's exact drawn drag (db 1.6653e-5, 0.0038 N*m at nominal speed) and 0.0045 / 0.0060 N*m.

Direction of the bound. The fit is a local least-squares search. A fit that misses the global minimum overstates the
residual and so the power; the reported maxima are therefore upper bounds on the power of this test as implemented,
up to `_detect`'s normal approximation of the noncentral chi-square.

Written before the run (expectations):
  E1: at N2's strength, the maximum over A is below 0.16 (p 0.8);
  E2: at N2's strength, the maximum over B is below 0.5 (p 0.7);
  E3: at 0.0060 N*m some design in A reaches 0.79 or more (the 'N2 as run' design did; p 0.95).
python3 -s design_bound.py <out.jsonl> <strength index 0..2> ..."""
import itertools
import json
import sys
import time

import numpy as np

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402
from planner2 import Planner2  # noqa: E402

N2_DB = 1.6652958396011376e-05
COST = {a: M.ACTIONS[a]["cost"] for a in M.ORDER}
W_NOM = float(M.MotorWorld({}, [], 0).steady((), np.zeros(0))[1])
STRENGTHS = [("N2 exact", N2_DB), ("0.0045 N*m", 0.0045 / W_NOM), ("0.0060 N*m", 0.0060 / W_NOM)]


def designs():
    out = []
    ranges = [range(16 // COST[a] + 1) for a in M.ORDER]
    for k in itertools.product(*ranges):
        if sum(n * COST[a] for n, a in zip(k, M.ORDER)) <= 16:
            out.append(tuple(k))
    return out


def main():
    out = sys.argv[1]
    idx = [int(x) for x in sys.argv[2:]]
    D = designs()
    with open(out, "w") as fh:
        for i in idx:
            name, db = STRENGTHS[i]
            p = Planner2(M.MotorWorld({"db": db}, [["load"], ["ibias"]], 0, actions=list(M.ORDER), budget=16))
            cache = dict(p._noiseless(("visc",), np.array([db]), ["hold12"] + list(M.ORDER)))
            t0 = time.time()
            for k in D:
                acts = [a for n, a in zip(k, M.ORDER) for _ in range(n)]
                data = [("hold12", cache["hold12"])] + [(a, cache[a]) for a in acts]
                f = p.fit(("load", "quad"), data=data)
                rec = dict(strength=name, db=db, counts=dict(zip(M.ORDER, k)), cost=sum(COST[a] for a in acts),
                           subset=int(max(k) <= 1), ss=round(float(f.ss), 4), power=round(float(p._detect(f)), 4))
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
            print(name, "done", len(D), "designs", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
