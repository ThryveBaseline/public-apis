"""Largest one-subject share of NAIVE's squared error beyond the window, 2024 development season, in the unit as built and
after log10(1 + value) for own-unit panels."""
import csv, math, os, sys
d = sys.argv[1]
for fn in sorted(os.listdir(d)):
    if not fn.endswith(".csv"): continue
    S = {}
    for r in csv.DictReader(open(os.path.join(d, fn))):
        S.setdefault(r["id"], {})[int(r["x"])] = float(r["y"])
    def share(tr):
        se = {}
        for s, v in S.items():
            last = tr(v[4]); se[s] = sum((tr(v[x]) - last) ** 2 for x in v if x >= 5)
        t = sum(se.values()); m = max(se, key=se.get); return (se[m] / t if t > 0 else float("nan")), m
    a, ma = share(lambda z: z); mn = min(min(v.values()) for v in S.values()); mx = max(max(v.values()) for v in S.values())
    line = f"{fn[:-11]:15s} subjects {len(S):3d}  range {mn:10.3f} .. {mx:12.3f}  largest share as built {a:5.2f} ({ma})"
    if mn >= 0:
        b, mb = share(lambda z: math.log10(1 + z)); line += f"   after log10(1+y) {b:5.2f} ({mb})"
    print(line)
