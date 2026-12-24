"""Bike files. All years: zip members, header, the PATTERN of the first timestamp (digits masked). 2023/2024 only: counts and witnesses."""
import csv, io, os, sys, zipfile, re, datetime, collections
RAW = sys.argv[1]; systems = sys.argv[2:] or ["citibike_jc", "cabi", "bluebikes", "baywheels", "divvy"]
def members(path):
    if path.endswith(".csv"):
        yield os.path.basename(path), open(path, "rb")
    else:
        z = zipfile.ZipFile(path)
        for m in z.namelist():
            yield m, (z.open(m) if m.lower().endswith(".csv") and "__macosx" not in m.lower() else None)
for sysname in systems:
    d = os.path.join(RAW, sysname); print("\n===", sysname)
    cnt = {2023: collections.defaultdict(collections.Counter), 2024: collections.defaultdict(collections.Counter)}; ids = {}; dupid = collections.Counter(); offmonth = collections.Counter(); nostation = collections.Counter(); tot = collections.Counter(); rawnames = collections.defaultdict(set)
    for fn in sorted(os.listdir(d)):
        yr = int(fn[0:4]); mo = int(fn[4:6])
        for m, fh in members(os.path.join(d, fn)):
            if fh is None:
                print(f"  {fn}: member skipped: {m}"); continue
            rd = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig", errors="replace")); hdr = rd.fieldnames
            tc = next((c for c in ("started_at", "starttime", "start_time") if c in hdr), None); sc = next((c for c in ("start_station_name", "start station name") if c in hdr), None)
            first = next(rd, None); pat = re.sub(r"\d", "d", first[tc]) if first and tc else None
            print(f"  {fn}: {m}: time col {tc}, station col {sc}, first timestamp pattern {pat!r}, n cols {len(hdr)}" + ("" if yr > 2023 or mo > 8 else f" cols {hdr}"))
            if yr not in (2023, 2024): continue
            for r in ([first] if first else []):
                pass
            def handle(r):
                t = r[tc]; dd = datetime.date(int(t[0:4]), int(t[5:7]), int(t[8:10])); y, w, _ = dd.isocalendar(); tot[(yr, mo)] += 1
                if dd.month != mo or dd.year != yr: offmonth[(fn, dd.year, dd.month)] += 1
                s = r[sc]
                if not s: nostation[(yr, mo)] += 1; return
                if s != s.strip(): rawnames[s.strip()].add(s)
                if y == yr: cnt[yr][s.strip()][w] += 1
                rid = r.get("ride_id")
                if rid and yr == 2024 and 32 <= w <= 47:
                    if rid in ids: dupid[(ids[rid], fn)] += 1
                    else: ids[rid] = fn
            if first: handle(first)
            for r in rd: handle(r)
    print("  rides by (year, month file):", dict(sorted(tot.items()))); print("  rides without a start station name:", dict(sorted(nostation.items()))); print("  rides whose start date lies outside the file's month:", dict(offmonth)); print("  duplicate ride_id within 2024 weeks 32-47 (first file, second file):", dict(dupid)); print("  names differing only by outer blanks:", len(rawnames))
    weeks = list(range(32, 48))
    for yr in (2024,):
        c = cnt[yr]; full = [s for s in c if all(w in c[s] for w in weeks)]; win5 = [s for s in c if all(w in c[s] for w in weeks[:5])]
        m5 = {s: sum(c[s][w] for w in weeks[:5]) / 5 for s in win5}; top_known = sorted(win5, key=lambda s: (-m5[s], s))[:60]; kept = sorted(full, key=lambda s: (-m5[s], s))[:60]
        lost = [s for s in top_known if s not in kept]
        print(f"  {yr}: stations any {len(c)}, with the five known weeks {len(win5)}, complete in all 16 weeks {len(full)}; of the 60 largest by the five known weeks, NOT kept because a later week has no ride: {len(lost)}")
        for s in lost: print(f"     lost: rank {top_known.index(s) + 1}, mean of known weeks {m5[s]:.1f}, weekly rides w32..w47: {[c[s].get(w, 0) for w in weeks]}")
        # how low do kept stations go in later weeks
        mins = sorted((min(c[s][w] for w in weeks[5:]) / m5[s], s) for s in kept)[:3]; print("     kept stations with the lowest later week as a ratio to the known mean:", [(round(a, 3), [c[s][w] for w in weeks]) for a, s in mins])
        # weekly totals of kept stations
        print("     total rides of the kept 60 by week:", [sum(c[s][w] for s in kept) for w in weeks])
        p = cnt[yr - 1]; print("     kept stations with a complete previous year:", sum(all(w in p.get(s, {}) for w in weeks) for s in kept))
