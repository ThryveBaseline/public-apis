"""ORO-MOTOR-03, post hoc (after the other lab's review of 47eb6c65): can planner v2 return SELECT while the truth
sits in its own `alternatives`, with an empty abstention reason?

The path. planner2.py, run(): once one survivor has held on fresh data, the families dropped by the nested
likelihood-ratio rule (`_survivors`: an adequate bigger family whose extra parameter is not significant at 99%) that
no untried action separates are listed in `keep`, and the verdict is the survivor's name with `keep` as
`alternatives` and no abstention reason. OM3 ran this path on case N6 in both replicates (truth nominal; verdict
`nominal`, alternatives `R|ibias|load`), and the key there was SELECT `nominal`, so no wrong SELECT came of it.

Here the candidate set is T6's (nominal, R, load, ibias), but the truth carries one small fault: R, load or current
bias, at a fraction of the smallest size ORO-MOTOR's templates draw for that fault (R 1.6 ohm, i.e. 0.6 above
nominal; load 0.003 N*m; bias 0.05 A). A run that returns SELECT `nominal` while listing the true fault's family in
`alternatives` is a computed instance of the path the review identified, ending in a wrong SELECT under a key that
names the fault.

Written before the run (expectations):
  F1: at 0.10 of the template minimum, every run returns SELECT nominal with the true family in alternatives (p 0.8);
  F2: at 0.50 of the template minimum, no run returns SELECT nominal (p 0.6);
  F3: no run in this grid returns ABSTAIN (p 0.7).
These are not a test of the planner's power. A fault small enough is invisible to any design; the question is what
the verdict says when it is.
python3 -s nested_select.py <out.jsonl>"""
import json
import sys
import time

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402
from planner2 import Planner2  # noqa: E402

CANDS = [[], ["R"], ["load"], ["ibias"]]
FAULTS = {"R": lambda f: {"R": 1.0 + 0.6 * f}, "load": lambda f: {"tx": 0.003 * f}, "ibias": lambda f: {"bi": 0.05 * f}}
FRACS = (0.05, 0.10, 0.20, 0.35, 0.50)
SEEDS = (7001, 7002)


def main(out):
    with open(out, "w") as fh:
        for kind, mk in FAULTS.items():
            for frac in FRACS:
                for seed in SEEDS:
                    t0 = time.time()
                    p = Planner2(M.MotorWorld(mk(frac), CANDS, seed, actions=list(M.ORDER), budget=16))
                    v = p.run()
                    alts = [a for a in v.get("alternatives", "").split("|") if a]
                    rec = dict(kind=kind, frac=frac, seed=seed, truth=mk(frac), verdict=v["verdict"],
                               alternatives=v.get("alternatives", ""), reason=v.get("abstain_reason", ""),
                               actions=v["actions"], cost=v["cost_spent"],
                               select_with_truth_listed=int(v["verdict"] not in ("ABSTAIN", "NONE", kind)
                                                            and kind in alts),
                               seconds=round(time.time() - t0, 1))
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                    print(kind, frac, seed, v["verdict"], rec["alternatives"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
