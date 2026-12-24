"""Structure for all years; values only for 2023/2024."""
import json, os, sys, datetime, collections, csv
RAW = sys.argv[1]
d = os.path.join(RAW, "packagist"); fm = collections.Counter(); nlab = collections.Counter(); keys = collections.Counter(); wd = collections.Counter(); first = collections.Counter(); ex = None; topk = collections.Counter()
for fn in sorted(os.listdir(d)):
    j = json.load(open(os.path.join(d, fn))); yr = int(fn[:-5].rsplit("~", 1)[1]); topk[tuple(sorted(j.keys()))] += 1
    labs = j["labels"]; nlab[(yr, len(labs))] += 1; keys[(yr, tuple(j["values"].keys()) if isinstance(j["values"], dict) else type(j["values"]).__name__)] += 1
    for l in labs:
        fm[(len(l), l[4], l[7])] += 1; dd = datetime.date(int(l[0:4]), int(l[5:7]), int(l[8:10])); wd[(yr, dd.isoweekday())] += 1
    first[(yr, labs[0], labs[-1])] += 1
    if yr == 2024 and ex is None: ex = (fn, j)
print("packagist: top-level keys", dict(topk)); print(" label formats", dict(fm)); print(" labels per file by year", dict(sorted(nlab.items()))); print(" weekday of labels by year", dict(sorted(wd.items())))
print(" (first,last) label by year", dict(sorted(first.items()))); print(" value keys by year:", {k: v for k, v in sorted(keys.items(), key=str)}); print(" example 2024 file:", ex[0], json.dumps(ex[1])[:600])
pop = json.load(open(os.path.join(RAW, "packagist_meta", "popular.json"))); print(" popular.json keys:", list(pop.keys()), "packages listed:", len(pop["packages"]), "first entry keys:", list(pop["packages"][0].keys()), "first names:", [p["name"] for p in pop["packages"][:5]])
# zero / null values in 2024 files
z = collections.Counter()
for fn in sorted(os.listdir(d)):
    yr = int(fn[:-5].rsplit("~", 1)[1])
    if yr in (2023, 2024):
        j = json.load(open(os.path.join(d, fn))); v = next(iter(j["values"].values())); z[(yr, "zero")] += sum(x == 0 for x in v); z[(yr, "none")] += sum(x is None for x in v)
        if sum(x == 0 for x in v if x is not None) > 0: print("   has zeros:", fn, v)
print(" zero/none in 2023/2024 values:", dict(z))

# ghcn
d = os.path.join(RAW, "ghcn"); picked = json.load(open(os.path.join(RAW, "ghcn_meta", "picked.json"))); print("\nghcn: picked", len(picked), "north", sum(s["lat"] > 0 for s in picked), "south", sum(s["lat"] <= 0 for s in picked), "| files", len([f for f in os.listdir(d) if f.endswith('.csv')]))
csv.field_size_limit(10 ** 8); SEAS = range(32, 50); summ = {}
for fn in sorted(os.listdir(d)):
    el = collections.Counter(); days = collections.defaultdict(dict); qf = collections.Counter(); last = None
    with open(os.path.join(d, fn), newline="", encoding="utf-8-sig", errors="replace") as f:
        for r in csv.DictReader(f):
            t = r["DATE"]
            if not t.isdigit() or int(t) < 20230000: continue
            if r["ELEMENT"] in ("TAVG", "TMAX", "TMIN"):
                dd = datetime.date(int(t[0:4]), int(t[4:6]), int(t[6:8])); y, w, _ = dd.isocalendar(); last = dd if last is None or dd > last else last
                if r["Q_FLAG"]: qf[y] += 1; continue
                if w in SEAS: days[(y, w)][t] = days[(y, w)].get(t, set()) | {r["ELEMENT"]}
    st = {}
    for y in (2023, 2024, 2025, 2026):
        okw = 0; src = collections.Counter()
        for w in SEAS:
            n = 0
            for t, e in days.get((y, w), {}).items():
                if "TAVG" in e: n += 1; src["TAVG"] += 1
                elif "TMAX" in e and "TMIN" in e: n += 1; src["MM"] += 1
            okw += n >= 5
        st[y] = (okw, dict(src))
    summ[fn[:-4]] = (st, last, dict(qf))
for y in (2023, 2024, 2025, 2026):
    print(f" year {y}: stations complete (18 weeks with >=5 days): {sum(v[0][y][0] == 18 for v in summ.values())}; distribution of weeks ok: {sorted(collections.Counter(v[0][y][0] for v in summ.values()).items())}; stations mixing TAVG days and (TMAX+TMIN)/2 days among complete: {sum(v[0][y][0] == 18 and len(v[0][y][1]) == 2 for v in summ.values())}; only MM: {sum(v[0][y][0] == 18 and set(v[0][y][1]) == {'MM'} for v in summ.values())}")
lat = {s["id"]: s["lat"] for s in picked}
for y in (2023, 2024, 2025, 2026):
    c = [k for k, v in summ.items() if v[0][y][0] == 18]; print(f" year {y} complete stations: north {sum(lat[k] > 0 for k in c)} south {sum(lat[k] <= 0 for k in c)}; abs(lat)<23.5: {sum(abs(lat[k]) < 23.5 for k in c)}")
print(" last date with a temperature element, distribution by month:", sorted(collections.Counter(str(v[1])[:7] for v in summ.values()).items())[-8:])
c24 = sorted(k for k, v in summ.items() if v[0][2024][0] == 18); print(" 2024 complete:", [(k, lat[k]) for k in c24])
