"""ARC-05 scoring of PREREG.md §5 (C1-C6). Written before any ARC-05 model was trained beyond the smoke run.
python3 -s score5.py <eval5.json>"""
import json
import sys

import numpy as np

E = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)


def m(arm, st, key, sub=None):
    vals = []
    for s in SEEDS:
        r = E[f"{arm}_s{s}"][st]
        r = r[sub] if sub else r
        vals.append(r[key])
    return float(np.mean(vals))


def after_novel(arm, sub=None):
    """NEG and DBL after-contradiction excess, weighted by their position counts (shares x rows are per kind)."""
    vals = []
    for s in SEEDS:
        r = E[f"{arm}_s{s}"]["NOVEL"]; r = r[sub] if sub else r
        vals.append(0.5 * (r["neg_after"] + r["dbl_after"]))
    return float(np.mean(vals))


out = {}
for arm in ("TS", "TX", "TS+repair"):
    for st in ("ID", "NOVEL"):
        for k in ("excess", "excess_static", "excess_haw"):
            out[f"{arm}_{st}_{k}"] = m(arm, st, k)
    for k in ("excess_shift", "shift_before", "shift_after"):
        out[f"{arm}_ID_{k}"] = m(arm, "ID", k)
        out[f"{arm}_ID_{k}_tool_off"] = m(arm, "ID", k, "tool_off")
    for k in ("excess_neg", "excess_dbl", "neg_before", "neg_after", "dbl_before", "dbl_after"):
        out[f"{arm}_NOVEL_{k}"] = m(arm, "NOVEL", k)
        out[f"{arm}_NOVEL_{k}_tool_off"] = m(arm, "NOVEL", k, "tool_off")
    out[f"{arm}_NOVEL_after_mean"] = after_novel(arm)
T = E["tool_only"]
out["repair_tool_only_NOVEL_after_mean"] = 0.5 * (T["NOVEL"]["repair"]["neg_after"] + T["NOVEL"]["repair"]["dbl_after"])
out["haw_tool_only_NOVEL_after_mean"] = 0.5 * (T["NOVEL"]["HAW"]["neg_after"] + T["NOVEL"]["HAW"]["dbl_after"])
v = {}
v["C1"] = out["TX_ID_shift_after"] <= 0.5 * out["TS_ID_shift_after"]
v["C2"] = out["TX_NOVEL_after_mean"] <= 0.5 * out["TS_NOVEL_after_mean"]
v["C3"] = out["TX_ID_shift_before"] >= 0.8 * out["TS_ID_shift_before"]
v["C4"] = out["TX_ID_excess_haw"] <= out["TS_ID_excess_haw"] + 0.01
v["C5"] = out["TX_ID_excess"] <= 0.5 * out["TS_ID_excess"]
v["C6"] = out["TX_NOVEL_after_mean"] < out["repair_tool_only_NOVEL_after_mean"]
out["verdicts"] = {k: ("held" if x else "failed") for k, x in v.items()}
print(json.dumps(out, indent=1))
