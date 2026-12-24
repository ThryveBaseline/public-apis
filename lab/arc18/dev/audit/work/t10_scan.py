"""every fit the learner makes in a cell (4 folds x kinds, plus the final one): how it ended"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
orig = F.fit; log = []
def spy(Z, blocks, A, Gs, y, iters=F.ITERS, tol=F.TOL_LL, trace=None):
    tr = []; p = orig(Z, blocks, A, Gs, y, iters, tol, tr); J = np.array([t[1] for t in tr]); log.append(dict(q=Z.shape[-1], n=len(Z), iters=p["iters"], gain=p["gain"], capped=p["iters"] >= iters and p["gain"] >= tol, drop=bool(p["gain"] < 0), s2=p["s2"], ts=p["ts"], c2=p["c2"], Smin=float(np.linalg.eigvalsh(p["S"]).min()), nanJ=bool(~np.isfinite(J).all())))
    return p
F.fit = spy
for which in sys.argv[1:]:
    f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
    for mode, seed in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
        for form in ("T18", "T18n"):
            log.clear(); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); p, info = R.run(form, Xtr, otr, ytr, Xte, ote, seed)
            print(f"{which} {mode} {seed} {form}: {len(log)} fits; iters min {min(l['iters'] for l in log)} median {int(np.median([l['iters'] for l in log]))} max {max(l['iters'] for l in log)}; capped {sum(l['capped'] for l in log)}; stopped on a decrease {sum(l['drop'] for l in log)} (worst {min(l['gain'] for l in log):+.2e}); noise at floor {sum(l['s2'] <= 1.0001e-6 for l in log)}; a drift part at 0 {sum(min(l['ts']) < 1e-12 for l in log if l['ts'])}; smoothness at floor {sum(min(l['c2']) <= 1.0001e-8 for l in log if l['c2'])}; min c2 {min([min(l['c2']) for l in log if l['c2']] or [float('nan')]):.1e}; non-finite J {sum(l['nanJ'] for l in log)}", flush=True)
