"""ARC-03b scoring of PREREG Addendum B (H1-H6). Written before any ARC-03b model was trained.
python3 -s score3b.py <eval3b.json> <ARC-03 results/eval3.json>"""
import json, sys
import numpy as np

B = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); SEEDS = (0, 1, 2)


def m(src, arm, *path, st="ID"):
    vals = []
    for s in SEEDS:
        v = src[f"{arm}_s{s}"][st]
        for k in path:
            v = v[k]
        vals.append(v)
    return float(np.mean(vals))


out = {"R_ID_haw": m(A, "R", "excess_haw"), "P_ID_haw": m(A, "P", "excess_haw")}
for arm in ("W0", "W3"):
    for st in ("ID", "LONG", "SPARSE"):
        out[f"{arm}_{st}_haw"] = m(B, arm, "excess_haw", st=st); out[f"{arm}_{st}_static"] = m(B, arm, "excess_static", st=st)
    for k in ("gate_haw_t3plus", "gate_static_t3plus", "hard_links_kept_haw", "hard_links_kept_static"):
        out[f"{arm}_{k}"] = m(B, arm, k)
    out[f"{arm}_soft"] = m(B, arm, "excess"); out[f"{arm}_hard"] = m(B, arm, "hard", "excess")
    out[f"{arm}_shut_haw"] = m(B, arm, "force_shut", "excess_haw")
    out[f"{arm}_links_kept_mixture"] = 0.5 * (out[f"{arm}_hard_links_kept_haw"] + out[f"{arm}_hard_links_kept_static"])
v = {}
v["H1"] = out["W3_gate_static_t3plus"] < 0.2 and out["W3_gate_haw_t3plus"] > 0.5
v["H2"] = out["W3_ID_haw"] <= 1.05 * out["R_ID_haw"]
v["H3"] = out["W0_gate_haw_t3plus"] > out["W0_gate_static_t3plus"]
v["H4"] = out["W3_links_kept_mixture"] < 0.6 and out["W3_hard"] <= 1.01 * out["W3_soft"]
v["H5"] = out["W3_shut_haw"] - out["W3_ID_haw"] >= 0.1
v["H6"] = out["W0_ID_haw"] <= 1.05 * out["R_ID_haw"]
out["verdicts"] = {k: ("held" if x else "failed") for k, x in v.items()}
print(json.dumps(out, indent=1))
