"""ARC-20: build the panels of one season from the fetched public files.
  python3 -I -B build20.py <raw dir> <out dir> <year> [panel ...]
A season is the ISO weeks 32 to 49 of a year (some panels end earlier, see PANELS). For each panel: one row per subject and
week, id = the subject's number in the order of the subjects' names, x = week - 32, y = the value in the panel's unit (see
PANELS), and prev = the same subject's value in the same week one year before,
brought to this year's level by the subject's first five weeks alone (for the rival that repeats last year).  Only the year
asked for and the year before it are read out of the files.  Writes <out>/data/<panel>__s<year>.csv, <out>/pool.json and
<out>/build_report.txt."""
import csv
import datetime
import io
import json
import math
import os
import sys
import zipfile

W0, NWIN = 32, 5
csv.field_size_limit(10 ** 8)


def wk(d):
    y, w, _ = d.isocalendar(); return y, w


def day(t):
    return datetime.date(int(t[0:4]), int(t[5:7]), int(t[8:10]))


def num(t):
    try:
        v = float(t)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def rows(path, sep=","):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        yield from csv.DictReader(f, delimiter=sep)


def put(out, years, y, w, s, v, how="last"):
    """collect a value for (year, subject, week); how = last, or a list to be reduced later"""
    if y in years and v is not None:
        d = out.setdefault(y, {}).setdefault(s, {})
        if how == "list":
            d.setdefault(w, []).append(v)
        else:
            d[w] = v


def reduce(out, fn, least=1):
    return {y: {s: {w: fn(v) for w, v in d.items() if len(v) >= least} for s, d in ss.items()} for y, ss in out.items()}


def mean(v):
    return sum(v) / len(v)


def yw(t):
    """'2026-W32' -> (2026, 32)"""
    return int(t[0:4]), int(t[6:8])


# ---- adapters: each returns {year: {subject: {week: value}}} for the years asked ----
def a_flusight(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "flusight", "target-hospital-admissions.csv")):
        if r["location"] != "US":
            y, w = wk(day(r["date"])); put(out, years, y, w, r["location_name"], num(r["weekly_rate"]))
    return out


def a_covidhub(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "covidhub", "covid-hospital-admissions.csv")):
        if r["state"] != "US":
            y, w = wk(day(r["target_end_date"])); put(out, years, y, w, r["state"], num(r["value"]))
    return out


def a_rki_are(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "rki_are", "ARE-Konsultationsinzidenz.tsv"), "\t"):
        if r["Altersgruppe"] == "00+" and r["Bundesland"] != "Bundesweit":
            y, w = yw(r["Kalenderwoche"]); put(out, years, y, w, r["Bundesland"], num(r["ARE_Konsultationsinzidenz"]))
    return out


def a_rki_cases(folder, fn, absent_is_zero=False):
    def f(raw, years):
        out = {}; regions = set(); labels = []
        for r in rows(os.path.join(raw, folder, fn), "\t"):
            if r["Altersgruppe"] == "00+" and r["Region"] != "Deutschland":
                y, w = yw(r["Meldewoche"]); regions.add(r["Region"]); labels.append((y, w)); put(out, years, y, w, r["Region"], num(r["Inzidenz"]))
        if absent_is_zero:  # this file writes no row for a week without a case: inside the span of the file, no row is a zero
            first, last = min(labels), max(labels)
            for y in years:
                for s in sorted(regions):
                    d = out.setdefault(y, {}).setdefault(s, {})
                    for w in range(W0, 50):
                        if first <= (y, w) <= last:
                            d.setdefault(w, 0.0)
        return out
    return f


def a_rki_covid7(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "rki_covid7", "COVID-19-Faelle_7-Tage-Inzidenz_Bundeslaender.csv")):
        if r["Altersgruppe"] == "00+":
            d = day(r["Meldedatum"])
            if d.isoweekday() == 7:  # the seven-day figure on a Sunday is that ISO week's figure
                y, w = wk(d); put(out, years, y, w, "state " + r["Bundesland_id"], num(r["Inzidenz_7-Tage"]))
    return out


