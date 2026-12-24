"""part A: the learner's fits as coded against the same steps run long (tol 1e-8, through any decrease), for the line and the curve, with and without drift"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real17 as R17
DATA = os.path.join(HERE, "..", "data")
sets = {"sleep": ("lme4__sleepstudy.csv", "Subject", "Days", "Reaction"), "cattle": ("agridat__kenward.cattle.csv", "animal", "day", "weight")}
LONG = 20000
for which in sys.argv[1:]:
    f, idc, xc, yc = sets[which]; subj = R17.load(os.path.join(DATA, f), idc, xc, yc); N, keep = R17.plan(subj)
    for mode, seed in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
        Xtr, ytr, Xte, yte, ok, _ = R17.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
        cand, A, Ae, logs = F.kinds(Xtr, Xte)
        for parts in ((1, 2), ()):
            Gs, Ges = F.drift(Xtr[..., 0], Xte[..., 0], parts)
            for name, Z, Ze, blocks in cand:
                p = F.fit(Z, blocks, A, Gs, ytr); pl = run(Z, blocks, A, Gs, ytr, iters=LONG, tol=1e-8, keepgoing=True)
                rm = lambda q: float(np.sqrt(np.nanmean(np.where(ok, F.evaluate(q, Z, A, Gs, ytr, Ze, Ae, Ges)[1] - yte, np.nan) ** 2)))
                print(f"{which} {mode} {seed} drift {str(parts):7s} {name:6s} coded: iters {p['iters']:3d} J {p['J']:.3f} rmse {rm(p):.4f} noise {math.sqrt(p['s2']):.4f} spread {np.round(np.sqrt(np.diag(p['S'])), 3)} | long: iters {pl['iters']:5d} J {pl['J']:.3f} (+{pl['J'] - p['J']:.3f}) rmse {rm(pl):.4f} noise {math.sqrt(pl['s2']):.4f} spread {np.round(np.sqrt(np.diag(pl['S'])), 3)}", flush=True)
