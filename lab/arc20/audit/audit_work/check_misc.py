import csv, hashlib, os, sys, collections, datetime, json
RAW = sys.argv[1]
# 1. hashes
last = {}; codes = collections.Counter(); times = []
for l in open("lab/arc20/FETCH.tsv"):
    p = l.rstrip("\n").split("\t")
    if len(p) >= 6:
        codes[p[1]] += 1; times.append(p[4])
        if p[1] == "200": last[p[0]] = p
    else: codes["other:" + (p[1] if len(p) > 1 else p[0])] += 1
print("FETCH.tsv: status counts", dict(codes), "| time range", min(times), max(times), "| files with a 200 line", len(last))
bad = []; missing = []; n = 0
for f, p in sorted(last.items()):
    path = os.path.join(RAW, f)
    if not os.path.exists(path): missing.append(f); continue
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    n += 1
    if h.hexdigest() != p[3] or str(os.path.getsize(path)) != p[2]: bad.append(f)
print("hash checked", n, "mismatch", bad, "missing", missing)
have = set()
for d in os.listdir(RAW):
    if os.path.isdir(os.path.join(RAW, d)):
        for fn in os.listdir(os.path.join(RAW, d)): have.add(d + "/" + fn)
print("raw files not in the log with status 200:", sorted(have - set(last))[:10])
# 2. ghcn: which 2024 week is missing for the stations with 17 of 18 weeks (2024 only)
d = os.path.join(RAW, "ghcn"); miss = collections.Counter(); detail = {}
for fn in sorted(os.listdir(d)):
    days = collections.defaultdict(dict)
    with open(os.path.join(d, fn), newline="", encoding="utf-8-sig", errors="replace") as f:
        for r in csv.DictReader(f):
            t = r["DATE"]
            if t.isdigit() and 20240000 <= int(t) < 20250000 and r["ELEMENT"] in ("TAVG", "TMAX", "TMIN") and not r["Q_FLAG"]:
                dd = datetime.date(int(t[0:4]), int(t[4:6]), int(t[6:8])); y, w, _ = dd.isocalendar()
                if y == 2024 and 32 <= w <= 49: days[w].setdefault(t, set()).add(r["ELEMENT"])
    okd = {w: sum(("TAVG" in e) or ("TMAX" in e and "TMIN" in e) for e in days[w].values()) for w in range(32, 50)}
    bad = [w for w in range(32, 50) if okd[w] < 5]
    if len(bad) == 1: miss[bad[0]] += 1; detail[fn[:-4]] = okd[bad[0]]
print("ghcn 2024: stations missing exactly one week, by week:", dict(miss), "| days present in that week:", collections.Counter(detail.values()))
# 3. negative prev for non-negative outcomes in dev2024
for p in ("flusight", "covidhub", "rki_are", "rki_flu", "rki_rsv", "rki_covid7", "respicast_ili", "respicast_ari", "respicast_cov"):
    rows = list(csv.DictReader(open(f"lab/arc20/dev2024/data/{p}__s2024.csv"))); pv = [float(r["prev"]) for r in rows if r["prev"] != "" and float(r["x"]) >= 5]
    print(f"  {p}: prev values beyond the window {len(pv)}, of which below zero {sum(v < 0 for v in pv)}")
