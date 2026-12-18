"""Run the frozen planner on the held-out fixtures (heldout.py).

  python3 run_heldout.py <out dir>
Grid: translation {literal, family} x budget {1, 3} x noise {none, seeds 201-203} x cases.
"""
import json, os, sys, time
import heldout as H
from planner import Planner, write_tsv
from run_fixtures import C_COLS, A_COLS, V_COLS

ORIGINAL = {"literal": H.LITERAL, "family": H.FAMILY}


def expected(case, translation):
    lit = translation == "literal"
    return {
        "A": ("SELECT", "@A_R" if lit else "R+load"),
        "B": ("SELECT", "@B_imbalance" if lit else "imb"),
        "C": ("REJECT_ORIGINAL", ""),
        "D_ref": ("SELECT", "@D_nominal" if lit else "nominal"),
        "D_noref": ("ABSTAIN", "@D_composite|@D_nominal" if lit else "ibias+load+wbias|nominal"),
        "Dc_ref": ("SELECT", "@D_composite" if lit else "ibias+load+wbias"),
        "Dc_noref": ("ABSTAIN", "@D_composite|@D_nominal" if lit else "ibias+load+wbias|nominal"),
    }[case]


def grade(v, exp, originals, w):
    kind, target = exp
    if kind == "SELECT":
        return v["verdict"] == target
    if kind == "ABSTAIN":
        return v["verdict"] == "ABSTAIN" and set(v["alternatives"].split("|")) == set(target.split("|"))
    if kind == "REJECT_ORIGINAL":
        return v["verdict"] not in {w.name(tuple(c)) for c in originals}
    return False


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for translation in ("literal", "family"):
        for budget in (1, 3):
            for seed in (None, 201, 202, 203):
                for case in H.CASES:
                    t0 = time.time()
                    w = H.world(case, translation, budget, seed)
                    p = Planner(w)
                    v = p.run()
                    tag = "%s_b%d_%s_%s" % (translation, budget, "exact" if seed is None else "s%d" % seed, case)
                    d = os.path.join(out, tag); os.makedirs(d, exist_ok=True)
                    write_tsv(os.path.join(d, "candidates.tsv"), p.rows_c, C_COLS)
                    write_tsv(os.path.join(d, "actions.tsv"), p.rows_a, A_COLS)
                    write_tsv(os.path.join(d, "verdict.tsv"), [v], V_COLS)
                    json.dump(p.trace, open(os.path.join(d, "trace.json"), "w"), indent=1)
                    exp = expected(case, translation)
                    originals = ORIGINAL[translation][H.CASES[case][0]]
                    rec = dict(translation=translation, budget=budget, seed=seed, case=case, expected=list(exp),
                               verdict=v["verdict"], alternatives=v["alternatives"], reason=v["abstain_reason"],
                               post_hoc=v.get("post_hoc", ""), note=v.get("note", ""), cost=v["cost_spent"],
                               actions=v["actions"], correct=grade(v, exp, originals, w),
                               seconds=round(time.time() - t0, 2))
                    with open(os.path.join(out, "summary.jsonl"), "a") as fh:
                        fh.write(json.dumps(rec) + "\n")
                    print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
