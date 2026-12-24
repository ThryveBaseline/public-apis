"""the fits that stop on a decrease of J: what the step did, and what going on would have given"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
f, idc, oc, xcs, yc = ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar"); subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = 3; N, keep = R.plan(subj, d)
mode, seed = sys.argv[1], int(sys.argv[2]); ctrl = sys.argv[3] == "T18n"
Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
if ctrl:
    g = np.random.default_rng([seed, 181]); who = g.permutation(len(Xtr)); perm = np.argsort(g.random(Xtr.shape[:2]), 1); Xtr = np.take_along_axis(Xtr[who], perm[:, :, None], 1); Xte = Xte[who]
n = len(Xtr); cand, A, Ae, logs = F.kinds(Xtr, Xte); fold = np.random.default_rng([seed, 18]).permutation(n) % min(F.FOLDS, n); Gs, Ges = F.drift(otr, ote, (1, 2)); ev = {}; evl = {}
for name, Z, Ze, blocks in cand:
    lm = np.zeros(n); lml = np.zeros(n); notes = []
    for fo in range(int(fold.max()) + 1):
        te = fold == fo; tr = ~te; tra = []; p = F.fit(Z[tr], blocks, A[tr], [G[tr] for G in Gs], ytr[tr], trace=tra); lm[te] = F.evaluate(p, Z[te], A[te], [G[te] for G in Gs], ytr[te])[0]
        if p["gain"] < 0 or len(sys.argv) > 4:
            pl = run(Z[tr], blocks, A[tr], [G[tr] for G in Gs], ytr[tr], iters=4000, tol=1e-6, keepgoing=True); lml[te] = F.evaluate(pl, Z[te], A[te], [G[te] for G in Gs], ytr[te])[0]; h = np.array(pl["hist"])
            notes.append(f"      fold {fo}: stopped at step {p['iters']} with J {p['J']:.3f} after a step of {p['gain']:+.3f}; last five J {np.round([t[1] for t in tra[-5:]], 3)}; s2 {[float(f'{t[2]:.3g}') for t in tra[-3:]]} ts {[[float(f'{x:.3g}') for x in t[3]] for t in tra[-3:]]} c2 {[[float(f'{x:.3g}') for x in t[5]] for t in tra[-3:]]}; going on: best J {pl['J']:.3f} (+{pl['J'] - p['J']:.3f}) at step {pl['iters']}, decreases {int((np.diff(h) < -1e-6).sum())}; evidence of the left-out fold {lm[te].sum():.2f} -> {lml[te].sum():.2f}")
        else:
            lml[te] = lm[te]
    ev[name] = lm.sum(); evl[name] = lml.sum()
    for s in notes:
        print(name); print(s)
print("evidence against the line, as coded:   ", {k: round(v - ev["line"], 2) for k, v in ev.items()})
print("evidence against the line, going on:   ", {k: round(v - evl["line"], 2) for k, v in evl.items()})
