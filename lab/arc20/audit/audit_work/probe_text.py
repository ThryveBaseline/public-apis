"""Audit probe. Structure and counts for all years; VALUES ONLY for ISO years 2023 and 2024 (guarded by ok_year)."""
import csv, datetime, os, sys, collections, math
RAW = sys.argv[1]; which = sys.argv[2:]
csv.field_size_limit(10 ** 8)
def rows(path, sep=","):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        yield from csv.DictReader(f, delimiter=sep)
def day(t): return datetime.date(int(t[0:4]), int(t[5:7]), int(t[8:10]))
def ok_year(y): return y in (2023, 2024)
def num(t):
    try: v = float(t)
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None
SEAS = range(32, 50)

def flusight():
    print("\n=== flusight"); wd = collections.Counter(); keyc = collections.Counter(); locs = set(); dmin = dmax = None; vals = {}; nonnum = collections.Counter()
    for r in rows(os.path.join(RAW, "flusight", "target-hospital-admissions.csv")):
        d = day(r["date"]); y, w, dow = d.isocalendar(); wd[(d.year, dow)] += 1; locs.add((r["location"], r["location_name"])); dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax
        keyc[(y, w, r["location_name"])] += 1
        if num(r["weekly_rate"]) is None: nonnum[y] += 1
        if ok_year(y): vals[(y, w, r["location"])] = (r["value"], r["weekly_rate"], r["date"])
    print("date range", dmin, dmax, "| weekday counts by calendar year:", sorted(wd.items())); print("locations", len(locs), sorted(locs)[:6], "...", sorted(locs)[-6:])
    print("keys with more than one row:", sum(v > 1 for v in keyc.values()), "of", len(keyc), "| rows whose weekly_rate is not a number, by iso year:", dict(nonnum))
    for y in (2023, 2024, 2025, 2026): print("  year", y, "season weeks present per location (min, max):", (lambda c: (min(c.values()), max(c.values())) if c else None)(collections.Counter(k[2] for k in keyc if k[0] == y and k[1] in SEAS)), "locations", len({k[2] for k in keyc if k[0] == y and k[1] in SEAS}))
    for loc in ("US", "06", "56"):
        for y in (2023, 2024):
            print(f"  loc {loc} {y}: " + " ".join(f"w{w}:{vals.get((y, w, loc), ('-', '-', ''))[0]}/{vals.get((y, w, loc), ('-', '-', ''))[1]}" for w in range(30, 50)))
    print("  date of 2024 w32 row for 06:", vals.get((2024, 32, "06")))
    miss = sorted({k[2] for k in keyc if k[0] == 2024}) ; print("  2024 locations incomplete:", [ (l, [w for w in SEAS if (2024, w, l) not in keyc]) for l in miss if any((2024, w, l) not in keyc for w in SEAS)])
    # which 2024 rows are non numeric
    bad = collections.Counter()
    for r in rows(os.path.join(RAW, "flusight", "target-hospital-admissions.csv")):
        d = day(r["date"]); y, w, _ = d.isocalendar()
        if y == 2024 and w in SEAS and num(r["weekly_rate"]) is None: bad[(r["location_name"], r["weekly_rate"], r["value"])] += 1
    print("  2024 season rows with non-numeric rate:", dict(bad))

