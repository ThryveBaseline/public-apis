"""Audit witness, 2024 only (2023 as prev): rebuild four panels with the faults repaired, to see how much the 2024 table moves.
  rki_flu    a week without a row is 0 cases (the file holds no row with Fallzahl 0)
  cabi, baywheels   a station-week without a ride is 0 rides, so the 60 largest by the five known weeks are kept whatever happens later
  packagist  a package is kept only if it has last year's values with a positive first-five-week mean (no use of the later list alone)
Writes <out>/data/*.csv and <out>/pool.json in the builder's format. Refuses any year but 2024."""
import csv, json, os, sys
sys.path.insert(0, os.path.join("lab", "arc20"))
import build20 as B
raw, out, year = sys.argv[1], sys.argv[2], int(sys.argv[3]); assert year == 2024, "audit: 2024 only"
def zero_fill(adapter, w1):
    def f(raw, years):
        got = adapter(raw, years)
        for y, ss in got.items():
            for s, d in ss.items():
                for w in range(B.W0, w1 + 1):
                    d.setdefault(w, 0.0)
        return got
    return f
def with_prev_only(adapter, w1):
    def f(raw, years):
        got = adapter(raw, years); y1 = max(years); old = got.get(y1 - 1, {}); weeks = list(range(B.W0, w1 + 1))
        keep = {s for s, d in old.items() if all(w in d for w in weeks) and sum(d[w] for w in weeks[:B.NWIN]) > 0}
        got[y1] = {s: d for s, d in got.get(y1, {}).items() if s in keep}
        return got
    return f
ALT = {"rki_flu": zero_fill, "cabi": zero_fill, "baywheels": zero_fill, "packagist": with_prev_only}
os.makedirs(os.path.join(out, "data"), exist_ok=True); cands = []
for name, wrap in ALT.items():
    p = list(B.PANELS[name]); p[1] = wrap(p[1], p[3]); B.PANELS[name] = tuple(p)
    info, rws = B.panel(name, raw, year); item = f"s{year}"
    with open(os.path.join(out, "data", f"{name}__{item}.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["id", "x", "y", "prev"])
        for s, x, y, pv in rws:
            wr.writerow([s, x, repr(float(y)), "" if pv == "" else repr(float(pv))])
    cands.append(dict(info, package=name, item=item, id="id", x="x", y="y", order=len(cands) + 1, result=f"{name}__{item}.json")); print(name, info["note"])
json.dump({"season": year, "candidates": cands}, open(os.path.join(out, "pool.json"), "w"), indent=1)
