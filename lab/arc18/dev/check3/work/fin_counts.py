"""Counts behind the fits bullet of section 2 and the planted check's closest condition, from final/reh_last. usage: fin_counts.py <audit folder>"""
import sys, os, json, glob, re
B = sys.argv[1]; L = os.path.join(B, "final", "reh_last")
rows = []
for p in sorted(glob.glob(os.path.join(L, "multi", "real", "*.json"))):
    d = json.load(open(p))
    for c in d["cells"]:
        i = c["forms"]["T18"]["info"]; rows.append((d["dataset"], d["subjects_kept"], c["mode"], c["seed"], i))
print("keys of T18's info:", sorted(rows[0][4]))
tot = 0
for n, s, m, sd, i in rows:
    k = sum(i["cross_fits_kept_from"].values()); tot += k
    if i["cross_fits_at_cap"] or n.endswith("Grunfeld") and m == "shared": print(f"   {n} {s} subjects {m} {sd}: kept cross-fits {k} {i['cross_fits_kept_from']}; at the cap {i['cross_fits_at_cap']}; took {i.get('kind')}; margin {i.get('margin')}; evidence {[(a, round(b, 1)) for a, b in (i.get('evidence') or [])[:2]] if isinstance(i.get('evidence'), list) else i.get('evidence')}")
print("kept cross-fits of T18 over the 20 cells:", tot, "| per cell:", sorted({sum(i['cross_fits_kept_from'].values()) for *_, i in rows}), "| cells at the cap:", sum(bool(i["cross_fits_at_cap"]) for *_, i in rows), "| on panels:", sorted({n for n, *_, i in rows if i["cross_fits_at_cap"]}))
for f in ("T18f", "T18n", "T18fn", "T18s", "T18a", "T18d0"):
    try: print(f"   {f}: kept cross-fits {sum(sum(c['forms'][f]['info']['cross_fits_kept_from'].values()) for p in sorted(glob.glob(os.path.join(L, 'multi', 'real', '*.json'))) for c in json.load(open(p))['cells'] if f in c['forms'] and 'cross_fits_kept_from' in c['forms'][f].get('info', {}))}")
    except Exception as e: print("   ", f, repr(e))
pl = json.load(open(os.path.join(L, "planted.json"))); print("planted.json keys:", sorted(pl)); print("   checks:", pl.get("checks"))
for k in ("margins", "spare", "closest"):
    if k in pl: print("  ", k, pl[k])
