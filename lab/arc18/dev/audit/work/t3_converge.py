"""how far from the optimum of its own criterion does fleet18.fit stop, and does it matter for the held-out error?"""
import numpy as np, math, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
which = sys.argv[1]; kinds_wanted = sys.argv[2].split(",") if len(sys.argv) > 2 else None; LONG = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
for mode, seed in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
    Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2))
    for name, Z, Ze, blocks in cand:
        if kinds_wanted and name not in kinds_wanted:
            continue
        t0 = time.time(); p = F.fit(Z, blocks, A, Gs, ytr); pl = run(Z, blocks, A, Gs, ytr, iters=LONG, tol=1e-7, keepgoing=True)
        rm = lambda q: float(np.sqrt(np.nanmean(np.where(ok, F.evaluate(q, Z, A, Gs, ytr, Ze, Ae, Ges)[1] - yte, np.nan) ** 2)))
        h = np.array(pl["hist"]); dec = int((np.diff(h) < -1e-9).sum())
        print(f"{which} {mode} {seed} {name:16s} fit: iters {p['iters']:3d} gain {p['gain']:+.1e} J {p['J']:.3f} rmse {rm(p):.4f} noise {math.sqrt(p['s2']):.4f} drift {np.round(np.sqrt(p['ts']), 4)} c {np.round(np.sqrt(p['c2']), 4)} | long: iters {pl['iters']} J {pl['J']:.3f} (+{pl['J'] - p['J']:.3f}) rmse {rm(pl):.4f} noise {math.sqrt(pl['s2']):.4f} drift {np.round(np.sqrt(pl['ts']), 4)} c {np.round(np.sqrt(pl['c2']), 4)} decreases {dec} | {time.time() - t0:.0f}s", flush=True)
