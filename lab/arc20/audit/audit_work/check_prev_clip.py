import csv, json, math, numpy as np
# 1. prev by hand for rki_are, Bayern (s002): 2023 and 2024 values printed by probe_text.py
v23 = [756, 535, 583, 704, 640, 846, 1124, 1624, 1564, 2052, 1843, 1897, 1423, 1913, 1879, 1948, 1970, 2309]; v24 = [823, 667, 842, 848, 758, 925, 1377, 1549, 1775, 2333, 2260, 2074, 1262, 1921, 1778, 1643, 1651, 1674]
rows = [r for r in csv.DictReader(open("lab/arc20/dev2024/data/rki_are__s2024.csv")) if r["id"] == "s002"]
shift = np.mean(v24[:5]) - np.mean(v23[:5]); print("rki_are s002: y equals Bayern 2024:", [float(r["y"]) for r in rows] == [float(x) for x in v24], "| prev equals Bayern 2023 + shift:", max(abs(float(r["prev"]) - (a + shift)) for r, a in zip(rows, v23)) < 1e-9, "| shift", shift)
# 2. SEASONAL with prev clipped at zero, 2024, same formula as rules20.seasonal; advantage against the saved SMOOTH
dev = {r["panel"]: r for r in json.load(open("lab/arc20/dev2024/rules.json"))}
for p in ("flusight", "covidhub", "respicast_cov", "rki_flu"):
    subj = {}
    for r in csv.DictReader(open(f"lab/arc20/dev2024/data/{p}__s2024.csv")):
        subj.setdefault(r["id"], []).append((float(r["x"]), float(r["y"]), None if r["prev"] == "" else float(r["prev"])))
    win = []; es = []; ec = []
    for k in sorted(subj):
        v = sorted(subj[k]); win += [y for _, y, _ in v[:5]]; last = v[4][1]; has = all(q is not None for _, _, q in v)
        for _, y, q in v[5:]:
            es.append(((q if has else last) - y) ** 2); ec.append(((max(q, 0.0) if has else last) - y) ** 2)
    sd = np.std(win); sm = dev[p]["smooth"]; a = math.log(sm / (math.sqrt(np.mean(es)) / sd)); b = math.log(sm / (math.sqrt(np.mean(ec)) / sd))
    print(f"{p}: SEASONAL as built {a:+.3f} (rules.json {dev[p]['adv']['SEASONAL']:+.3f}); with prev floored at 0: {b:+.3f}; NAIVE {dev[p]['adv']['NAIVE']:+.3f}")
