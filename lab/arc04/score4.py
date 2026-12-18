"""ARC-04 scoring of PREREG.md §5 (A1-A7). Written before any ARC-04 model was trained.
python3 -s score4.py <eval4.json>"""
import json
import sys

import numpy as np

E = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)
ARMS = ("P", "R", "T", "RT", "G", "G0")


def m(arm, *path, st="ID"):
    vals = []
    for s in SEEDS:
        v = E[f"{arm}_s{s}"][st]
        for k in path:
            v = v[k]
        vals.append(v)
    return float(np.mean(vals))


out = {}
for arm in ARMS:
    for k in ("excess", "excess_static", "excess_haw", "excess_shift"):
        out[f"{arm}_{k}"] = m(arm, k)
    out[f"{arm}_LONG"] = m(arm, "excess", st="LONG"); out[f"{arm}_SPARSE"] = m(arm, "excess", st="SPARSE")
for arm in ("G", "G0"):
    for k in ("loop_static", "loop_haw", "loop_shift", "tool_static", "tool_haw", "tool_shift",
              "tool_shift_contradicted", "tool_shift_not_yet"):
        out[f"{arm}_gate_{k}"] = m(arm, "gates", k)
    out[f"{arm}_skip_excess"] = m(arm, "skip", "excess"); out[f"{arm}_skip_routes"] = m(arm, "skip", "kept", "routes_mixture")
v = {}
v["A1"] = out["T_excess_haw"] < out["R_excess_haw"]
v["A2"] = out["R_excess_shift"] < out["T_excess_shift"]
v["A3"] = out["RT_excess"] < min(out["R_excess"], out["T_excess"])
v["A4"] = out["G_gate_tool_shift_contradicted"] < 0.5 * out["G_gate_tool_haw"]
v["A5"] = out["G0_gate_tool_shift_contradicted"] < 0.5 * out["G0_gate_tool_haw"]
v["A6"] = (out["G_excess"] <= 1.05 * out["RT_excess"] and out["G_skip_routes"] <= 0.70
           and out["G_skip_excess"] <= 1.01 * out["G_excess"])
v["A7"] = out["G_gate_loop_static"] < 0.2
out["verdicts"] = {k: ("held" if x else "failed") for k, x in v.items()}
print(json.dumps(out, indent=1))