def covidhub():
    print("\n=== covidhub"); wd = collections.Counter(); keyc = collections.Counter(); locs = set(); dmin = dmax = None; vals = {}; nonnum = collections.Counter()
    for r in rows(os.path.join(RAW, "covidhub", "covid-hospital-admissions.csv")):
        d = day(r["target_end_date"]); y, w, dow = d.isocalendar(); wd[(d.year, dow)] += 1; locs.add((r["state"], r["location"])); dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax
        keyc[(y, w, r["state"])] += 1
        if num(r["value"]) is None: nonnum[(y, r["value"])] += 1 if ok_year(y) else 0
        if ok_year(y): vals[(y, w, r["state"])] = r["value"]
    print("date range", dmin, dmax, "| weekday counts by calendar year:", sorted(wd.items())); print("locations", len(locs), sorted(locs)[:5], "...", sorted(locs)[-5:])
    print("keys with more than one row:", sum(v > 1 for v in keyc.values()), "of", len(keyc), "| non numeric (2023/24 only):", dict(nonnum))
    for y in (2023, 2024, 2025, 2026): print("  year", y, "season weeks present per state (min, max):", (lambda c: (min(c.values()), max(c.values())) if c else None)(collections.Counter(k[2] for k in keyc if k[0] == y and k[1] in SEAS)), "states", len({k[2] for k in keyc if k[0] == y and k[1] in SEAS}))
    for loc in ("US", "CA", "WY"):
        for y in (2023, 2024):
            print(f"  {loc} {y}: " + " ".join(f"w{w}:{vals.get((y, w, loc), '-')}" for w in range(30, 50)))
    st = sorted({k[2] for k in keyc if k[0] == 2024}); print("  2024 states incomplete:", [(l, [w for w in SEAS if (2024, w, l) not in vals or num(vals[(2024, w, l)]) is None]) for l in st if any((2024, w, l) not in vals or num(vals[(2024, w, l)]) is None for w in SEAS)])

def rki_are():
    print("\n=== rki_are"); keyc = collections.Counter(); ags = collections.Counter(); bl = set(); fm = collections.Counter(); vals = {}
    for r in rows(os.path.join(RAW, "rki_are", "ARE-Konsultationsinzidenz.tsv"), "\t"):
        t = r["Kalenderwoche"]; fm[(len(t), t[4:6])] += 1; y, w = int(t[0:4]), int(t[6:8]); ags[r["Altersgruppe"]] += 1; bl.add(r["Bundesland"]); keyc[(y, w, r["Bundesland"], r["Altersgruppe"])] += 1
        if ok_year(y) and r["Altersgruppe"] == "00+": vals[(y, w, r["Bundesland"])] = r["ARE_Konsultationsinzidenz"]
    print("week label formats (len, chars 4:6):", dict(fm), "| age groups:", dict(ags)); print("Bundesland values:", sorted(bl)); print("duplicate keys:", sum(v > 1 for v in keyc.values()))
    for y in (2023, 2024, 2025, 2026): print("  year", y, "00+ season weeks per state (min,max):", (lambda c: (min(c.values()), max(c.values())) if c else None)(collections.Counter(k[2] for k in keyc if k[0] == y and k[1] in SEAS and k[3] == "00+" and k[2] != "Bundesweit")))
    for b in ("Bayern", "Bremen", "Bundesweit"):
        for y in (2023, 2024): print(f"  {b} {y}: " + " ".join(f"{vals.get((y, w, b), '-')}" for w in SEAS))

def rki_cases(folder, fn):
    print("\n=== " + folder); keyc = collections.Counter(); ags = collections.Counter(); reg = set(); fm = collections.Counter(); vals = {}; zero = collections.Counter(); nrow = collections.Counter()
    for r in rows(os.path.join(RAW, folder, fn), "\t"):
        t = r["Meldewoche"]; fm[(len(t), t[4:6])] += 1; y, w = int(t[0:4]), int(t[6:8]); ags[r["Altersgruppe"]] += 1; reg.add((r["Region"], r["Region_Id"])); keyc[(y, w, r["Region"], r["Altersgruppe"])] += 1
        if r["Altersgruppe"] == "00+":
            nrow[y] += 1; zero[y] += (num(r["Fallzahl"]) == 0)
            if ok_year(y): vals[(y, w, r["Region"])] = (r["Fallzahl"], r["Inzidenz"])
    print("week label formats:", dict(fm), "| age groups:", dict(ags)); print("regions:", sorted(reg)); print("duplicate keys:", sum(v > 1 for v in keyc.values()))
    print("  rows (00+) by year, 2024 and earlier only:", {y: n for y, n in sorted(nrow.items()) if y <= 2024}, "| of which Fallzahl == 0:", {y: n for y, n in sorted(zero.items()) if y <= 2024}, "| any row with Fallzahl == 0 in the whole file:", any(zero.values()))
    for y in (2023, 2024, 2025, 2026):
        c = collections.Counter(k[2] for k in keyc if k[0] == y and k[1] in SEAS and k[3] == "00+" and k[2] != "Deutschland"); print("  year", y, "regions with any season row:", len(c), "complete (18 weeks):", sum(v == 18 for v in c.values()), *(("| count of regions by number of weeks present:", sorted(collections.Counter(c.values()).items())) if y <= 2024 else ()))
    for y in (2023, 2024):
        inc = sorted({k[2] for k in keyc if k[0] == y and k[3] == "00+" and k[2] != "Deutschland"})
        for b in inc:
            mw = [w for w in SEAS if (y, w, b) not in vals]
            if mw: print(f"  {y} {b}: weeks without a row {mw}; neighbours' Fallzahl: " + " ".join(f"w{w}:{vals.get((y, w, b), ('.', '.'))[0]}" for w in SEAS))
    for b in ("Bayern",):
        for y in (2023, 2024): print(f"  {b} {y} Fallzahl/Inzidenz: " + " ".join(f"{vals.get((y, w, b), ('-', '-'))[0]}/{vals.get((y, w, b), ('-', '-'))[1]}" for w in SEAS))

