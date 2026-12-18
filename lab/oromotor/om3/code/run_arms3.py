"""ORO-MOTOR-03: run planner v2, planner v1.1 and the fixed-design rival on the hidden cases.

    python3 run_arms3.py <out dir> <replicate> < cases.json

World seed 1000*replicate + case number, so the three arms of a replicate face motors with
the same noise stream. v2's library precheck is computed once per domain and reused.
"""
import json
import os
import sys
import time

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402
from planner import Planner, baseline_fixed, write_tsv  # noqa: E402
from planner2 import Planner2  # noqa: E402
from run_fixtures import C_COLS, A_COLS, V_COLS  # noqa: E402

PRE_COLS = ["true", "rival", "size", "noncentrality", "power", "design"]


def rec(v, t0):
    return dict(verdict=v["verdict"], alternatives=v.get("alternatives", ""), reason=v.get("abstain_reason", ""),
                cost=v["cost_spent"], actions=v["actions"], seconds=round(time.time() - t0, 1))


def main(out, rep):
    cases = json.load(sys.stdin)
    os.makedirs(out, exist_ok=True)
    for c in cases:
        k = int(c["case"][1:])
        seed = 1000 * rep + k
        r = dict(case=c["case"], rep=rep)
        for arm, cls in (("v2", Planner2), ("v1", Planner)):
            t0 = time.time()
            p = cls(M.MotorWorld(c["truth"], c["cands"], seed, actions=c["actions"], budget=16))
            v = p.run()
            r[arm] = rec(v, t0)
            d = os.path.join(out, "rep%d_%s_%s" % (rep, c["case"], arm))
            os.makedirs(d, exist_ok=True)
            write_tsv(os.path.join(d, "candidates.tsv"), p.rows_c, C_COLS)
            write_tsv(os.path.join(d, "actions.tsv"), p.rows_a, A_COLS)
            write_tsv(os.path.join(d, "verdict.tsv"), [v], V_COLS)
            if arm == "v2":
                write_tsv(os.path.join(d, "precheck.tsv"), p.pre_rows, PRE_COLS)
        t0 = time.time()
        b = baseline_fixed(M.MotorWorld(c["truth"], c["cands"], seed, actions=c["actions"], budget=16), M.ORDER)
        r["rival"] = rec(b, t0)
        with open(os.path.join(out, "summary.jsonl"), "a") as fh:
            fh.write(json.dumps(r) + "\n")
        print(c["case"], rep, "done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
