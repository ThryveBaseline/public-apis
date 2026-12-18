"""ARC-02 scoring of PREREG §4 (F1-X1) from eval2.py's output. Written before that output existed.
python3 -s score2.py <eval2.json> [<e3.json>]"""
import json, sys
import numpy as np

R = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)


def ex(arm, st="ID", key="excess_nll", mode=None):
    return np.array([R[f"{arm}_s{s}" + (f"|{mode}" if mode else "")][st][key] for s in SEEDS])


P4, R4 = ex("P4").mean(), ex("R4").mean(); G = P4 - R4
f = lambda arm, mode=None: (P4 - ex(arm, mode=mode).mean()) / G   # noqa: E731
out = {"P4_ID": P4, "R4_ID": R4, "gain": G}
if len(sys.argv) > 2:   # re-evaluation must equal E3
    e3 = json.load(open(sys.argv[2]))
    out["max_abs_diff_vs_E3"] = max(abs(e3[f"{a}_s{s}"][st]["excess_nll"] - R[f"{a}_s{s}"][st]["excess_nll"])
                                    for a in ("P4", "R4") for s in SEEDS for st in ("ID", "LONG", "SPARSE"))
for arm in ("S4", "R40", "R21"):
    out[f"f({arm})"] = f(arm); out[f"{arm}_ID"] = ex(arm).mean()
    out[f"{arm}_ID_seeds"] = ex(arm).tolist()
    for st in ("LONG", "SPARSE"):
        out[f"{arm}_{st}"] = ex(arm, st).mean()
for mode in ("rec_cut", "rec_shuffled"):
    out[f"R4|{mode}_ID_seeds"] = ex("R4", mode=mode).tolist()
for mode in ("same@0", "same@2", "same@3"):
    out[f"S4|{mode}_ID"] = ex("S4", mode=mode).mean()
gaps = ("excess_gap1-2", "excess_gap3-4", "excess_gap5-8", "excess_gap9-inf")
for arm in ("P4", "R4", "S4", "R40", "R21"):
    out[f"{arm}_gaps"] = {g: float(ex(arm, key=g).mean()) for g in gaps}

v = {}
v["F1"] = out["f(S4)"] < 0.5
v["F1b"] = out["f(S4)"] < 0.2
v["F2"] = bool((ex("R4", mode="rec_cut") > P4).all())
v["F2b"] = ex("R4", mode="rec_shuffled").mean() > ex("R4", mode="rec_cut").mean()
v["F3a"] = out["f(R40)"] >= 0.9
v["F3b"] = out["f(R21)"] >= 0.5
v["F4"] = out["R4_gaps"]["excess_gap5-8"] - out["R40_gaps"]["excess_gap5-8"] >= 0.02
v["X1"] = not (out["S4|same@2_ID"] < out["S4_ID"] - 0.005)
out["verdicts"] = {k: ("held" if bool(x) else "failed") for k, x in v.items()}
print(json.dumps(out, indent=1, default=float))
