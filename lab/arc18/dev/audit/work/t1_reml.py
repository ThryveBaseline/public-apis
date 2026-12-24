import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
g = np.random.default_rng(3); n, N, M, d = 7, 6, 5, 2
X = g.uniform(0.5, 3.0, (n, N + M, d)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1)
y = np.sin(2 * X[..., 0]) + 0.4 * X[..., 1] + g.normal(0, 0.5, (n, 1)) + g.normal(0, 0.2, (n, N + M)) + 0.1 * np.cumsum(g.normal(0, 1, (n, N + M)), 1)
Xtr, Xte, otr, ote, ytr = X[:, :N], X[:, N:], o[:, :N], o[:, N:], y[:, :N]; ytr = (ytr - ytr.mean()) / ytr.std()
cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2))
print([c[0] for c in cand])
for name, Z, Ze, blocks in cand:
    diffs = []
    for trial in range(4):
        L = g.normal(0, 0.5, (3, 3)); S = L @ L.T + 0.05 * np.eye(3); s2 = float(np.exp(g.normal(-2, 1))); ts = [float(np.exp(g.normal(-3, 1))) for _ in Gs]; c2 = [float(np.exp(g.normal(0, 1.5))) for _ in blocks]
        J, w = crit(Z, blocks, A, Gs, ytr, S, s2, ts, c2); Jb, fit_b = brute(Z, blocks, A, Gs, ytr, S, s2, ts, c2); diffs.append(J - Jb)
        fitdiff = float(np.abs((Z @ w["th"]).reshape(-1) - 0).max())
    # rank of Z'Z + P
    q = Z.shape[-1]; P = np.zeros((q, q))
    for (lo, hi, Om) in blocks:
        P[lo:hi, lo:hi] = Om
    ZZ = np.einsum("niq,nir->qr", Z, Z) + P; ev = np.linalg.eigvalsh(ZZ)
    print(f"{name:16s} q {q:3d} J-brute per trial {np.round(diffs, 4)}  spread {np.ptp(diffs):.2e}  null dim of Z'Z+P: {(ev < 1e-9 * ev.max()).sum()}")
