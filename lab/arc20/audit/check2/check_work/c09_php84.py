"""Check 9 (2024 values only, plus a labelled HYPOTHETICAL): how much one package's `prev` could weigh in the software panel of the
season after 2024. Its `prev` there is its 2024 course / its 2024 five-week mean, which is known from 2024 values alone."""
import csv, json, os, sys, datetime
raw = sys.argv[1]; j = json.load(open(os.path.join(raw, "packagist", "symfony~polyfill-php84~2024.json"))); b = {}
for lab, v in zip(j["labels"], next(iter(j["values"].values()))):
    y, w, _ = datetime.date(int(lab[:4]), int(lab[5:7]), int(lab[8:10])).isocalendar()
    if y == 2024 and 32 <= w <= 49: b[w] = float(v)
mo = sum(b[w] for w in range(32, 37)) / 5; r = [b[w] / mo for w in range(32, 50)]
print("the `prev` this package would carry in season 2025 (2024 values / 2024 five-week mean), weeks 32-49:", [round(x, 2) for x in r])
S = {}
for row in csv.DictReader(open("lab/arc20/dev2024/data/packagist__s2024.csv")):
    S.setdefault(row["id"], []).append((int(row["x"]), float(row["y"]), float(row["prev"])))
sse = sum((p - y) ** 2 for v in S.values() for x, y, p in v if x >= 5); sse_n = sum((sorted(v)[4][1] - y) ** 2 for v in S.values() for x, y, p in sorted(v) if x >= 5)
print(f"2024 panel (58 packages): SEASONAL's squared error beyond the window, all subjects together: {sse:.3f}; NAIVE's: {sse_n:.3f}")
hyp = sum((x - 1.0) ** 2 for x in r[5:]); win = sum((x - 1.0) ** 2 for x in r[:5])
print(f"HYPOTHETICAL, not a 2025 value: if that package stayed at its own five-week level (ratio 1.0) in the next season, its SEASONAL squared error beyond the window would be {hyp:.1f}, that is {hyp / sse:.0f} times the whole 2024 panel's; and inside the window its prev misses a level line by {win:.2f} (the whole 2024 panel's window misfit of prev: {sum((p - y) ** 2 for v in S.values() for x, y, p in v if x < 5):.3f})")