def rki_covid7():
    print("\n=== rki_covid7"); ags = collections.Counter(); ids = collections.Counter(); keyc = collections.Counter(); dmin = dmax = None; vals = {}; sun = collections.Counter()
    for r in rows(os.path.join(RAW, "rki_covid7", "COVID-19-Faelle_7-Tage-Inzidenz_Bundeslaender.csv")):
        d = day(r["Meldedatum"]); ags[r["Altersgruppe"]] += 1; ids[r["Bundesland_id"]] += 1; dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax
        y, w, dow = d.isocalendar()
        if r["Altersgruppe"] == "00+":
            keyc[(d, r["Bundesland_id"])] += 1
            if dow == 7: sun[y] += 1
            if ok_year(y) and w in (32, 33) and r["Bundesland_id"] in ("09",): vals[(d, r["Bundesland_id"])] = (r["Faelle_neu"], r["Faelle_7-Tage"], r["Inzidenz_7-Tage"], r["Bevoelkerung"])
    print("date range", dmin, dmax, "| age groups", dict(ags), "| ids", sorted(ids)); print("dup (date,id) at 00+:", sum(v > 1 for v in keyc.values()), "| sunday rows by iso year", dict(sorted(sun.items())))
    for k in sorted(vals): print("  ", k[0], k[0].isoweekday(), k[1], "neu/7T/inz/bev", vals[k])

def amelag():
    print("\n=== rki_amelag"); typ = collections.Counter(); nper = collections.Counter(); sites = collections.defaultdict(set); dmin = dmax = None; ex = []; bg = collections.Counter(); neg = collections.Counter(); lw = collections.Counter()
    for r in rows(os.path.join(RAW, "rki_amelag", "amelag_einzelstandorte.tsv"), "\t"):
        typ[r["typ"]] += 1
        if r["typ"] == "SARS-CoV-2":
            d = day(r["datum"]); y, w, dow = d.isocalendar(); dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax; v = num(r["viruslast"])
            if v is not None and v > 0:
                nper[(y, w, r["standort"])] += 1; sites[y].add(r["standort"])
            else: neg[(y, "NA" if v is None else "<=0")] += 1
            bg[(y, r["unter_bg"])] += 1; lw[(y, r["laborwechsel"])] += 1
            if y == 2024 and w == 32 and len(ex) < 6: ex.append((r["standort"], r["datum"], r["viruslast"], r["viruslast_normalisiert"], r["einwohner"], r["unter_bg"]))
    print("typ:", dict(typ)); print("date range", dmin, dmax); print("examples 2024 w32:", ex)
    print("2024 and earlier only: rows without a positive viruslast by (year, kind):", {k: v for k, v in sorted(neg.items()) if k[0] <= 2024}); print("unter_bg by year:", {k: v for k, v in sorted(bg.items()) if k[0] <= 2024}); print("laborwechsel by year:", {k: v for k, v in sorted(lw.items()) if k[0] <= 2024})
    for y in (2023, 2024, 2025, 2026):
        c = collections.Counter(k[2] for k in nper if k[0] == y and k[1] in SEAS); print("  year", y, "sites any:", len(c), "complete:", sum(v == 18 for v in c.values()), "| samples per site-week distribution:", sorted(collections.Counter(v for k, v in nper.items() if k[0] == y and k[1] in SEAS).items()))

