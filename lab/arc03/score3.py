"""ARC-03 scoring of PREREG §4 (G1-G7) from eval3.py's output. Written before that output existed.
python3 -s score3.py <eval3.json>"""
import json, sys
import numpy as np

R = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)


def m(arm, *path, st="ID"):
    vals = []
    for s in SEEDS:
        v = R[f"{arm}_s{s}"][st]
        for k in path:
            v = v[k]
        vals.append(v)
    return float(np.mean(vals))


out = {}
for arm in ("P", "R", "G0", "G3"):
    for st in ("ID", "LONG", "SPARSE"):
        out[f"{arm}_{st}_haw"] = m(arm, "excess_haw", st=st); out[f"{arm}_{st}_static"] = m(arm, "excess_static", st=st)
for arm in ("G0", "G3"):
    for k in ("gate_haw_t3plus", "gate_static_t3plus", "hard_links_kept_haw", "hard_links_kept_static"):
        out[f"{arm}_{k}"] = m(arm, k)
    out[f"{arm}_soft"] = m(arm, "excess"); out[f"{arm}_hard"] = m(arm, "hard", "excess")
    out[f"{arm}_shut_haw"] = m(arm, "force_shut", "excess_haw"); out[f"{arm}_open_haw"] = m(arm, "force_open", "excess_haw")
    out[f"{arm}_gate_by_gap"] = {g: m(arm, "gate_haw_by_gap", g) for g in R[f"{arm}_s0"]["ID"]["gate_haw_by_gap"]}
links = lambda a: 0.5 * (out[f"{a}_hard_links_kept_haw"] + out[f"{a}_hard_links_kept_static"])  # noqa: E731
v = {}
v["G1"] = out["G3_gate_static_t3plus"] < 0.2 and out["G3_gate_haw_t3plus"] > 0.5
v["G1b"] = out["G0_gate_static_t3plus"] < 0.2 and out["G0_gate_haw_t3plus"] > 0.5
v["G2"] = out["G3_ID_haw"] <= 1.05 * out["R_ID_haw"]
v["G3"] = out["G3_ID_haw"] <= 0.9 * out["P_ID_haw"]
v["G4"] = out["G3_hard"] <= 1.01 * out["G3_soft"]
v["G5"] = links("G3") < 0.6
v["G6"] = out["G3_gate_by_gap"]["1-2"] - out["G3_gate_by_gap"]["9-1000000"] >= 0.1
v["G7"] = out["G3_shut_haw"] - out["G3_ID_haw"] >= 0.1
out["G3_links_kept_mixture"] = links("G3"); out["G0_links_kept_mixture"] = links("G0")
out["verdicts"] = {k: ("held" if x else "failed") for k, x in v.items()}
print(json.dumps(out, indent=1))
