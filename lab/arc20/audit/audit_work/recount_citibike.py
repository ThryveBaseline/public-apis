"""Independent recount (pandas) of one bike panel for 2024, compared with the builder's file. 2024 files only."""
import pandas as pd, zipfile, sys, os, csv, numpy as np
RAW = sys.argv[1]; fr = []
for m in ("08", "09", "10", "11"):
    z = zipfile.ZipFile(os.path.join(RAW, "citibike_jc", f"2024{m}.zip")); n = [x for x in z.namelist() if x.endswith(".csv") and "MACOSX" not in x]; assert len(n) == 1
    fr.append(pd.read_csv(z.open(n[0]), usecols=["started_at", "start_station_name"], dtype=str))
d = pd.concat(fr); d = d[d.start_station_name.notna() & (d.start_station_name.str.len() > 0)]; t = pd.to_datetime(d.started_at.str.slice(0, 10)); iso = t.dt.isocalendar()
d = d.assign(y=iso.year.values, w=iso.week.values, s=d.start_station_name.str.strip()); d = d[(d.y == 2024) & (d.w >= 32) & (d.w <= 47)]
tab = d.groupby(["s", "w"]).size().unstack(fill_value=0); full = tab[(tab > 0).all(axis=1)]; m5 = full[[32, 33, 34, 35, 36]].mean(axis=1)
keep = sorted(sorted(full.index, key=lambda s: (-m5[s], s))[:60]); mine = np.array([[full.loc[s, w] / m5[s] for w in range(32, 48)] for s in keep])
theirs = {}
for r in csv.DictReader(open("lab/arc20/dev2024/data/citibike_jc__s2024.csv")): theirs.setdefault(r["id"], []).append(float(r["y"]))
theirs = np.array([theirs[k] for k in sorted(theirs)]); print("stations", len(keep), "shape", mine.shape, theirs.shape, "largest difference between my recount and the builder's file:", float(np.abs(mine - theirs).max()))
