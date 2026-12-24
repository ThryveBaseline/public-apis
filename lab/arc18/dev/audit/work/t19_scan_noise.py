"""the additive world with the noise turned down: how the coded fit of the additive kind ends, and its evidence against the same model in full rank"""
import numpy as np, math, sys, os, warnings, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib2 import *
import real18 as R, planted18 as PL
def world(kind, seed, noise, n=60, N=8, M=12):
    g = np.random.default_rng(seed); X = g.uniform(0.5, 3.0, (n, N + M, 2)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1); lev = g.normal(0, 0.5, (n, 1)); sl = g.normal(0, 0.2, (n, 1))
    y = PL.SURF[kind](X[..., 0], X[..., 1]) + lev + sl * (X[..., 0] - 1.75) + g.normal(0, noise, (n, N + M)); idx = np.argsort(g.random((n, N + M)), 1); tr, te = np.sort(idx[:, :N], 1), np.sort(idx[:, N:], 1)
    tk = lambda a, i: np.take_along_axis(a, i, 1); mu, sd = tk(y, tr).mean(), tk(y, tr).std()
    return np.take_along_axis(X, tr[..., None], 1), tk(o, tr), (tk(y, tr) - mu) / sd, np.take_along_axis(X, te[..., None], 1), tk(o, te), (tk(y, te) - mu) / sd, sd
orig = F.fit; log = []
def spy(Z, blocks, A, Gs, y, iters=F.ITERS, tol=F.TOL_LL, trace=None):
    p = orig(Z, blocks, A, Gs, y, iters, tol, trace); log.append((Z.shape[-1], p["iters"], p["gain"])); return p
F.fit = spy
for noise in [float(x) for x in sys.argv[1:]]:
    Xtr, otr, ytr, Xte, ote, yte, sd = world("additive", 1, noise); log.clear(); t0 = time.time(); p, info = F.tool(Xtr, ytr, Xte, otr, ote, 1); rm = float(np.sqrt(((p - yte) ** 2).mean())); falls = [(q, it, g_) for q, it, g_ in log if g_ < 0]
    p2, i2 = tool2(Xtr, ytr, Xte, otr, ote, 1); rm2 = float(np.sqrt(((p2 - yte) ** 2).mean()))
    print(f"noise {noise} (in units of the fleet's spread {noise / sd:.4f}): coded took {info['kind']} rmse {rm:.4f}, {len(falls)} of {len(log)} fits stopped on a fall of J (steps {sorted(set(it for _, it, _ in falls))[:6]}, falls {[float(f'{g_:.2g}') for _, _, g_ in falls][:6]}) | full rank took {i2['kind']} rmse {rm2:.4f}")
    print(f"      evidence coded     {info['evidence']}"); print(f"      evidence full rank {i2['evidence']}", flush=True)
