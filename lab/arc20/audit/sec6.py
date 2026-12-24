import json, sys
import numpy as np
a = json.load(open(sys.argv[1])); cl = [r["cluster"] for r in a]; names = [r["panel"] for r in a]
def boot(v, seed=20, B=4000):
    v = np.asarray(v, float); ns = sorted(set(cl)); idx = {n: [i for i, c in enumerate(cl) if c == n] for n in ns}; rng = np.random.default_rng(seed); m = []
    for _ in range(B):
        take = [i for n in rng.choice(ns, len(ns)) for i in idx[n]]; m.append(v[take].mean())
    return float(v.mean()), float(np.quantile(m, .025)), float(np.quantile(m, .975))
R = {k: np.array([r["adv"][k] for r in a]) for k in a[0]["adv"]}
print("| rule | mean | ahead : behind | median |"); 
for k in ("WINSEAS", "SEASONAL", "FIXED", "NAIVE", "DAMPEDP", "FORWARDslow", "LINE", "CRIT", "BEST", "BESTALL"):
    m, lo, hi = boot(R[k]); print(f"| {k} | {m:+.3f} [{lo:+.3f}, {hi:+.3f}] | {int((R[k] > 1e-6).sum())} : {int((R[k] < -1e-6).sum())} | {np.median(R[k]):+.3f} |")
d = R["SEASONAL"] - R["NAIVE"]; print("SEASONAL ahead by >0.10:", [(n, round(float(x), 2)) for n, x in zip(names, d) if x > 0.10]); print("NAIVE ahead by >0.10:", [(n, round(float(-x), 2)) for n, x in zip(names, d) if x < -0.10]); print("within:", [(n, round(float(x), 3)) for n, x in zip(names, d) if abs(x) <= 0.10])
print("WINSEAS took SEASONAL on:", [r["panel"] for r in a if r["took"]["WINSEAS"] == "SEASONAL"])
for x, y in (("FORWARDslow", "NAIVE"), ("BEST", "FORWARDslow"), ("BESTALL", "WINSEAS"), ("BESTALL", "NAIVE"), ("SEASONAL", "NAIVE"), ("WINSEAS", "NAIVE"), ("FIXED", "NAIVE"), ("BEST", "NAIVE")):
    m, lo, hi = boot(R[x] - R[y]); print(f"{x} minus {y}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] half-width {(hi - lo) / 2:.3f}")
K = {"ghcn", "cabi", "citibike_jc", "divvy", "baywheels", "bluebikes", "rki_flu", "rki_are", "respicast_ili", "respicast_ari", "rki_rsv"}
v = np.array([r["laws"]["seasonal" if r["panel"] in K else "persist"] for r in a]); m, lo, hi = boot(v - R["NAIVE"]); print(f"made-up reader: {v.mean():+.3f}; minus NAIVE {m:+.3f} [{lo:+.3f}, {hi:+.3f}]"); m, lo, hi = boot(v - R["WINSEAS"]); print(f"   minus WINSEAS {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
tab = sorted(((float(np.mean([r["laws"][k] for r in a])), k) for k in a[0]["laws"] if k not in ("persist", "seasonal")), reverse=True); print("shapes:", [(k, round(m, 3)) for m, k in tab[:4]], "; number of answers", len(a[0]["laws"]))
print("largest shares over 0.3:", [(r["panel"], round(r["largest_share"], 2)) for r in a if r["largest_share"] > 0.3])
