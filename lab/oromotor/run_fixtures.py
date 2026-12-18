"""Run the planner and the fixed-design baseline on the synthetic motor fixtures.

  python3 run_fixtures.py <out dir> <seed> [fixture ...]
Writes per run: candidates.tsv, actions.tsv, verdict.tsv, trace.json; and summary.jsonl.
"""
import json, os, sys, time
import numpy as np
import motor as M
from planner import Planner, baseline_fixed, write_tsv

C_COLS = ["candidate_id", "predicted_observation", "residual", "uncertainty", "step", "adequate", "post_hoc", "next_action"]
A_COLS = ["action_id", "cost", "expected_discrimination", "step", "chosen", "purpose"]
V_COLS = ["verdict", "alternatives", "abstain_reason", "cost_spent", "actions", "note", "post_hoc"]


def correct(outcome, expected):
    kind, target = expected
    v = outcome["verdict"]
    if kind == "SELECT":
        return v == target
    if kind == "ABSTAIN":
        return v == "ABSTAIN" and set(outcome["alternatives"].split("|")) == set(target.split("|"))
    if kind == "NONE":
        return v in ("NONE", "ABSTAIN")
    return False


def main():
    out, seed = sys.argv[1], int(sys.argv[2])
    fids = sys.argv[3:] or list(M.FIXTURES)
    os.makedirs(out, exist_ok=True)
    for fid in fids:
        t0 = time.time()
        world, expected = M.fixture_world(fid, seed)
        p = Planner(world)
        v = p.run()
        d = os.path.join(out, "%s_s%d" % (fid, seed)); os.makedirs(d, exist_ok=True)
        write_tsv(os.path.join(d, "candidates.tsv"), p.rows_c, C_COLS)
        write_tsv(os.path.join(d, "actions.tsv"), p.rows_a, A_COLS)
        write_tsv(os.path.join(d, "verdict.tsv"), [v], V_COLS)
        json.dump(p.trace, open(os.path.join(d, "trace.json"), "w"), indent=1)
        t1 = time.time()
        bworld, _ = M.fixture_world(fid, seed)
        b = baseline_fixed(bworld, M.ORDER)
        rec = dict(fixture=fid, seed=seed, expected=list(expected),
                   planner=dict(verdict=v["verdict"], alternatives=v["alternatives"], reason=v["abstain_reason"],
                                cost=v["cost_spent"], actions=v["actions"], note=v.get("note", ""),
                                correct=correct(v, expected), seconds=round(t1 - t0, 1)),
                   baseline=dict(verdict=b["verdict"], cost=b["cost_spent"], actions=b["actions"],
                                 correct=correct(b, expected), bic=b["bic"], adequate=b["adequate"],
                                 seconds=round(time.time() - t1, 1)))
        with open(os.path.join(out, "summary.jsonl"), "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