def respicast(folder, fn):
    print("\n=== " + folder); tg = collections.Counter(); ds = collections.Counter(); keyc = collections.Counter(); fm = collections.Counter(); vals = {}; locs = collections.defaultdict(set); td = collections.Counter()
    for r in rows(os.path.join(RAW, folder, fn)):
        t = r["year_week"]; fm[(len(t), t[4:6])] += 1; y, w = int(t[0:4]), int(t[6:8]); tg[r["target"]] += 1; ds[r["data_source"]] += 1; keyc[(y, w, r["location"], r["data_source"])] += 1; locs[r["data_source"]].add(r["location"])
        d = day(r["truth_date"]); td[(d.isoweekday(), d.isocalendar()[1] - w if d.isocalendar()[0] == y else 99)] += 1
        if ok_year(y) and r["data_source"] == "ERVISS": vals[(y, w, r["location"])] = r["value"]
    print("targets", dict(tg), "| sources", dict(ds), "| label formats", dict(fm)); print("truth_date (weekday, iso week minus label week):", dict(td)); print("dup keys:", sum(v > 1 for v in keyc.values()), "| locations by source:", {k: sorted(v) for k, v in locs.items()})
    for y in (2023, 2024, 2025, 2026):
        c = collections.Counter(k[2] for k in keyc if k[0] == y and k[1] in SEAS and k[3] == "ERVISS"); print("  year", y, "ERVISS locations any:", len(c), "complete:", sum(v == 18 for v in c.values()), "weeks-present distribution:", sorted(collections.Counter(c.values()).items()))
    ll = sorted({k[2] for k in vals if k[0] == 2024})
    for b in ll[:40]:
        print(f"  2024 {b}: " + " ".join(f"{vals.get((2024, w, b), '-')}" for w in SEAS))

def fx():
    print("\n=== fx"); c = collections.Counter(); dup = collections.Counter(); dmin = dmax = None; vals = collections.defaultdict(list); nn = collections.Counter(); wkd = collections.Counter()
    for r in rows(os.path.join(RAW, "fx", "daily.csv")):
        d = day(r["Date"]); y, w, dow = d.isocalendar(); dup[(d, r["Country"])] += 1; dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax
        if y >= 2023:
            c[(r["Country"], y)] += 1; nn[(y, num(r["Exchange rate"]) is None)] += 1; wkd[dow] += 1
            if ok_year(y) and w in SEAS: vals[(r["Country"], y)].append(num(r["Exchange rate"]))
    print("date range", dmin, dmax, "dups:", sum(v > 1 for v in dup.values()), "| numeric? by year:", dict(sorted(nn.items())), "| weekdays (2023+):", dict(sorted(wkd.items())))
    cs = sorted({k[0] for k in c}); print("countries with rows 2023+:", len(cs))
    for k in cs:
        v24 = [x for x in vals.get((k, 2024), []) if x is not None]
        print(f"  {k:<22} rows by year {[c.get((k, y), 0) for y in (2023, 2024, 2025, 2026)]}  2024 season: n {len(v24)} min {min(v24) if v24 else None} max {max(v24) if v24 else None}")

def blood():
    print("\n=== my_blood"); dup = collections.Counter(); dmin = dmax = None; st = collections.Counter(); wk = collections.Counter(); ex = []
    for r in rows(os.path.join(RAW, "my_blood", "donations_state.csv")):
        d = day(r["date"]); y, w, dow = d.isocalendar(); dup[(d, r["state"])] += 1; dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax; st[r["state"]] += 1
        if y >= 2023 and r["state"] != "Malaysia" and num(r["daily"]) is not None: wk[(y, w, r["state"])] += 1
        if d == datetime.date(2024, 8, 5): ex.append((r["state"], r["daily"], r["blood_a"], r["blood_b"], r["blood_o"], r["blood_ab"], r["location_centre"], r["location_mobile"]))
    print("date range", dmin, dmax, "dups:", sum(v > 1 for v in dup.values()), "states:", dict(st)); print("2024-08-05 rows (state, daily, a, b, o, ab, centre, mobile):", ex)
    for y in (2023, 2024, 2025, 2026):
        print("  year", y, "days per state-week distribution in weeks 32..49:", sorted(collections.Counter(v for k, v in wk.items() if k[0] == y and k[1] in SEAS).items()), "| last week with 7 days:", max([k[1] for k, v in wk.items() if k[0] == y and v == 7] or [0]), "| last week with any:", max([k[1] for k in wk if k[0] == y] or [0]))

