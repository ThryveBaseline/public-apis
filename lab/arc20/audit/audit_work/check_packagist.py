"""packagist, 2024 and 2023 values only."""
import json, os, sys, csv, math
import numpy as np
RAW, D = sys.argv[1], sys.argv[2]; d = os.path.join(RAW, "packagist")
names = sorted({fn[:-5].rsplit("~", 1)[0] for fn in os.listdir(d)}); print("packages fetched:", len(names))
v = {}
for n in names:
    for y in (2023, 2024):
        j = json.load(open(os.path.join(d, f"{n}~{y}.json"))); v[(n, y)] = next(iter(j["values"].values()))
kept = [n for n in names if np.mean(v[(n, 2024)][:5]) > 0]; print("kept 2024:", len(kept), "| s052 is", kept[51])
for n in names:
    a = v[(n, 2024)]; m = np.mean(a[:5])
    if m <= 0 or max(a) / m > 1.6 or min(a) / m < 0.6 or sum(x == 0 for x in v[(n, 2023)]):
        print(f"  {n}: 2024 weekly values {a}; 2023 {v[(n, 2023)]}")
pop = json.load(open(os.path.join(RAW, "packagist_meta", "popular.json")))["packages"]; rank = {p["name"]: i + 1 for i, p in enumerate(pop)}
for n in ("symfony/polyfill-php84", "symfony/polyfill-php85"): print("  rank in the popular list fetched 2026-12-24:", n, rank.get(n.replace("~", "/")))
# effect on the 2024 rules: recompute NAIVE and SEASONAL advantage inputs with and without s052 from the dev panel file (same formulas as rules20.seasonal)
subj = {}
for r in csv.DictReader(open(os.path.join(D, "data", "packagist__s2024.csv"), newline="")):
    subj.setdefault(r["id"], []).append((float(r["x"]), float(r["y"]), None if r["prev"] == "" else float(r["prev"])))
def rm(drop):
    win = []; es = []; en = []
    for k in sorted(subj):
        if k in drop: continue
        s = sorted(subj[k]); win += [y for _, y, _ in s[:5]]; last = s[4][1]; has = all(p is not None for _, _, p in s)
        for _, y, p in s[5:]:
            es.append(((p if has else last) - y) ** 2); en.append((last - y) ** 2)
    sd = np.std(win); return math.sqrt(np.mean(es)) / sd, math.sqrt(np.mean(en)) / sd, sd
print("  packagist 2024, SEASONAL rmse, NAIVE rmse, window sd: all subjects", rm(()), "| without s052", rm(("s052",)))
print("  s052 file rows:", [(x, round(y, 3), p) for x, y, p in sorted(subj["s052"])])
