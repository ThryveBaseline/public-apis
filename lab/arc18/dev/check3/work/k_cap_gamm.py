"""GAMM (registered code) on one cell with other caps on the number of cycles; prints every start's criterion, evaluations and whether it reached the cap.
usage: k_cap_gamm.py <audit folder> <dataset> <mode:seed> <knots> <cap>[,<cap>...]"""
import sys, os, time, json
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R, fleet18 as F
SPEC = {"produc": ("plm__Produc.csv", "state", "year", "pcap+emp+unemp", "gsp", "004_plm__Produc.json"), "guns": ("AER__Guns.csv", "state", "year", "prisoners+density+income", "violent", "003_AER__Guns.json"),
        "cigar": ("plm__Cigar.csv", "state", "year", "price+ndi+pimin", "sales", "002_plm__Cigar.json"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar", "005_plm__Gasoline.json"),
        "grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv", "001_plm__Grunfeld.json")}
f, idc, oc, xcs, yc, rj = SPEC[sys.argv[2]]; d = len(xcs.split("+")); subj = R.load(os.path.join(B, "data", f), idc, oc, xcs, yc); N, keep = R.plan(subj, d)
mode, seed = sys.argv[3].split(":"); seed = int(seed); R.GK[d] = int(sys.argv[4])
Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
c = [c for c in json.load(open(os.path.join(B, "rehearsal_out", "multi", "real", rj)))["cells"] if c["mode"] == mode and c["seed"] == seed][0]; t18 = c["forms"]["T18"]["rmse"]
climb0 = F.climb; log = []
def climb(crit, step, pack, unpack, state, *a, **k):
    out = climb0(crit, step, pack, unpack, state, *a, **k); log.append((round(out[0][0], 3), out[1], out[3])); return out
F.climb = climb
for cap in [int(x) for x in sys.argv[5].split(",")]:
    climb0.__defaults__ = (cap, F.TOL_LL, None); F.fit.__defaults__ = (None, False, cap, F.TOL_LL, None); log.clear(); t0 = time.time()
    p, info = R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); e = float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
    g = [log[0]] + log[-2:]  # the plain start, then (after the line's five) the line's variances and the line's fit
    print(f"{sys.argv[2]} {mode} {seed}, {R.GK[d]} knots, cap {cap}: GAMM {e:.4f} (rehearsal {c['forms']['GAMM']['rmse']:.4f}), kept start '{info['start']}', capped {info['capped']}, {time.time() - t0:.0f} s | T18 (rehearsal) {t18:.4f}, log(GAMM / T18) {np.log(e / t18):+.3f} | GAMM's starts (criterion, evaluations, at cap): plain {g[0]}, line's variances {g[1]}, line's fit {g[2]} | smoothing {info['smoothing']} noise {info['noise']} drift {info['drift']}", flush=True)
