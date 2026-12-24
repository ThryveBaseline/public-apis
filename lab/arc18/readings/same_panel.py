"""ARC-18, after the outcome: are two fetched files one panel under two names? Reads two files of the registered run's
data folder (not committed; each is checked against the hash the candidate list recorded) and compares the subjects and
the outcome values the harness read. Fits nothing and decides nothing.

  python3 -I -B same_panel.py <results folder> <data folder> <part>:<package>/<item> <part>:<package>/<item>"""
import csv
import hashlib
import json
import os
import sys

res, data = sys.argv[1], sys.argv[2]


def read(tag):
    part, nm = tag.split(":"); pkg, item = nm.split("/"); c = [c for c in json.load(open(os.path.join(res, part, "pool.json")))["candidates"] if c["package"] == pkg and c["item"] == item][0]
    path = os.path.join(data, part, f"{pkg}__{item}.csv"); ok = hashlib.sha256(open(path, "rb").read()).hexdigest() == c["sha256"]
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    head, rows = rows[0], rows[1:]; ids = c["id"].split("+"); out = []
    for r in rows:
        try:
            out.append(("+".join(r[head.index(i)] for i in ids), float(r[head.index(c["y"])])))
        except ValueError:
            pass
    print(f"   {tag}: file hash as recorded in the candidate list: {ok}; subject column {c['id']}, outcome column {c['y']}; {len(rows)} rows, {len(out)} with a number as outcome, {len({i for i, _ in out})} subjects")
    return out


print(f"{sys.argv[3]} and {sys.argv[4]}")
a, b = read(sys.argv[3]), read(sys.argv[4]); ia, ib = {i for i, _ in a}, {i for i, _ in b}
print(f"   subject names in both: {len(ia & ib)} (of {len(ia)} and {len(ib)})")
ya, yb = sorted(y for _, y in a), sorted(y for _, y in b)
if len(ya) == len(yb):
    d = [abs(x - y) for x, y in zip(ya, yb)]
    print(f"   outcome values, sorted and compared in order: largest difference {max(d):.6f}; differing by more than 0.001 in {sum(x > 0.001 for x in d)} of {len(d)}")
else:
    sa, sb = {round(y, 3) for y in ya}, {round(y, 3) for y in yb}
    print(f"   different numbers of outcome values ({len(ya)} and {len(yb)}); distinct values to three places: {len(sa)} and {len(sb)}, in both {len(sa & sb)}")
