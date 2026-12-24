"""GAMM's own error with 5 knots an input under the registered code (three starts), beside the rehearsal's 6-knot figure: is the fall from the
second rehearsal to the last the grid, and is 6 better than 5 on each three-input panel? usage: k5.py <audit folder> name[,name...]"""
import sys, os, time, json
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R
SPEC = {"guns": ("AER__Guns.csv", "state", "year", "prisoners+density+income", "violent", "003_AER__Guns.json"), "cigar": ("plm__Cigar.csv", "state", "year", "price+ndi+pimin", "sales", "002_plm__Cigar.json"),
        "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar", "005_plm__Gasoline.json")}
for name in sys.argv[2].split(","):
    f, idc, oc, xcs, yc, rj = SPEC[name]; subj = R.load(os.path.join(B, "data", f), idc, oc, xcs, yc); N, keep = R.plan(subj, 3); reh = json.load(open(os.path.join(B, "rehearsal_out", "multi", "real", rj)))
    for seed in (1, 2, 3):
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, "spread", np.random.default_rng([seed, True])); c = [c for c in reh["cells"] if c["mode"] == "spread" and c["seed"] == seed][0]
        R.GK[3] = 5; t0 = time.time(); p, info = R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); e = float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2))); g6 = c["forms"]["GAMM"]["rmse"]
        print(f"{name} spread {seed}: GAMM 5 knots {e:.4f} ({time.time() - t0:.0f} s, capped {info['capped']}, {info['start']}) | 6 knots (rehearsal) {g6:.4f} ({c['forms']['GAMM']['info']['start']}) | log(5 / 6) {np.log(e / g6):+.3f} | T18 {c['forms']['T18']['rmse']:.4f}", flush=True)
