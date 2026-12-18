"""ARC-07 scoring of PREREG.md §5 (F1-F7). Written before any ARC-07 model was trained beyond the smoke run.
python3 -s score7.py <eval7.json>"""
import json
import sys

import numpy as np

E = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)
ARMS = ("P64", "TX", "TXO", "P256", "P256G")
BEST = "TXO"


def get(arm, st, key, s=None):
    return float(np.mean([E[f"{arm}_s{sd}"][st][key] for sd in (SEEDS if s is None else (s,))]))


def metrics(s=None):
    o = {}
    for arm in ARMS:
        for st in ("ID", "NOVEL", "OUT", "TRI"):
            o[f"{arm}_{st}_excess"] = get(arm, st, "excess", s)
            o[f"{arm}_{st}_acc"] = get(arm, st, "acc", s)
        o[f"{arm}_ID_haw"] = get(arm, "ID", "excess_haw", s)
        o[f"{arm}_ID_shift_after"] = get(arm, "ID", "shift_after", s)
        o[f"{arm}_NOVEL_after"] = 0.5 * (get(arm, "NOVEL", "neg_after", s) + get(arm, "NOVEL", "dbl_after", s))
        o[f"{arm}_OUT_after"] = 0.5 * (get(arm, "OUT", "negoff_after", s) + get(arm, "OUT", "quad_after", s))
        o[f"{arm}_combined"] = float(np.mean([o[f"{arm}_{st}_excess"] for st in ("ID", "NOVEL", "OUT")]))
        sd = SEEDS if s is None else (s,)
        o[f"{arm}_params"] = E[f"{arm}_s{sd[0]}"]["params"]
        tr = [E[f"{arm}_s{x}"]["train_sec_logged"] for x in sd]
        o[f"{arm}_train_sec"] = float(np.mean(tr)) if all(v is not None for v in tr) else None
        o[f"{arm}_eval_sec"] = float(np.mean([sum(E[f"{arm}_s{x}"][st]["net_sec"] + E[f"{arm}_s{x}"][st]["tool_sec"]
                                                  for st in ("ID", "NOVEL", "OUT", "TRI")) for x in sd]))
    return o


def verdicts(o):
    v = {}
    v["F1"] = o["TX_ID_excess"] <= 0.5 * o["P256_ID_excess"]
    v["F2"] = o["TX_NOVEL_after"] <= 0.5 * o["P256G_NOVEL_after"]
    v["F3"] = o["P256_ID_excess"] <= 0.85 * o["P64_ID_excess"]
    v["F4"] = o["P256_OUT_after"] <= o["TX_OUT_after"] - 0.5
    v["F5"] = o[f"{BEST}_OUT_after"] <= o["P256_OUT_after"] + 0.2
    v["F6"] = o[f"{BEST}_combined"] < min(o["P256_combined"], o["P256G_combined"])
    v["F7"] = (o[f"{BEST}_train_sec"] <= o["P256_train_sec"] / 3) and (o[f"{BEST}_eval_sec"] <= o["P256_eval_sec"] / 3)
    return {k: ("held" if x else "failed") for k, x in v.items()}


out = metrics()
out["verdicts"] = verdicts(out)
out["per_seed_verdicts"] = {s: verdicts(metrics(s)) for s in SEEDS}
print(json.dumps(out, indent=1))
