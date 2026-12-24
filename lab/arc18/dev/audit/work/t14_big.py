"""a larger fleet (300 subjects): the additive kind as coded (redundant directions held by the 1e-8 ridge) against the same model in full rank"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib2 import *
import planted18 as PL
kind, n, noise = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); which = sys.argv[4].split(",")
def world(kind, seed, n, N=8, M=12):
    g = np.random.default_rng(seed); X = g.uniform(0.5, 3.0, (n, N + M, 2)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1); lev = g.normal(0, 0.5, (n, 1)); sl = g.normal(0, 0.2, (n, 1))
    y = PL.SURF[kind](X[..., 0], X[..., 1]) + lev + sl * (X[..., 0] - 1.75) + g.normal(0, noise, (n, N + M)); idx = np.argsort(g.random((n, N + M)), 1); tr, te = np.sort(idx[:, :N], 1), np.sort(idx[:, N:], 1)
    tk = lambda a, i: np.take_along_axis(a, i, 1); mu, sd = tk(y, tr).mean(), tk(y, tr).std()
    return np.take_along_axis(X, tr[..., None], 1), tk(o, tr), (tk(y, tr) - mu) / sd, np.take_along_axis(X, te[..., None], 1), tk(o, te), (tk(y, te) - mu) / sd
Xtr, otr, ytr, Xte, ote, yte = world(kind, 1, n); cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2))
for name, Z, Ze, blocks in cand:
    if name not in which:
        continue
    t0 = time.time(); tr = []; p = F.fit(Z, blocks, A, Gs, ytr, trace=tr); J = np.array([t[1] for t in tr]); rm = float(np.sqrt(((F.evaluate(p, Z, A, Gs, ytr, Ze, Ae, Ges)[1] - yte) ** 2).mean())); t1 = time.time() - t0
    rk = [int(np.linalg.matrix_rank(Om)) for _, _, Om in blocks]; Zr, Zer, Oms, dropped = reduce(Z, Ze, blocks); p2 = fit2(Zr, Oms, rk, A, Gs, ytr); rm2 = float(np.sqrt(((F.evaluate(p2, Zr, A, Gs, ytr, Zer, Ae, Ges)[1] - yte) ** 2).mean())); h2 = np.array(p2["hist"])
    print(f"{kind} n {n} noise {noise} {name}: coded: steps {p['iters']} last step {p['gain']:+.2e} largest fall of J in the trace {np.diff(J).min() if len(J) > 1 else 0:+.2e} max|th| {np.abs(p['th']).max():.2e} noise {math.sqrt(p['s2']):.4f} c {np.round(np.sqrt(p['c2']), 5)} rmse {rm:.4f} ({t1:.0f}s) | full rank ({dropped} removed): steps {p2['iters']} last step {p2['gain']:+.2e} largest fall {np.diff(h2).min() if len(h2) > 1 else 0:+.2e} max|th| {np.abs(p2['th']).max():.2e} noise {math.sqrt(p2['s2']):.4f} c {np.round(np.sqrt(p2['c2']), 5)} rmse {rm2:.4f}", flush=True)
