"""Check 4: an independent rebuild (pandas, own code) of six repaired panels for season 2024 from the raw files, against
lab/arc20/dev2024/data. Reads rows of 2023 and 2024 only into the frames it prints from. Prints 2024/2023 values only."""
import sys, os, json, math, datetime
import pandas as pd, numpy as np
raw = sys.argv[1]; DEV = "lab/arc20/dev2024/data"; YEAR = 2024; W = list(range(32, 50))

def compare(name, cur, old, nonneg, need_prev=False, unit="raw", who=None):
    """cur, old: DataFrame subject x week (NaN = no value)"""
    full = cur.dropna(subset=W, how="any")[W]; full = full[full.max(axis=1) > full.min(axis=1)]
    win = full[W[:5]].mean(axis=1)
    o = old.reindex(full.index)[W] if len(old) else pd.DataFrame(index=full.index, columns=W, dtype=float)
    has = o.notna().all(axis=1)
    if need_prev: full, win, o, has = full[has], win[has], o[has], has[has]
    names = sorted(full.index); dev = pd.read_csv(os.path.join(DEV, f"{name}__s{YEAR}.csv"))
    ids = sorted(dev["id"].unique()); assert len(ids) == len(names), (name, len(ids), len(names))
    worst_y = worst_p = 0.0; nprev = 0; floored = 0; prevmis = 0
    for i, s in enumerate(names):
        d = dev[dev["id"] == f"s{i + 1:03d}"].sort_values("x"); y = full.loc[s].to_numpy(float)
        worst_y = max(worst_y, float(np.abs(d["y"].to_numpy() - y).max()))
        if has[s]:
            nprev += 1; p = o.loc[s].to_numpy(float) + (win[s] - o.loc[s, W[:5]].mean())
            if nonneg: floored += int((p < 0).sum()); p = np.maximum(p, 0.0)
            if d["prev"].isna().any(): prevmis += 1
            else: worst_p = max(worst_p, float(np.abs(d["prev"].to_numpy() - p).max()))
        elif d["prev"].notna().any(): prevmis += 1
    print(f"{name}: subjects mine {len(names)} dev {len(ids)}; with prev mine {nprev}; largest |y diff| {worst_y:.2e}; largest |prev diff| {worst_p:.2e}; prev presence mismatches {prevmis}; prev values floored at zero {floored}")
    return names

# rki_flu: absent all-age state row inside the file's span = 0
t = pd.read_csv(os.path.join(raw, "rki_flu", "IfSG_Influenzafaelle.tsv"), sep="\t"); t = t[(t["Altersgruppe"] == "00+") & (t["Region"] != "Deutschland")]
t["y"] = t["Meldewoche"].str[:4].astype(int); t["w"] = t["Meldewoche"].str[6:8].astype(int); regs = sorted(t["Region"].unique())
def flu(y):
    p = t[t["y"] == y].pivot(index="Region", columns="w", values="Inzidenz").reindex(index=regs, columns=W); return p.fillna(0.0)
compare("rki_flu", flu(2024), flu(2023), True)

# respicast: ERVISS rows, log10(1+v)
for nm, fn in (("respicast_ili", "latest-ILI_incidence.csv"), ("respicast_ari", "latest-ARI_incidence.csv"), ("respicast_cov", "latest-hospital_admissions.csv")):
    t = pd.read_csv(os.path.join(raw, nm, fn)); t = t[t["data_source"] == "ERVISS"].copy(); t["y"] = t["year_week"].str[:4].astype(int); t["w"] = t["year_week"].str[6:8].astype(int)
    t = t[t["y"].isin([2023, 2024])]
    print(f"   {nm}: ERVISS rows of 2023-2024: {len(t)}; negative values {int((t['value'] < 0).sum())}; missing values {int(t['value'].isna().sum())}; smallest value {t['value'].min()}")
    t = t[t["value"] >= 0].copy(); t["v"] = np.log10(1.0 + t["value"])
    piv = lambda y: t[t["y"] == y].pivot(index="location", columns="w", values="v").reindex(columns=W)
    compare(nm, piv(2024), piv(2023), True)

# ghcn: weekly mean of at least 3 days; TAVG, else (TMAX+TMIN)/2; no quality flag
d = os.path.join(raw, "ghcn"); cur = {}; old = {}
for fn in sorted(os.listdir(d)):
    if not fn.endswith(".csv"): continue
    t = pd.read_csv(os.path.join(d, fn), dtype={"DATE": str, "Q_FLAG": str}, low_memory=False); t = t[t["DATE"].str[:4].isin(["2023", "2024"]) & t["ELEMENT"].isin(["TAVG", "TMAX", "TMIN"]) & t["Q_FLAG"].isna()]
    if not len(t): continue
    p = t.pivot_table(index="DATE", columns="ELEMENT", values="DATA_VALUE", aggfunc="last") / 10.0
    for c in ("TAVG", "TMAX", "TMIN"):
        if c not in p: p[c] = np.nan
    v = p["TAVG"].where(p["TAVG"].notna(), 0.5 * (p["TMAX"] + p["TMIN"])).dropna()
    iso = [datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8])).isocalendar() for s in v.index]
    f = pd.DataFrame({"y": [i[0] for i in iso], "w": [i[1] for i in iso], "v": v.to_numpy()})
    g = f.groupby(["y", "w"])["v"].agg(["mean", "count"]); g = g[g["count"] >= 3]["mean"]
    for yy, store in ((2024, cur), (2023, old)):
        if yy in g.index.get_level_values(0): store[fn[:-4]] = g.loc[yy].reindex(W)
cur = pd.DataFrame(cur).T; old = pd.DataFrame(old).T; names = compare("ghcn", cur, old, False)
lat = {t["id"]: t["lat"] for t in json.load(open(os.path.join(raw, "ghcn_meta", "picked.json")))}
print("   ghcn: stations in the panel by the station list: north", sum(lat[s] > 0 for s in names), "south", sum(lat[s] < 0 for s in names), "of", len(names))
# how many stations and weeks rest on 3 or 4 days in 2024 (the repaired floor)
