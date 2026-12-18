"""ARC-06 scoring of PREREG.md §6 (D1-D6). Written before any ARC-06 model was trained.
python3 -s score6.py <eval6.json>"""
import json
import sys

import numpy as np

E = json.load(open(sys.argv[1])); SEEDS = (0, 1, 2)
ARMS = ("TS", "TX", "TXR", "TXO", "TXRO")


def get(arm, st, key, sub=None, s=None):
    vals = []
    for sd in (SEEDS if s is None else (s,)):
        r = E[f"{arm}_s{sd}"][st]
        r = r[sub] if sub else r
        vals.append(r[key])
    return float(np.mean(vals))


def pair(arm, st, a, b, suffix, sub=None, s=None):
    return 0.5 * (get(arm, st, a + suffix, sub, s) + get(arm, st, b + suffix, sub, s))


def metrics(s=None):
    out = {}
    for arm in ARMS:
        for st in ("ID", "NOVEL", "OUT", "TRI"):
            out[f"{arm}_{st}_excess"] = get(arm, st, "excess", s=s)
        out[f"{arm}_ID_shift_after"] = get(arm, "ID", "shift_after", s=s)
        out[f"{arm}_NOVEL_after"] = pair(arm, "NOVEL", "neg", "dbl", "_after", s=s)
        out[f"{arm}_OUT_before"] = pair(arm, "OUT", "negoff", "quad", "_before", s=s)
        out[f"{arm}_OUT_after"] = pair(arm, "OUT", "negoff", "quad", "_after", s=s)
        for c in ("c1", "c2", "c3p"):
            out[f"{arm}_OUT_after_{c}"] = pair(arm, "OUT", "negoff", "quad", "_after_" + c, s=s)
        out[f"{arm}_TRI_after"] = get(arm, "TRI", "tri_after", s=s)
        out[f"{arm}_combined"] = np.mean([out[f"{arm}_{st}_excess"] for st in ("ID", "NOVEL", "OUT")])
    for k in (3, 2):
        sub = f"rule{k}"
        for st in ("ID", "NOVEL", "OUT"):
            out[f"TX+{sub}_{st}_excess"] = get("TX", st, "excess", sub, s)
        out[f"TX+{sub}_OUT_after"] = pair("TX", "OUT", "negoff", "quad", "_after", sub, s)
        out[f"TX+{sub}_NOVEL_after"] = pair("TX", "NOVEL", "neg", "dbl", "_after", sub, s)
        out[f"TX+{sub}_combined"] = np.mean([out[f"TX+{sub}_{st}_excess"] for st in ("ID", "NOVEL", "OUT")])
    return out


def verdicts(o):
    v = {}
    v["D1"] = o["TXRO_OUT_after"] <= 0.75 * o["TX_OUT_after"]
    v["D2"] = o["TXRO_OUT_after_c3p"] <= o["TS_OUT_after_c3p"] + 0.3
    v["D3"] = o["TXR_OUT_after"] >= 0.9 * o["TX_OUT_after"]
    g_ro = o["TX_OUT_after"] - o["TXRO_OUT_after"]; g_o = o["TX_OUT_after"] - o["TXO_OUT_after"]
    v["D4"] = (g_ro > 0.1) and (g_o >= 0.5 * g_ro)
    v["D5"] = (o["TXRO_ID_excess"] <= o["TX_ID_excess"] + 0.02) and (o["TXRO_NOVEL_after"] <= o["TX_NOVEL_after"] + 0.10)
    v["D6"] = o["TXRO_combined"] < o["TX+rule3_combined"]
    return {k: ("held" if x else "failed") for k, x in v.items()}


out = metrics()
out["verdicts"] = verdicts(out)
out["per_seed_verdicts"] = {s: verdicts(metrics(s)) for s in SEEDS}
print(json.dumps(out, indent=1))