def a_rki_amelag(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "rki_amelag", "amelag_einzelstandorte.tsv"), "\t"):
        if r["typ"] == "SARS-CoV-2":
            v = num(r["viruslast"])
            if v is not None and v > 0:
                y, w = wk(day(r["datum"])); put(out, years, y, w, r["standort"], math.log10(v), "list")
    return reduce(out, mean)


def a_respicast(folder, fn):
    def f(raw, years):
        out = {}
        for r in rows(os.path.join(raw, folder, fn)):
            if r["data_source"] == "ERVISS":
                y, w = yw(r["year_week"]); put(out, years, y, w, r["location"], num(r["value"]))
        return out
    return f


def a_fx(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "fx", "daily.csv")):
        y, w = wk(day(r["Date"])); put(out, years, y, w, r["Country"], num(r["Exchange rate"]), "list")
    return reduce(out, mean, 3)


def a_blood(raw, years):
    out = {}
    for r in rows(os.path.join(raw, "my_blood", "donations_state.csv")):
        if r["state"] != "Malaysia":
            y, w = wk(day(r["date"])); put(out, years, y, w, r["state"], num(r["daily"]), "list")
    return reduce(out, sum, 7)


def a_jobs(fn, subject, column, total=False):
    def f(raw, years):
        out = {}
        for r in rows(os.path.join(raw, "jobs", fn)):
            if not total or r["variable"] == "total postings":
                y, w = wk(day(r["date"])); put(out, years, y, w, r[subject], num(r[column]), "list")
        return reduce(out, mean, 3)
    return f


def a_jobs_country(raw, years):
    out = {}; d = os.path.join(raw, "jobs_country")
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".csv"):
            for r in rows(os.path.join(d, fn)):
                if r["variable"] == "total postings":
                    y, w = wk(day(r["date"])); put(out, years, y, w, r["jobcountry"], num(r["indeed_job_postings_index_NSA"]), "list")
    return reduce(out, mean, 3)


def a_packagist(raw, years):
    out = {}; d = os.path.join(raw, "packagist")
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".json") and int(fn[:-5].rsplit("~", 1)[1]) in years:
            j = json.load(open(os.path.join(d, fn))); name = fn[:-5].rsplit("~", 1)[0].replace("~", "/")
            for lab, v in zip(j["labels"], next(iter(j["values"].values()))):
                y, w = wk(day(lab)); put(out, years, y, w, name, num(v))
    return out


def a_ghcn(raw, years):
    out = {}; d = os.path.join(raw, "ghcn"); lo, hi = min(years) * 10000, (max(years) + 1) * 10000
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".csv"):
            continue
        days = {}
        for r in rows(os.path.join(d, fn)):
            t = r["DATE"]
            if r["ELEMENT"] in ("TAVG", "TMAX", "TMIN") and not r["Q_FLAG"] and t.isdigit() and lo <= int(t) < hi:
                v = num(r["DATA_VALUE"])
                if v is not None:
                    days.setdefault(t, {})[r["ELEMENT"]] = v / 10.0
        for t, e in days.items():
            v = e["TAVG"] if "TAVG" in e else (0.5 * (e["TMAX"] + e["TMIN"]) if "TMAX" in e and "TMIN" in e else None)
            y, w = wk(datetime.date(int(t[0:4]), int(t[4:6]), int(t[6:8]))); put(out, years, y, w, fn[:-4], v, "list")
    return reduce(out, mean, 3)


