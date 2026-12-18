"""ORO-MOTOR-02: run the planner and the fixed-design rival on the hidden cases.

    python3 run_arms.py <out dir> <replicate> < cases.json

World seed 1000*replicate + case number, as in serve.py, so both arms and the agent of the
same replicate face motors with the same noise stream.
"""
import json
import os
import sys
import time

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402
from planner import Planner, baseline_fixed, write_tsv  # noqa: E402
from run_fixtures import C_COLS, A_COLS, V_COLS, correct  # noqa: E402


def main(out, rep):
    cases = json.load(sys.stdin)
    os.makedirs(out, exist_ok=True)
    for c in cases:
        k = int(c["case"][1:])
        seed = 1000 * rep + k
        exp = tuple(c["correct"])
        t0 = time.time()
        p = Planner(M.MotorWorld(c["truth"], c["cands"], seed, actions=c["actions"], budget=16))
        v = p.run()
        d = os.path.join(out, "rep%d_%s" % (rep, c["case"]))
        os.makedirs(d, exist_ok=True)
        write_tsv(os.path.join(d, "candidates.tsv"), p.rows_c, C_COLS)
        write_tsv(os.path.join(d, "actions.tsv"), p.rows_a, A_COLS)
        write_tsv(os.path.join(d, "verdict.tsv"), [v], V_COLS)
        t1 = time.time()
        b = baseline_fixed(M.MotorWorld(c["truth"], c["cands"], seed, actions=c["actions"], budget=16), M.ORDER)
        rec = dict(case=c["case"], rep=rep, expected=list(exp),
                   planner=dict(verdict=v["verdict"], alternatives=v["alternatives"], reason=v["abstain_reason"],
                                cost=v["cost_spent"], actions=v["actions"], correct=correct(v, exp),
                                seconds=round(t1 - t0, 1)),
                   rival=dict(verdict=b["verdict"], cost=b["cost_spent"], actions=b["actions"],
                              correct=correct(b, exp), seconds=round(time.time() - t1, 1)))
        with open(os.path.join(out, "summary.jsonl"), "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(c["case"], rep, "done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
