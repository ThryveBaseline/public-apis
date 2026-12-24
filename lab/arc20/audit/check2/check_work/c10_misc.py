"""Check 10: (a) the software panel in the 2024 table: what the answers score (the description now tells arm K the list is of
December 2026); (b) weekdays of the dates in the two US files, all years (structure)."""
import csv, json, os, sys, datetime, collections
raw = sys.argv[1]; r = {x["panel"]: x for x in json.load(open("lab/arc20/dev2024/rules.json"))}["packagist"]; L = r["laws"]
up = [k for k in L if k not in ("persist", "seasonal") and L[k] > L["persist"]]
print(f"(a) packagist 2024: persist {L['persist']:+.2f}, seasonal {L['seasonal']:+.2f}, line {L['line']:+.2f}; shapes above persist: {len(up)} of 35; best {max(L, key=L.get)} {max(L.values()):+.2f}")
S = {}
for row in csv.DictReader(open("lab/arc20/dev2024/data/packagist__s2024.csv")): S.setdefault(row["id"], {})[int(row["x"])] = float(row["y"])
last = [v[17] for v in S.values()]; print(f"    2024: mean ratio in the last week {sum(last) / len(last):.3f}; packages above their five-week mean in the last week: {sum(x > 1 for x in last)} of {len(last)}; above their last known week: {sum(v[17] > v[4] for v in S.values())}")
for nm, p, col in (("flusight", "flusight/target-hospital-admissions.csv", "date"), ("covidhub", "covidhub/covid-hospital-admissions.csv", "target_end_date")):
    c = collections.Counter()
    with open(os.path.join(raw, p), newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            t = row[col]; c[datetime.date(int(t[:4]), int(t[5:7]), int(t[8:10])).isoweekday()] += 1
    print(f"(b) {nm}: ISO weekdays of the dates, all years: {dict(c)}")
for y in (2024, 2025, 2026):
    a = datetime.date.fromisocalendar(y, 32, 1); b = datetime.date.fromisocalendar(y, 49, 1); print(f"    {y}: ISO week 32 begins {a}, week 49 begins {b}; the US panels' text would say {a - datetime.timedelta(days=1)} and {b - datetime.timedelta(days=1)}")
