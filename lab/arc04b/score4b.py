"""ARC-04b scoring of PREREG.md §5 (B1-B7). Written before any ARC-04b model was trained beyond the smoke runs.
python3 -s score4b.py <eval4b.json>[,<eval4b.json>...] <ARC-04 eval4.json>
Baselines G and T are ARC-04's committed models and evaluation (same training stream, same test sets)."""
import json
import sys

import numpy as np

E = {}
for f in sys.argv[1].split(","):
    E.update(json.load(open(f)))
A4 = json.load(open(sys.argv[2])); SEEDS = (0, 1, 2)


def m(src, arm, *path, st="ID"):
    vals = []
    for s in SEEDS:
        v = src[f"{arm}_s{s}"][st]
        for k in path:
            v = v[k]
        vals.append(v)
    return float(np.mean(vals))


out = {}
for src, arms in ((E, ("GS", "GS0", "GF", "TS")), (A4, ("G", "T"))):
    for arm in arms:
        for k in ("excess", "excess_static", "excess_haw", "excess_shift"):
            out[f"{arm}_{k}"] = m(src, arm, k)
        out[f"{arm}_LONG"] = m(src, arm, "excess", st="LONG"); out[f"{arm}_SPARSE"] = m(src, arm, "excess", st="SPARSE")
        out[f"{arm}_tool_off_shift"] = m(src, arm, "tool_off", "excess_shift")
for arm in ("GS", "GS0", "GF"):
    for k in ("loop_static", "loop_haw", "loop_shift", "tool_static", "tool_haw", "tool_shift",
              "tool_shift_contradicted", "tool_shift_not_yet"):
        out[f"{arm}_gate_{k}"] = m(E, arm, "gates", k)
    out[f"{arm}_skip_excess"] = m(E, arm, "skip", "excess")
    out[f"{arm}_skip_routes"] = m(E, arm, "skip", "kept", "routes_mixture")
    out[f"{arm}_skip_tool_kept_shift_contradicted"] = m(E, arm, "skip", "kept", "tool_shift_contradicted")
    out[f"{arm}_tool_open_excess"] = m(E, arm, "tool_open", "excess")
    out[f"{arm}_tool_open_shift"] = m(E, arm, "tool_open", "excess_shift")
    out[f"{arm}_tool_open_haw"] = m(E, arm, "tool_open", "excess_haw")
v = {}
v["B1"] = out["GS_gate_tool_shift_contradicted"] < 0.5 * out["GS_gate_tool_haw"]
v["B2"] = out["GF_gate_tool_shift_contradicted"] < 0.5 * out["GF_gate_tool_haw"]
v["B3"] = out["GS_excess"] <= 0.98 * out["G_excess"]
v["B4"] = out["TS_excess_shift"] <= out["T_excess_shift"] - 0.02
v["B5"] = out["GS0_gate_tool_shift_contradicted"] < 0.5 * out["GS0_gate_tool_haw"]
v["B6"] = out["GS_excess"] < out["T_excess"]
v["B7"] = out["GF_excess"] <= 0.98 * out["G_excess"]
out["verdicts"] = {k: ("held" if x else "failed") for k, x in v.items()}
print(json.dumps(out, indent=1))
