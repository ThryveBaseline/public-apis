"""ARC-18 post-hoc 1: a few counts from the saved fits (after the outcome; no fit is made).

    python3 -s -B read_ph1.py ../results/multi fresh/out
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import analyse18 as A

def main(reg, out):
    pool = json.load(open(os.path.join(reg, "pool.json")))
    rows = []
    for r in pool["candidates"]:
        d = json.load(open(os.path.join(reg, "real", r["result"]))); n = json.load(open(os.path.join(out, "real", r["result"])))
        new = {(c["mode"], c["seed"]): c["forms"] for c in n["cells"]}
        cells = []
        for c in d["cells"]:
            f = dict(c["forms"]); f.update({k: v for k, v in new[(c["mode"], c["seed"])].items() if k in ("GAMMC", "GAMMQ")}); cells.append(dict(c, forms=f))
        sp = [c for c in cells if c["mode"] == "spread"]
        rows.append((r["package"] + "/" + r["item"], int(d["inputs"]), A.adv(sp, "GAMM", "GAMMC", "rmse", A.CLASSIC_B), A.adv(sp, "GAMMC", "T18", "rmse", A.CLASSIC_B), A.adv(sp, "GAMM", "T18", "rmse", A.CLASSIC_B)))
    g = np.array([x[2] for x in rows])
    print(f"GAMMC over GAMM, spread cells, {len(g)} datasets: mean {g.mean():+.3f}, median {float(np.median(g)):+.4f}")
    for w in (0.005, 0.01, 0.02, 0.03):
        print(f"   within {w} either way: {int((np.abs(g) <= w).sum())} of {len(g)}")
    o = np.argsort(g)
    print("   the three lowest: " + "; ".join(f"{rows[i][0]} {g[i]:+.3f}" for i in o[:3]))
    print("   the three highest: " + "; ".join(f"{rows[i][0]} {g[i]:+.3f}" for i in o[-3:]))
    print(f"   without the lowest: {np.delete(g, o[0]).mean():+.4f}; without the two lowest: {np.delete(g, o[:2]).mean():+.4f}")
    t = [(x[0], x[3], x[4]) for x in rows if x[3] is not None]
    flip = [(n, round(b, 3), round(a, 3)) for n, a, b in t if (a > A.TIE) != (b > A.TIE) or (a < -A.TIE) != (b < -A.TIE)]
    print(f"T18 against GAMMC and against GAMM, {len(t)} datasets with a value: the side changes on {len(flip)}: " + "; ".join(f"{n} (against GAMM {b:+.3f}, against GAMMC {a:+.3f})" for n, b, a in flip))
    a = np.array([x[1] for x in t]); print(f"   T18 against GAMMC within 0.02 either way: {int((np.abs(a) <= 0.02).sum())} of {len(a)}; outside it, ahead {int((a > 0.02).sum())}, behind {int((a < -0.02).sum())}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
