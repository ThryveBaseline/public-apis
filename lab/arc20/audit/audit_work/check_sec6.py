import json, sys, os, itertools
import numpy as np
sys.path.insert(0, os.path.join("lab", "arc20"))
import rules20 as RU
rows = json.load(open(sys.argv[1])); cl = [r["cluster"] for r in rows]; names = [r["panel"] for r in rows]
A = lambda k: np.array([r["adv"][k] for r in rows])
print("panels", len(rows), "clusters", len(set(cl)), "| laws per panel:", sorted({len(r["laws"]) for r in rows}), "| panels lacking a shape:", [r["panel"] for r in rows if len(r["laws"]) != 37])
d = A("SEASONAL") - A("NAIVE"); print("SEASONAL - NAIVE > 0.10:", int((d > 0.10).sum()), [n for n, x in zip(names, d) if x > 0.10], "| < -0.10:", int((d < -0.10).sum()), "| within:", int((abs(d) <= 0.10).sum()), [(n, round(float(x), 3)) for n, x in zip(names, d) if abs(x) <= 0.12])
print("WINSEAS took SEASONAL on:", [r["panel"] for r in rows if r["took"]["WINSEAS"] == "SEASONAL"])
for a, b in (("FORWARDslow", "NAIVE"), ("BEST", "FORWARDslow"), ("BESTALL", "WINSEAS"), ("WINSEAS", "NAIVE"), ("SEASONAL", "NAIVE")):
    m, lo, hi = RU.cluster_boot(A(a) - A(b), cl); print(f"{a} - {b}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] half-width {(hi - lo) / 2:.3f}")
bikes = ["cabi", "citibike_jc", "divvy", "baywheels", "bluebikes"]
for lab, flu in (("flusight,rki_flu,respicast_ili", ["flusight", "rki_flu", "respicast_ili"]), ("+rki_are,respicast_ari", ["flusight", "rki_flu", "respicast_ili", "rki_are", "respicast_ari"]), ("flusight,rki_flu", ["flusight", "rki_flu"]), ("flusight,rki_flu,respicast_ili,respicast_ari", ["flusight", "rki_flu", "respicast_ili", "respicast_ari"])):
    sea = set(["ghcn", "rki_rsv"] + bikes + flu); v = np.array([r["adv"]["SEASONAL"] if r["panel"] in sea else r["adv"]["NAIVE"] for r in rows]); print(f"made-up reader, seasonal on weather, bikes, RSV and {lab}: {v.mean():+.3f}")
tab = sorted(((float(np.mean([r["laws"][k] for r in rows])), k) for k in rows[0]["laws"]), reverse=True); print("answers by mean:", [(k, round(m, 3)) for m, k in tab[:6]])
# window fit numbers for WINSEAS
for r in rows: print(f"  {r['panel']:<14} window_fit seasonal {r['window_fit']['seasonal']:.3f} level {r['window_fit']['level']:.3f} took {r['took']['WINSEAS']:<8} with_prev {r['checks']['with_prev']}/{r['checks']['subjects_file']}  SEAS {r['adv']['SEASONAL']:+.2f} NAIVE {r['adv']['NAIVE']:+.2f} smooth {r['smooth']:.3f} N {r['N']} held {r['held_out']}")
