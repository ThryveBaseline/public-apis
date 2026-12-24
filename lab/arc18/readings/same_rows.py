"""ARC-18, after the outcome: the row-by-row match that same_panel.py does not make (asked for by the second pass of the
audit of the results text). For each row of the first file, looks in the second file for a row with the same key and
reports how far the nearest outcome value there is. Reads two files of the registered run's data folder (not
committed; same_panel.py checks their hashes). Fits nothing and decides nothing.

  python3 -I -B same_rows.py <data folder> <part>/<file> <key columns> <outcome column> <part>/<file> <key columns> <outcome column>
  (key columns joined by commas; the two lists are matched in order)"""
import csv
import os
import sys

data = sys.argv[1]


def read(rel, keys, ycol):
    with open(os.path.join(data, rel), newline="") as f:
        rows = list(csv.reader(f))
    head, rows = rows[0], rows[1:]; out = []
    for r in rows:
        try:
            out.append((tuple(r[head.index(k)] for k in keys.split(",")), float(r[head.index(ycol)])))
        except ValueError:
            pass
    print(f"   {rel}: key {keys}, outcome {ycol}; {len(rows)} rows, {len(out)} with a number as outcome, {len({k for k, _ in out})} distinct keys")
    return out


print(f"{sys.argv[2]} in {sys.argv[5]}")
a, b = read(*sys.argv[2:5]), read(*sys.argv[5:8]); tab = {}
for k, y in b:
    tab.setdefault(k, []).append(y)
found = [(k, y) for k, y in a if k in tab]; d = [min(abs(y - z) for z in tab[k]) for k, y in found]
print(f"   rows of the first whose key is in the second: {len(found)} of {len(a)}")
if d:
    print(f"   for those, distance to the nearest outcome under the same key: largest {max(d):.3g}; exactly 0 in {sum(x == 0 for x in d)}; above 1e-6 in {sum(x > 1e-6 for x in d)}; above 0.001 in {sum(x > 0.001 for x in d)}")
