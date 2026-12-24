"""GAMM as coded against the same steps run long, and against the learner's two-part drift, on cells of the development panels"""
import numpy as np, math, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glib import *
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
which = sys.argv[1]; LONG = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
for mode, seed in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
    Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    Z, Ze, _, _ = F.coords(Xtr, Xte); mo, so = float(otr.mean()), float(otr.std()) or 1.0; oz, oze = (otr - mo) / so, (ote - mo) / so
    rm = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
    t0 = time.time(); m = setup(Z, oz, Ze, oze); pc = grun(m, ytr); pl = grun(m, ytr, iters=LONG, tol=1e-7, mode="long"); h = np.array(pl["hist"])
    m2 = setup(Z, oz, Ze, oze, parts=(1, 2)); p2 = grun(m2, ytr)
    print(f"{which} {mode} {seed} GAMM coded: steps {pc['steps']} last gain {pc['last_gain']:+.1e} ll {pc['ll']:.3f} rmse {rm(gpred(m, pc)):.4f} lam {[float(f'{l:.3g}') for l in pc['lam']]} noise {math.sqrt(pc['s2']):.4f} drift {np.round(np.sqrt(pc['ts']), 4)}"
          f" | long: steps {pl['steps']}/{len(h)} ll {pl['ll']:.3f} (+{pl['ll'] - pc['ll']:.3f}) rmse {rm(gpred(m, pl)):.4f} lam {[float(f'{l:.3g}') for l in pl['lam']]} decreases {int((np.diff(h) < -1e-9).sum())} worst {np.diff(h).min():+.2e}"
          f" | two-part drift, coded rule: rmse {rm(gpred(m2, p2)):.4f} steps {p2['steps']} drift {np.round(np.sqrt(p2['ts']), 4)} | {time.time() - t0:.0f}s", flush=True)
