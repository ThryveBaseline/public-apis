"""rounding noise in J and in the fit from the exactly singular H (additive kind, combined arguments) held up only by the 1e-8 ridge"""
import numpy as np, math, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
which = sys.argv[1]; f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d); g = np.random.default_rng(0)
for mode, seed in [("shared", 1), ("spread", 1)]:
    Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2))
    for name, Z, Ze, blocks in cand:
        p = F.fit(Z, blocks, A, Gs, ytr); Js = []; ths = []; preds = []
        for t in range(8):
            pm = g.permutation(len(Z)); J, w = crit(Z[pm], blocks, A[pm], [G[pm] for G in Gs], ytr[pm], p["S"], p["s2"], p["ts"], p["c2"]); Js.append(J); ths.append(w["th"]); preds.append(Ze @ w["th"])
        q = Z.shape[-1]; P = np.zeros((q, q))
        for (lo, hi, Om), c in zip(blocks, p["c2"]):
            P[lo:hi, lo:hi] = Om / c
        ev = np.linalg.eigvalsh(w["H"])
        print(f"{which} {mode} {seed} {name:16s} q {q:3d} eig(H) min {ev[0]:.3e} max {ev[-1]:.3e} | J spread over 8 orders of summation {np.ptp(Js):.2e} | th spread {np.ptp(np.array(ths), 0).max():.2e} | spread of Ze@th {np.ptp(np.array(preds), 0).max():.2e}")
