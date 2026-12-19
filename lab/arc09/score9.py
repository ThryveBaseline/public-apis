"""ARC-09 scoring of PREREG.md §6. Written before any supernet was trained beyond a smoke run.
python3 -s score9.py <eval9.json>"""
import json
import sys

import numpy as np

E = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)
SETS = ("ID", "NOVEL", "OUT", "TRI", "FAR")
SYSTEMS = (["TX", "TXO", "P64", "TEAM", "TEAMEAGER", "SEED", "SEEDEAGER"]
           + [f"{a}/{k}" for a in ("S", "SO") for k in ("plain", "loop", "tool", "both", "EAGER4", "LAZY4", "EAGER2",
                                                         "LAZY2", "ORACLE4")])


def key(sysname, s):
    if "/" in sysname:
        a, k = sysname.split("/"); return f"{a}_s{s}/{k}"
    return f"{sysname}_s{s}"


def get(sysname, st, k, s=None):
    return float(np.mean([E[key(sysname, sd)][st][k] for sd in (SEEDS if s is None else (s,))]))


def metrics(s=None):
    o = {}
    for n in SYSTEMS:
        d = {st: get(n, st, "excess", s) for st in SETS}
        d["ID_shift_after"] = get(n, "ID", "shift_after", s)
        d["NOVEL_after"] = 0.5 * (get(n, "NOVEL", "neg_after", s) + get(n, "NOVEL", "dbl_after", s))
        d["OUT_after"] = 0.5 * (get(n, "OUT", "negoff_after", s) + get(n, "OUT", "quad_after", s))
        d["TRI_after"] = get(n, "TRI", "tri_after", s)
        d["FAR_after"] = 0.5 * (get(n, "FAR", "sqr_after", s) + get(n, "FAR", "fib_after", s))
        d["combined4"] = float(np.mean([d[st] for st in ("ID", "NOVEL", "OUT", "FAR")]))
        o[n] = d
    return o


def verdicts(o):
    S, T = o["S/LAZY4"], o["TX"]
    v = {}
    v["H1"] = (S["combined4"] <= T["combined4"] - 0.15) and (S["OUT_after"] <= T["OUT_after"] - 1.0)
    v["H2"] = (S["OUT_after"] <= o["TXO"]["OUT_after"]) and (S["FAR_after"] <= o["TXO"]["FAR_after"])
    v["H3"] = S["combined4"] <= o["TEAM"]["combined4"] + 0.05
    v["H4"] = o["S/LAZY2"]["combined4"] <= o["SEED"]["combined4"] - 0.15
    v["H5"] = (o["S/tool"]["ID"] <= T["ID"] + 0.03) and (o["S/plain"]["ID"] <= o["P64"]["ID"] + 0.05)
    v["H6"] = o["S/LAZY2"]["combined4"] <= S["combined4"] + 0.01
    v["H7"] = o["SO/LAZY4"]["combined4"] < S["combined4"] - 0.01
    v["R1"] = o["TEAM"]["combined4"] <= o["TXO"]["combined4"] + 0.02
    v["R2"] = o["SEED"]["combined4"] >= T["combined4"] - 0.05
    return {k: ("held" if x else "failed") for k, x in v.items()}


out = {"metrics": metrics()}
out["verdicts"] = verdicts(out["metrics"])
out["per_seed_verdicts"] = {s: verdicts(metrics(s)) for s in SEEDS}
out["triggers"] = E["sets"]
print(json.dumps(out, indent=1))
