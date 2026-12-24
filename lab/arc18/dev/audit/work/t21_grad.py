"""is the point the steps converge to a stationary point of the restricted likelihood?  numerical gradient at the long-run fixed point, and at the coded stopping point"""
import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
g = np.random.default_rng(11); n, N, M, d = 25, 6, 6, 2
X = g.uniform(0.5, 3.0, (n, N + M, d)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1)
y = np.sin(2 * X[..., 0]) + 0.4 * X[..., 1] + g.normal(0, 0.5, (n, 1)) + g.normal(0, 0.3, (n, 1)) * (X[..., 0] - 1.75) + g.normal(0, 0.15, (n, N + M)) + 0.15 * np.cumsum(g.normal(0, 1, (n, N + M)), 1)
Xtr, Xte, otr, ote, ytr = X[:, :N], X[:, N:], o[:, :N], o[:, N:], y[:, :N]; ytr = (ytr - ytr.mean()) / ytr.std()
cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2))
def grad(Z, blocks, p):
    S, s2, ts, c2 = p["S"], p["s2"], p["ts"], p["c2"]; L = np.linalg.cholesky(S); k = len(S); out = {}; h = 1e-5
    f = lambda S_, s2_, ts_, c2_: crit(Z, blocks, A, Gs, ytr, S_, s2_, ts_, c2_)[0]
    out["log s2"] = (f(S, s2 * math.exp(h), ts, c2) - f(S, s2 * math.exp(-h), ts, c2)) / (2 * h)
    for j in range(len(ts)):
        if ts[j] > 1e-12:
            tp = list(ts); tm = list(ts); tp[j] *= math.exp(h); tm[j] *= math.exp(-h); out[f"log t{j + 1}"] = (f(S, s2, tp, c2) - f(S, s2, tm, c2)) / (2 * h)
        else:
            tp = list(ts); tp[j] = 1e-6; out[f"t{j + 1} at 0, J(1e-6)-J(0)"] = f(S, s2, tp, c2) - f(S, s2, ts, c2)
    for j in range(len(c2)):
        cp = list(c2); cm = list(c2); cp[j] *= math.exp(h); cm[j] *= math.exp(-h); out[f"log c{j + 1}"] = (f(S, s2, ts, cp) - f(S, s2, ts, cm)) / (2 * h)
    gl = []
    for a in range(k):
        for b in range(a + 1):
            Lp = L.copy(); Lm = L.copy(); Lp[a, b] += h; Lm[a, b] -= h; gl.append((f(Lp @ Lp.T, s2, ts, c2) - f(Lm @ Lm.T, s2, ts, c2)) / (2 * h))
    out["max |dJ/dL| (S = LL')"] = float(np.abs(gl).max())
    return {k_: float(f"{v:.2g}") for k_, v in out.items()}
for name, Z, Ze, blocks in cand:
    if name not in ("line", "f(x1)", "f(log(x1/x2))"):
        continue
    p = F.fit(Z, blocks, A, Gs, ytr); pl = run(Z, blocks, A, Gs, ytr, iters=60000, tol=1e-10, keepgoing=True)
    print(name, "| coded stop: J", round(p["J"], 4), grad(Z, blocks, p)); print("     | long run (", pl["iters"], "steps): J", round(pl["J"], 4), grad(Z, blocks, pl))