def a_bikes(folder):
    def f(raw, years):
        out = {}; d = os.path.join(raw, folder)
        def count(fh, where):
            rd = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig", errors="replace"))
            tc = next((c for c in ("started_at", "starttime", "start_time") if c in rd.fieldnames), None)
            sc = next((c for c in ("start_station_name", "start station name") if c in rd.fieldnames), None)
            if tc is None or sc is None:
                raise ValueError(f"{where}: columns {rd.fieldnames[:8]}")
            for r in rd:
                s = r[sc]
                if s:
                    y, w = wk(day(r[tc]))
                    if y in years:
                        dd = out.setdefault(y, {}).setdefault(s.strip(), {}); dd[w] = dd.get(w, 0) + 1
        for fn in sorted(os.listdir(d)):  # a month is a zip of one or more csv files, or (one month of one system) a bare csv
            if not fn[0:4].isdigit() or int(fn[0:4]) not in years:
                continue
            if fn.endswith(".csv"):
                with open(os.path.join(d, fn), "rb") as fh:
                    count(fh, f"{folder}/{fn}")
            elif fn.endswith(".zip"):
                with zipfile.ZipFile(os.path.join(d, fn)) as z:
                    for m in z.namelist():
                        if m.lower().endswith(".csv") and "__macosx" not in m.lower():
                            with z.open(m) as fh:
                                count(fh, f"{folder}/{fn}/{m}")
        return out
    return f


# name: (cluster, adapter, unit, last week, keep the K largest by the first five weeks or None, what a subject is, what the outcome is)
# unit: raw = the source's own unit; log = log10(1 + value), for counts and incidences that have no common scale across the
# subjects; index = a ratio to the subject's own mean over the first five weeks.
RATIO = ", as a ratio to the subject's own mean over the first five weeks"
LOG1 = "the base-10 logarithm of one plus "
USWHO = "a US state, the District of Columbia or a US territory"
PANELS = {
    "flusight": ("resp-US", a_flusight, "raw", 49, None, USWHO, "weekly hospital admissions with influenza per 100,000 people"),
    "covidhub": ("resp-US", a_covidhub, "log", 49, None, USWHO, LOG1 + "the weekly count of hospital admissions with COVID-19"),
    "rki_are": ("resp-DE", a_rki_are, "raw", 49, None, "a German federal state", "weekly consultations for acute respiratory illness per 100,000 people"),
    "rki_flu": ("resp-DE", a_rki_cases("rki_flu", "IfSG_Influenzafaelle.tsv", True), "raw", 49, None, "a German federal state", "weekly notified influenza cases per 100,000 people"),
    "rki_rsv": ("resp-DE", a_rki_cases("rki_rsv", "IfSG_RSVfaelle.tsv"), "raw", 49, None, "a German federal state", "weekly notified cases of respiratory syncytial virus infection per 100,000 people"),
    "rki_covid7": ("resp-DE", a_rki_covid7, "raw", 49, None, "a German federal state", "weekly notified COVID-19 cases per 100,000 people"),
    "rki_amelag": ("resp-DE", a_rki_amelag, "raw", 49, None, "a wastewater treatment plant in Germany", "the weekly mean (often of one or two samples) of the base-10 logarithm of the SARS-CoV-2 viral load measured in its wastewater"),
    "respicast_ili": ("resp-EU", a_respicast("respicast_ili", "latest-ILI_incidence.csv"), "log", 49, None, "a European country", LOG1 + "the weekly incidence of influenza-like illness in primary care"),
    "respicast_ari": ("resp-EU", a_respicast("respicast_ari", "latest-ARI_incidence.csv"), "log", 49, None, "a European country", LOG1 + "the weekly incidence of acute respiratory infection in primary care"),
    "respicast_cov": ("resp-EU", a_respicast("respicast_cov", "latest-hospital_admissions.csv"), "log", 49, None, "a European country", LOG1 + "the weekly count of hospital admissions with COVID-19"),
    "fx": ("fx", a_fx, "index", 49, None, "a currency", "its weekly mean exchange rate against the US dollar" + RATIO),
    "my_blood": ("blood", a_blood, "index", 43, None, "a state of Malaysia", "the weekly number of blood donations" + RATIO),
    "packagist": ("software", a_packagist, "index", 49, None, "a widely used open-source software package of one language's package registry", "its mean daily downloads in the week" + RATIO),
    "ghcn": ("weather", a_ghcn, "raw", 49, None, "a weather station of a world-wide climate network", "the weekly mean air temperature in degrees Celsius"),
    "cabi": ("bikes", a_bikes("cabi"), "index", 47, 60, "a docking station of the bike-share system of the Washington DC area", "the weekly number of rides started there" + RATIO),
    "citibike_jc": ("bikes", a_bikes("citibike_jc"), "index", 47, 60, "a docking station of the bike-share system of Jersey City and Hoboken", "the weekly number of rides started there" + RATIO),
    "divvy": ("bikes", a_bikes("divvy"), "index", 47, 60, "a docking station of the bike-share system of Chicago", "the weekly number of rides started there" + RATIO),
    "baywheels": ("bikes", a_bikes("baywheels"), "index", 47, 60, "a docking station of the bike-share system of the San Francisco Bay area", "the weekly number of rides started there" + RATIO),
    "bluebikes": ("bikes", a_bikes("bluebikes"), "index", 47, 60, "a docking station of the bike-share system of the Boston area", "the weekly number of rides started there" + RATIO),
    "jobs_state": ("jobs", a_jobs("state_job_postings_us.csv", "state", "indeed_job_postings_index"), "index", 49, None, "a US state", "the weekly mean of a job site's seasonally adjusted index of open job postings" + RATIO),
    "jobs_sector": ("jobs", a_jobs("job_postings_by_sector_US.csv", "display_name", "indeed_job_postings_index", True), "index", 49, None, "an occupational sector in the United States", "the weekly mean of a job site's seasonally adjusted index of open job postings" + RATIO),
    "jobs_country": ("jobs", a_jobs_country, "index", 49, None, "a country", "the weekly mean of a job site's index of open job postings, not seasonally adjusted" + RATIO),
}
MINSUBJ = 8
# A panel left out of one season, and panels whose values of the year before are not used in one season, each with the reason.
VOLUNTARY = "hospitals' reporting to the source system was voluntary from May to October 2024, and the national totals break within those weeks"
LEFTOUT = {("flusight", 2024): VOLUNTARY, ("covidhub", 2024): VOLUNTARY}
NOPREV = {("flusight", 2025): "the year before is 2024: " + VOLUNTARY, ("covidhub", 2025): "the year before is 2024: " + VOLUNTARY,
          ("rki_rsv", 2024): "the year before is 2023, and the source file begins in week 31 of 2023, when notification began"}
