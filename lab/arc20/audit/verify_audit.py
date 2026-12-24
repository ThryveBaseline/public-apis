"""My own check of the code audit's findings 1, 2, 4, 6, 11a on 2024 and 2023 values and on structure. Prints no 2025 or 2026 value."""
import csv, datetime, json, os, sys
raw = sys.argv[1]; csv.field_size_limit(10 ** 8)
def rows(p, sep=","):
    with open(p, newline="", encoding="utf-8-sig", errors="replace") as f:
        yield from csv.DictReader(f, delimiter=sep)
def wk(t):
    d = datetime.date(int(t[0:4]), int(t[5:7]), int(t[8:10])); y, w, _ = d.isocalendar(); return y, w
# 1. packagist
d = os.path.join(raw, "packagist"); zero23 = []; n = 0
for fn in sorted(os.listdir(d)):
    if fn.endswith("~2023.json"):
        n += 1; j = json.load(open(os.path.join(d, fn))); v = next(iter(j["values"].values()))
        s = [x for lab, x in zip(j["labels"], v) if 32 <= wk(lab)[1] <= 49 and wk(lab)[0] == 2023]
        if not any(x for x in s):
            zero23.append(fn[:-10].replace("~", "/"))
print("1. packagist: files for 2023:", n, "; packages with no download in any season week of 2023:", zero23)
for name in zero23:
    p = os.path.join(d, name.replace("/", "~") + "~2024.json")
    if os.path.exists(p):
        j = json.load(open(p)); v = next(iter(j["values"].values())); s = [(wk(lab)[1], x) for lab, x in zip(j["labels"], v) if wk(lab)[0] == 2024 and 32 <= wk(lab)[1] <= 49]
        print("   ", name, "2024 weeks 32-36:", [x for w, x in s[:5]], "week 49:", s[-1])
# 2. rki_flu
p = os.path.join(raw, "rki_flu", "IfSG_Influenzafaelle.tsv"); allage = 0; zero = 0; seen = {}; lastlab = ""
for r in rows(p, "\t"):
    if r["Altersgruppe"] == "00+" and r["Region"] != "Deutschland":
        allage += 1; zero += (r["Fallzahl"].strip() in ("0", "0.0")); lastlab = max(lastlab, r["Meldewoche"])
        y, w = int(r["Meldewoche"][0:4]), int(r["Meldewoche"][6:8])
        if y in (2023, 2024) and 32 <= w <= 49:
            seen.setdefault((y, r["Region"]), set()).add(w)
print("2. rki_flu: all-age state rows", allage, "; rows with a count of 0:", zero, "; last week label in the file:", lastlab)
for y in (2023, 2024):
    inc = {s: sorted(set(range(32, 50)) - ws) for (yy, s), ws in seen.items() if yy == y and len(ws) < 18}
    print(f"   {y}: states with a season week without a row:", len(inc), {s: m for s, m in sorted(inc.items())})
p2 = os.path.join(raw, "rki_rsv", "IfSG_RSVfaelle.tsv"); z = 0; first = "9"
for r in rows(p2, "\t"):
    if r["Altersgruppe"] == "00+" and r["Region"] != "Deutschland":
        first = min(first, r["Meldewoche"]); y = int(r["Meldewoche"][0:4])
        if y <= 2024: z += (r["Fallzahl"].strip() in ("0", "0.0"))
print("   rki_rsv: first week label", first, "; rows with a count of 0 up to 2024:", z)
# 4. US national rows, 2024
us = {}
for r in rows(os.path.join(raw, "covidhub", "covid-hospital-admissions.csv")):
    if r["state"] == "US":
        y, w = wk(r["target_end_date"])
        if y == 2024 and 38 <= w <= 46: us[w] = r["value"]
print("4. covidhub, national row, 2024 weeks 38-46:", [us.get(w) for w in range(38, 47)])
us = {}; wd = set()
for r in rows(os.path.join(raw, "flusight", "target-hospital-admissions.csv")):
    d0 = datetime.date(int(r["date"][0:4]), int(r["date"][5:7]), int(r["date"][8:10])); wd.add(d0.isoweekday())
    if r["location"] == "US":
        y, w = wk(r["date"])
        if y == 2024 and 38 <= w <= 46: us[w] = r["value"]
print("   flusight, national row, 2024 weeks 38-46:", [us.get(w) for w in range(38, 47)], "; weekdays of the dates in the file (ISO, 6 = Saturday):", sorted(wd))
# 6. ghcn: days per station in week 47 of 2024 and other weeks
d = os.path.join(raw, "ghcn"); short = {}; st = 0
for fn in sorted(os.listdir(d)):
    if not fn.endswith(".csv"): continue
    days = {}
    for r in rows(os.path.join(d, fn)):
        t = r["DATE"]
        if r["ELEMENT"] in ("TAVG", "TMAX", "TMIN") and not r["Q_FLAG"] and t[:4] == "2024":
            days.setdefault(t, set()).add(r["ELEMENT"])
    per = {}
    for t, e in days.items():
        if "TAVG" in e or ("TMAX" in e and "TMIN" in e):
            y, w = datetime.date(int(t[0:4]), int(t[4:6]), int(t[6:8])).isocalendar()[:2]
            if y == 2024 and 32 <= w <= 49: per[w] = per.get(w, 0) + 1
    if per:
        st += 1
        for w in range(32, 50):
            if per.get(w, 0) < 5: short.setdefault(w, []).append(per.get(w, 0))
print("6. ghcn 2024: stations with any season value", st, "; stations under 5 days, by week:", {w: (len(v), sorted(set(v))) for w, v in sorted(short.items())})
# 11a. respicast locations
for f, fn in (("respicast_ili", "latest-ILI_incidence.csv"), ("respicast_ari", "latest-ARI_incidence.csv"), ("respicast_cov", "latest-hospital_admissions.csv")):
    loc = sorted({r["location"] for r in rows(os.path.join(raw, f, fn)) if r["data_source"] == "ERVISS"}); print("11a.", f, len(loc), "locations under the kept source:", loc)
