"""ARC-08 scoring of PREREG.md §6 (H1-H7). Written before any ARC-08 model was trained beyond the smoke run.
python3 -s score8.py <eval8.json>"""
import json
import sys

import numpy as np

E = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)
ARMS = ("TS", "TX", "TXO", "LX0", "LXS")


def get(arm, st, key, s=None):
    return float(np.mean([E[f"{arm}_s{sd}"][st][key] for sd in (SEEDS if s is None else (s,))]))


def metrics(s=None):
    o = {}
    for arm in ARMS:
        for st in ("ID", "NOVEL", "OUT", "TRI", "FAR"):
            o[f"{arm}_{st}_excess"] = get(arm, st, "excess", s)
        o[f"{arm}_ID_shift_after"] = get(arm, "ID", "shift_after", s)
        o[f"{arm}_NOVEL_after"] = 0.5 * (get(arm, "NOVEL", "neg_after", s) + get(arm, "NOVEL", "dbl_after", s))
        o[f"{arm}_OUT_after"] = 0.5 * (get(arm, "OUT", "negoff_after", s) + get(arm, "OUT", "quad_after", s))
        o[f"{arm}_OUT_after_grown"] = 0.5 * (get(arm, "OUT", "negoff_after_grown", s)
                                             + get(arm, "OUT", "quad_after_grown", s))
        o[f"{arm}_TRI_after"] = get(arm, "TRI", "tri_after", s)
        o[f"{arm}_FIB_after"] = get(arm, "FAR", "fib_after", s)
        o[f"{arm}_SQR_after"] = get(arm, "FAR", "sqr_after", s)
        o[f"{arm}_combined"] = float(np.mean([o[f"{arm}_{st}_excess"] for st in ("ID", "NOVEL", "OUT", "FAR")]))
    T = E["tool_only"]
    full = 6 * 6 * 7 * 7 * 24
    o["lazy_hyp_steps_mean"] = float(np.mean([T[st]["lazy_cost"]["hyp_steps_g0"] + T[st]["lazy_cost"]["hyp_steps_aff_mean"]
                                              for st in ("ID", "NOVEL", "OUT", "TRI", "FAR")]))
    o["full_hyp_steps"] = float(full)
    o["lazy_share_grown"] = {st: T[st]["lazy_cost"]["share_grown"] for st in ("ID", "NOVEL", "OUT", "TRI", "FAR")}
    return o


def verdicts(o):
    v = {}
    v["H1"] = o["LX0_OUT_after"] <= 0.5 * o["TXO_OUT_after"]
    v["H2"] = (o["LX0_ID_excess"] <= o["TX_ID_excess"] + 0.01) and (o["LX0_NOVEL_after"] <= o["TX_NOVEL_after"] + 0.02)
    v["H3"] = o["LX0_FIB_after"] >= o["TS_FIB_after"] + 0.5
    v["H4"] = o["LXS_FIB_after"] <= o["TS_FIB_after"] + 0.3
    v["H5"] = (o["LXS_OUT_after"] <= o["LX0_OUT_after"] + 0.15) and (o["LXS_ID_excess"] <= o["LX0_ID_excess"] + 0.02)
    v["H6"] = o["LXS_combined"] < o["TXO_combined"]
    v["H7"] = o["lazy_hyp_steps_mean"] <= 0.6 * o["full_hyp_steps"]
    return {k: ("held" if x else "failed") for k, x in v.items()}


out = metrics()
out["verdicts"] = verdicts(out)
out["per_seed_verdicts"] = {s: verdicts(metrics(s)) for s in SEEDS}
print(json.dumps(out, indent=1))