# The list of packages is the registry's list of December 2026. A package is kept only if it was already downloaded in the season of
# 2023 (complete, with a positive mean over weeks 32 to 36), so that the panel has the same members in every season and no package
# enters with its first year as "last year's course"; and only if the season one year before is complete with a positive mean.
NEEDPREV = {"packagist"}; SINCE = {"packagist": 2023}
NONNEG = {"flusight", "covidhub", "rki_are", "rki_flu", "rki_rsv", "rki_covid7", "respicast_ili", "respicast_ari", "respicast_cov"}  # last year's course, shifted, is not let below zero


def panel(name, raw, year):
    cluster, adapter, unit, w1, top, who, what = PANELS[name]; weeks = list(range(W0, w1 + 1))
    info = {"name": name, "cluster": cluster, "unit": unit, "weeks": [W0, w1], "who": who, "what": what, "subjects": 0, "with_prev": 0}
    if (name, year) in LEFTOUT:
        return dict(info, note="left out of this season by rule: " + LEFTOUT[(name, year)]), []
    got = adapter(raw, {year, year - 1} | ({SINCE[name]} if name in SINCE else set()))
    if unit == "log":
        got = {y: {s: {w: math.log10(1.0 + v) for w, v in d.items() if v >= 0} for s, d in ss.items()} for y, ss in got.items()}
    cur, old = got.get(year, {}), got.get(year - 1, {}); full = sorted(s for s, d in cur.items() if all(w in d for w in weeks)); note = [f"subjects with any value {len(cur)}", f"complete in every week {len(full)}"]
    win = {s: mean([cur[s][w] for w in weeks[:NWIN]]) for s in full}

    def cut(test, why):
        nonlocal full
        drop = [s for s in full if not test(s)]; full = [s for s in full if test(s)]
        if drop:
            note.append(f"dropped {len(drop)} {why}")

    def has_prev(s):
        o = old.get(s, {})
        return (name, year) not in NOPREV and all(w in o for w in weeks) and (unit != "index" or mean([o[w] for w in weeks[:NWIN]]) > 0)
    if unit == "index":
        cut(lambda s: win[s] > 0, "with a first-five-week mean of zero or less")
    cut(lambda s: max(cur[s][w] for w in weeks) > min(cur[s][w] for w in weeks), "whose outcome never changes (the harness cannot use them)")
    if name in SINCE:
        base = got.get(SINCE[name], {})
        cut(lambda s: all(w in base.get(s, {}) for w in weeks) and mean([base[s][w] for w in weeks[:NWIN]]) > 0, f"not downloaded in weeks {W0} to {W0 + NWIN - 1} of {SINCE[name]}, or without a complete season then")
    if name in NEEDPREV:
        cut(has_prev, "without a complete season one year before, or with a mean of zero over its first five weeks")
    if top is not None and len(full) > top:
        full = sorted(sorted(full, key=lambda s: (-win[s], s))[:top]); note.append(f"kept the {top} largest by the first five weeks")
    if (name, year) in NOPREV:
        note.append("values of the year before not used: " + NOPREV[(name, year)])
    out = []; nprev = 0; code = {s: f"s{i + 1:03d}" for i, s in enumerate(full)}  # subjects are written by number, in the order of their names
    for s in full:
        o = old.get(s, {}); has = has_prev(s); mo = mean([o[w] for w in weeks[:NWIN]]) if has else None
        nprev += has
        for w in weeks:
            y = cur[s][w] / win[s] if unit == "index" else cur[s][w]
            p = "" if not has else (o[w] / mo if unit == "index" else o[w] + (win[s] - mo))
            if p != "" and name in NONNEG:
                p = max(0.0, p)
            out.append((code[s], w - W0, y, p))
    if name == "ghcn" and full:  # where the stations lie, from the station list alone
        lat = {t["id"]: t["lat"] for t in json.load(open(os.path.join(raw, "ghcn_meta", "picked.json")))}; north = sum(lat[s] > 0 for s in full)
        info["who"] = who + f" ({north} of the {len(full)} lie in the northern hemisphere and {len(full) - north} in the southern)"
    note.append(f"subjects written {len(full)}, of which with last year's values {nprev}")
    return dict(info, subjects=len(full), with_prev=nprev, note="; ".join(note)), out


