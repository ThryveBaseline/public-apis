"""My own check of the repaired builder on the 2024 development season (2024 and 2023 values only)."""
import csv, datetime, json, math, os, sys
raw, d = sys.argv[1], sys.argv[2]; csv.field_size_limit(10 ** 8)
pool = json.load(open(os.path.join(d, "pool.json"))); P = {c["package"]: c for c in pool["candidates"]}
def load(name):
    S = {}
    for r in csv.DictReader(open(os.path.join(d, "data", f"{name}__s2024.csv"))):
        S.setdefault(r["id"], {})[int(r["x"])] = (float(r["y"]), None if r["prev"] == "" else float(r["prev"]))
    return S
print("panels:", len(P), "; clusters:", len({c["cluster"] for c in P.values()}), "; left out:", [l.split(":")[0] for l in open(os.path.join(d, "build_report.txt")) if "LEFT OUT" in l])
bad = 0
for name, c in P.items():
    S = load(name); n = c["weeks"][1] - c["weeks"][0] + 1
    assert len(S) == c["subjects"] and all(len(v) == n and sorted(v) == list(range(n)) for v in S.values()), name
    const = [s for s, v in S.items() if max(y for y, _ in v.values()) == min(y for y, _ in v.values())]
    hasp = [s for s, v in S.items() if all(p is not None for _, p in v.values())]; part = [s for s, v in S.items() if any(p is not None for _, p in v.values()) and s not in hasp]
    assert len(hasp) == c["with_prev"] and not part and not const, (name, len(hasp), c["with_prev"], part, const)
    # the five-week mean of prev equals that of y, unless the floor at zero acted inside the window
    off = [s for s in hasp if abs(sum(S[s][x][1] for x in range(5)) - sum(S[s][x][0] for x in range(5))) > 1e-9]
    neg = sum(p < 0 for s in hasp for _, p in S[s].values()); zero = sum(p == 0 for s in hasp for _, p in S[s].values())
    if c["unit"] == "index":
        assert all(abs(sum(S[s][x][0] for x in range(5)) / 5 - 1) < 1e-9 for s in S), name
    print(f"{name:14s} unit {c['unit']:5s} subjects {len(S):3d} with prev {len(hasp):3d}  five-week mean of prev differs in {len(off)}  prev below 0: {neg}  prev exactly 0: {zero}  y min {min(y for v in S.values() for y, _ in v.values()):.3f}")
    bad += neg
print("negative prev anywhere:", bad)
# rki_flu: zero weeks present; states 16
S = load("rki_flu"); print("rki_flu: subjects", len(S), "; subject-weeks with y = 0:", sum(y == 0 for v in S.values() for y, _ in v.values()))
# log panel against the raw file: respicast_ari 2024, one subject by hand
rows = [r for r in csv.DictReader(open(os.path.join(raw, "respicast_ari", "latest-ARI_incidence.csv"), encoding="utf-8-sig")) if r["data_source"] == "ERVISS" and r["year_week"].startswith("2024-W")]
by = {}
for r in rows:
    w = int(r["year_week"][6:8])
    if 32 <= w <= 49: by.setdefault(r["location"], {})[w] = float(r["value"])
full = sorted(s for s, v in by.items() if len(v) == 18); S = load("respicast_ari"); ids = sorted(S)
print("respicast_ari: complete countries in the raw file", len(full), "; in the panel", len(S), "; largest |y - log10(1 + raw)|:", max(abs(S[ids[i]][w - 32][0] - math.log10(1 + by[s][w])) for i, s in enumerate(full) for w in range(32, 50)))
# packagist: the newborn is gone
names = sorted({fn[:-10].replace("~", "/") for fn in os.listdir(os.path.join(raw, "packagist")) if fn.endswith("~2024.json")}); print("packagist: files", len(names), "; subjects in the panel", P["packagist"]["subjects"], "; who:", P["packagist"]["who"])
print("ghcn who:", P["ghcn"]["who"]); print("flusight in pool:", "flusight" in P, "; rki_rsv with prev:", P["rki_rsv"]["with_prev"])
print("descriptions:"); 
for c in pool["candidates"]:
    if c["package"] in ("ghcn", "packagist", "respicast_cov", "jobs_sector", "jobs_country"):
        print("  ", open(os.path.join(d, "descriptions", f"{c['order']:03d}.txt")).read().strip()[:330])
