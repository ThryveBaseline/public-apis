"""ARC-10 scoring. python3 -s score10.py <eval10.json>
Metrics (excess NLL over the oracle; means over seeds 0-2 unless per seed): ID, NOVEL, OUT, TRI, FAR; NOVEL_after
(NEG and DBL), OUT_after (NEGOFF and QUAD), OUT_after_grown, OUT_after_pregrowth, TRI_after, FIB_after, SQR_after;
combined = mean of ID, NOVEL, OUT and FAR. Verdicts (PREREG.md §6) use the TEST group; REF is descriptive."""
import json
import sys

import numpy as np

SYSTEMS = ["LX0", "LXS", "P64", "TX", "TXO", "P256", "GP_FULL", "GP_RESET", "GP_SPEC", "GP_RESETL", "GSP_RESET",
           "TP_FULL", "TP_RESETR", "GP_HIND"]


def metrics(g, name, s):
    r = g[f"{name}_s{s}"]
    pick = lambda sn, ks, suf: float(np.mean([r[sn][f"{k}_{suf}"] for k in ks]))
    o = {sn: r[sn]["excess"] for sn in ("ID", "NOVEL", "OUT", "TRI", "FAR")}
    o["NOVEL_after"] = pick("NOVEL", ("neg", "dbl"), "after")
    o["OUT_after"] = pick("OUT", ("negoff", "quad"), "after")
    o["OUT_after_grown"] = pick("OUT", ("negoff", "quad"), "after_grown")
    o["OUT_after_pregrowth"] = pick("OUT", ("negoff", "quad"), "after_pregrowth")
    o["TRI_after"] = r["TRI"]["tri_after"]
    o["FIB_after"] = r["FAR"]["fib_after"]
    o["SQR_after"] = r["FAR"]["sqr_after"]
    o["combined"] = float(np.mean([o["ID"], o["NOVEL"], o["OUT"], o["FAR"]]))
    return o


def table(g, seeds):
    per = {n: [metrics(g, n, s) for s in seeds] for n in SYSTEMS}
    return {n: {k: float(np.mean([p[k] for p in v])) for k in v[0]} for n, v in per.items()}


def verdicts(m):
    v = {}
    v["H1"] = m["GP_RESET"]["OUT_after_grown"] <= 0.4 * m["GP_FULL"]["OUT_after_grown"]
    v["H2"] = m["GP_RESET"]["combined"] <= min(m["LXS"]["combined"], m["GP_FULL"]["combined"],
                                               m["TP_FULL"]["combined"]) - 0.03
    v["H3"] = m["GP_RESET"]["OUT_after"] <= 0.5 * m["TXO"]["OUT_after"]
    v["H4"] = (m["GP_RESET"]["FIB_after"] <= m["P64"]["FIB_after"] + 0.3
               and m["GP_RESET"]["FIB_after"] <= m["LX0"]["FIB_after"] - 1.5)
    v["H5"] = (m["GP_RESET"]["ID"] <= m["TP_FULL"]["ID"] - 0.015
               and m["GP_RESET"]["NOVEL_after"] <= m["TP_FULL"]["NOVEL_after"] - 0.1)
    v["H6"] = (m["TP_RESETR"]["combined"] >= m["TP_FULL"]["combined"] + 0.015
               and m["TP_RESETR"]["ID"] <= m["TP_FULL"]["ID"] - 0.01)
    v["H7"] = abs(m["GP_SPEC"]["combined"] - m["GP_RESET"]["combined"]) <= 0.015
    v["H8"] = m["GP_RESET"]["combined"] <= 0.5 * m["P256"]["combined"]
    return {k: "held" if x else "failed" for k, x in v.items()}


if __name__ == "__main__":
    E = json.load(open(sys.argv[1]))
    out = {"TEST": table(E["TEST"], (0, 1, 2)), "REF": table(E["REF"], (0, 1, 2))}
    out["verdicts"] = verdicts(out["TEST"])
    out["per_seed_verdicts"] = {str(s): verdicts(table(E["TEST"], (s,))) for s in (0, 1, 2)}
    out["REF_verdicts_descriptive"] = verdicts(out["REF"])
    out["sets"] = {g: E[g]["sets"] for g in ("TEST", "REF")}
    print(json.dumps(out, indent=1))