def jobs():
    print("\n=== jobs")
    for fn, subj, col in (("state_job_postings_us.csv", "state", "indeed_job_postings_index"), ("job_postings_by_sector_US.csv", "display_name", "indeed_job_postings_index")):
        dup = collections.Counter(); var = collections.Counter(); dmin = dmax = None; ss = set(); wk = collections.Counter(); ex = []; jc = collections.Counter()
        for r in rows(os.path.join(RAW, "jobs", fn)):
            d = day(r["date"]); y, w, dow = d.isocalendar(); var[r.get("variable")] += 1; jc[r.get("jobcountry")] += 1; dup[(d, r[subj], r.get("variable"))] += 1; dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax; ss.add(r[subj])
            if y >= 2023 and (r.get("variable") in (None, "total postings")) and num(r[col]) is not None: wk[(y, w, r[subj])] += 1
            if d == datetime.date(2024, 8, 5) and len(ex) < 4: ex.append(dict(r))
        print(fn, "date range", dmin, dmax, "| variable:", dict(var), "| jobcountry:", dict(jc), "| dups:", sum(v > 1 for v in dup.values()), "| subjects:", len(ss), sorted(ss)[:8]); print("   examples 2024-08-05:", ex)
        for y in (2023, 2024, 2025, 2026): print("   year", y, "days per subject-week in season:", sorted(collections.Counter(v for k, v in wk.items() if k[0] == y and k[1] in SEAS).items()))
    d0 = os.path.join(RAW, "jobs_country")
    for fn in sorted(os.listdir(d0)):
        dup = collections.Counter(); var = collections.Counter(); jc = collections.Counter(); dmin = dmax = None; wk = collections.Counter(); ex = []
        for r in rows(os.path.join(d0, fn)):
            d = day(r["date"]); y, w, dow = d.isocalendar(); var[r["variable"]] += 1; jc[r["jobcountry"]] += 1; dup[(d, r["jobcountry"], r["variable"])] += 1; dmin = d if dmin is None or d < dmin else dmin; dmax = d if dmax is None or d > dmax else dmax
            if y >= 2023 and r["variable"] == "total postings" and num(r["indeed_job_postings_index_NSA"]) is not None: wk[(y, w)] += 1
            if d == datetime.date(2024, 8, 5): ex.append((r["variable"], r["indeed_job_postings_index_SA"], r["indeed_job_postings_index_NSA"]))
        print(fn, dmin, dmax, dict(var), dict(jc), "dups", sum(v > 1 for v in dup.values()), "ex 2024-08-05", ex, "| days/week in season by year:", {y: sorted(collections.Counter(v for k, v in wk.items() if k[0] == y and k[1] in SEAS).items()) for y in (2023, 2024, 2025, 2026)})

F = {"flusight": flusight, "covidhub": covidhub, "rki_are": rki_are, "rki_flu": lambda: rki_cases("rki_flu", "IfSG_Influenzafaelle.tsv"), "rki_rsv": lambda: rki_cases("rki_rsv", "IfSG_RSVfaelle.tsv"), "rki_covid7": rki_covid7, "amelag": amelag,
     "respicast_ili": lambda: respicast("respicast_ili", "latest-ILI_incidence.csv"), "respicast_ari": lambda: respicast("respicast_ari", "latest-ARI_incidence.csv"), "respicast_cov": lambda: respicast("respicast_cov", "latest-hospital_admissions.csv"), "fx": fx, "blood": blood, "jobs": jobs}
for w in which or list(F): F[w]()