if __name__ == "__main__":
    raw, out, year = sys.argv[1], sys.argv[2], int(sys.argv[3]); names = sys.argv[4:] or list(PANELS)
    if out == "-":  # counts only: how many subjects each panel would have; writes nothing and prints no value
        for name in names:
            info, rws = panel(name, raw, year); del rws
            print(f"{name}: {info['note']}" + ("" if info["subjects"] >= MINSUBJ or (name, year) in LEFTOUT else f"; WOULD BE LEFT OUT, fewer than {MINSUBJ} subjects"))
        sys.exit(0)
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    cands = []; rep = []
    for i, name in enumerate(names):
        info, rws = panel(name, raw, year)
        if (name, year) in LEFTOUT:
            rep.append(f"{name}: LEFT OUT BY RULE ({info['note']})"); continue
        if info["subjects"] < MINSUBJ:
            rep.append(f"{name}: LEFT OUT, fewer than {MINSUBJ} subjects ({info['note']})"); continue
        item = f"s{year}"
        with open(os.path.join(out, "data", f"{name}__{item}.csv"), "w", newline="") as f:
            wr = csv.writer(f, lineterminator="\n"); wr.writerow(["id", "x", "y", "prev"])  # plain line ends, so that the file in the repository is the file that was hashed
            for s, x, y, p in rws:
                wr.writerow([s, x, repr(float(y)), "" if p == "" else repr(float(p))])
        cands.append(dict(info, package=name, item=item, id="id", x="x", y="y", order=len(cands) + 1, result=f"{name}__{item}.json"))
        rep.append(f"{name}: {info['note']}; weeks {info['weeks'][0]} to {info['weeks'][1]}; unit {info['unit']}")
    json.dump({"season": year, "candidates": cands}, open(os.path.join(out, "pool.json"), "w"), indent=1)
    open(os.path.join(out, "build_report.txt"), "w").write("\n".join(rep) + "\n"); print("\n".join(rep))
