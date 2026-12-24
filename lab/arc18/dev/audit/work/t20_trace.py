import numpy as np, math, sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib2 import *
import planted18 as PL
def world(kind, seed, noise, n=60, N=8, M=12):
    g = np.random.default_rng(seed); X = g.uniform(0.5, 3.0, (n, N + M, 2)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1); lev = g.normal(0, 0.5, (n, 1)); sl = g.normal(0, 0.2, (n, 1))
    y = PL.SURF[kind](X[..., 0], X[..., 1]) + lev + sl * (X[..., 0] - 1.75) + g.normal(0, noise, (n, N + M)); idx = np.argsort(g.random((n, N + M)), 1); tr, te = np.sort(idx[:, :N], 1), np.sort(idx[:, N:], 1)
    tk = lambda a, i: np.take_along_axis(a, i, 1); mu, sd = tk(y, tr).mean(), tk(y, tr).std()
    return np.take_along_axis(X, tr[..., None], 1), tk(o, tr), (tk(y, tr) - mu) / sd, np.take_along_axis(X, te[..., None], 1), tk(o, te), (tk(y, te) - mu) / sd
for kind, noise in (("additive", 0.001), ("additive", 0.01)):
    Xtr, otr, ytr, Xte, ote, yte = world(kind, 1, noise); cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2)); name, Z, Ze, blocks = [c for c in cand if c[0] == "additive"][0]
    tr = []; p = F.fit(Z, blocks, A, Gs, ytr, trace=tr); rk = [int(np.linalg.matrix_rank(Om)) for _, _, Om in blocks]; Zr, Zer, Oms, dropped = reduce(Z, Ze, blocks); p2 = fit2(Zr, Oms, rk, A, Gs, ytr)
    rm = lambda q, Z_, Ze_: float(np.sqrt(((F.evaluate(q, Z_, A, Gs, ytr, Ze_, Ae, Ges)[1] - yte) ** 2).mean()))
    print(f"{kind} noise {noise}: coded J by step {[round(t[1], 2) for t in tr]}")
    print(f"     coded returns step-{1 + int(np.argmax([t[1] for t in tr]))} parameters: noise {math.sqrt(p['s2']):.4f} drift {np.round(np.sqrt(p['ts']), 4)} smoothness {np.round(np.sqrt(p['c2']), 3)} spread {np.round(np.sqrt(np.diag(p['S'])), 3)} rmse {rm(p, Z, Ze):.4f}")
    print(f"     full rank: {p2['iters']} steps, J first ten {[round(x, 2) for x in p2['hist'][:10]]} ... last {p2['hist'][-1]:.2f}; noise {math.sqrt(p2['s2']):.4f} drift {np.round(np.sqrt(p2['ts']), 4)} smoothness {np.round(np.sqrt(p2['c2']), 3)} spread {np.round(np.sqrt(np.diag(p2['S'])), 3)} rmse {rm(p2, Zr, Zer):.4f}")
