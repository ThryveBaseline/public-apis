"""Check 7: further witnesses, from 2024 and 2023 values and from structure only.
 (a) the share of SEASONAL's squared error beyond the window that one subject carries, 2024 (rules20 prints NAIVE's only)
 (b) software panel: what `prev` a package that was new in 2024 would carry into the NEXT season (a function of 2024 values only)
 (c) FIXED and the next shapes, unrounded
 (d) counts of negative or non-numeric values in the four log sources, by year (a count of invalid cells, no level)
 (e) weather 2024: station-weeks of the panel resting on 3 or 4 days"""
import csv, json, os, sys, math, datetime, collections
raw = sys.argv[1]; D = "lab/arc20/dev2024"
pool = json.load(open(D + "/pool.json")); rules = {r["panel"]: r for r in json.load(open(D + "/rules.json"))}
print("(a) largest one-subject share of squared error beyond the window, 2024: NAIVE | SEASONAL (subjects with prev)")
for c in pool["candidates"]:
    S = {}
    for r in csv.DictReader(open(f"{D}/data/{c['package']}__s2024.csv")):
        S.setdefault(r["id"], []).append((int(r["x"]), float(r["y"]), None if r["prev"] == "" else float(r["prev"])))
    pn, ps = [], []
    for k, v in sorted(S.items()):
        v.sort(); last = v[4][1]; has = all(p is not None for _, _, p in v)
        pn.append(sum((last - y) ** 2 for _, y, _ in v[5:])); ps.append(sum(((p if has else last) - y) ** 2 for _, y, p in v[5:]))
    big = max(range(len(ps)), key=lambda i: ps[i])
    print(f"   {c['package']:<14} NAIVE {max(pn) / sum(pn):.2f}   SEASONAL {max(ps) / sum(ps):.2f} ({sorted(S)[big]})   largest prev {max((p for v in S.values() for _, _, p in v if p is not None), default=float('nan')):.2f}  largest y {max(y for v in S.values() for _, y, _ in v):.2f}")
print("\n(b) software: packages whose 2023 season is all zero, and the course they would hand to the next season as `prev` (2024 values / 2024 five-week mean)")
d = os.path.join(raw, "packagist")
def season(name, year):
    j = json.load(open(os.path.join(d, name.replace("/", "~") + f"~{year}.json"))); out = {}
    for lab, v in zip(j["labels"], next(iter(j["values"].values()))):
        y, w, _ = datetime.date(int(lab[:4]), int(lab[5:7]), int(lab[8:10])).isocalendar()
        if y == year and 32 <= w <= 49: out[w] = float(v)
    return out
names = sorted({fn.rsplit("~", 1)[0].replace("~", "/") for fn in os.listdir(d) if fn.endswith(".json")})
print("   packages:", len(names), "; files per year:", dict(collections.Counter(fn[:-5].rsplit('~', 1)[1] for fn in os.listdir(d) if fn.endswith('.json'))))
growth = []
for n in names:
    a, b = season(n, 2023), season(n, 2024)
    if len(b) == 18 and sum(b[w] for w in range(32, 37)) > 0:
        mo = sum(b[w] for w in range(32, 37)) / 5; ratio = [b[w] / mo for w in range(32, 50)]; growth.append((max(ratio), n, len(a) == 18 and sum(a.values()) == 0))
        if len(a) == 18 and sum(a[w] for w in range(32, 37)) == 0:
            print(f"   {n}: 2023 five-week mean 0 -> not in the 2024 panel. 2024 five-week mean {mo:.0f} > 0 -> has_prev() is true for season 2025; its prev there would run from {min(ratio):.2f} to {max(ratio):.2f} (last week {ratio[-1]:.2f})")
    elif len(b) == 18:
        print(f"   {n}: 2024 five-week mean 0 -> no prev for 2025 (cut by NEEDPREV there)")
growth.sort(reverse=True); print("   the largest end-of-season ratios of 2024 among all packages (max of value / five-week mean):", [(round(g, 2), n) for g, n, _ in growth[:4]])
print("\n(c) single shapes, unrounded mean over the 20 panels:")
tab = sorted(((sum(r["laws"][k] for r in rules.values()) / len(rules), k) for k in next(iter(rules.values()))["laws"] if k not in ("persist", "seasonal")), reverse=True)
print("  ", [(k, round(m, 5)) for m, k in tab[:4]], "; first minus second", round(tab[0][0] - tab[1][0], 5), "; first minus third", round(tab[0][0] - tab[2][0], 5))
print("\n(d) log sources: cells that are negative or not a number, by year (count of invalid cells only)")
def rows(p):
    with open(p, newline="", encoding="utf-8-sig", errors="replace") as f: yield from csv.DictReader(f)
def numf(t):
    try: v = float(t)
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None
for nm, p, col, ycol, cond in (("covidhub", "covidhub/covid-hospital-admissions.csv", "value", "target_end_date", lambda r: r["state"] != "US"),
                               ("respicast_ili", "respicast_ili/latest-ILI_incidence.csv", "value", "year_week", lambda r: r["data_source"] == "ERVISS"),
                               ("respicast_ari", "respicast_ari/latest-ARI_incidence.csv", "value", "year_week", lambda r: r["data_source"] == "ERVISS"),
                               ("respicast_cov", "respicast_cov/latest-hospital_admissions.csv", "value", "year_week", lambda r: r["data_source"] == "ERVISS")):
    neg = collections.Counter(); nan = collections.Counter(); tot = collections.Counter()
    for r in rows(os.path.join(raw, p)):
        if cond(r):
            y = r[ycol][:4]; v = numf(r[col]); tot[y] += 1
            if v is None: nan[y] += 1
            elif v < 0: neg[y] += 1
    print(f"   {nm}: rows by year {dict(sorted(tot.items()))}; negative {dict(neg)}; not a number {dict(sorted(nan.items()))}")
