import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
g = np.random.default_rng(3); n, N, M, d = 7, 6, 5, 2
X = g.uniform(0.5, 3.0, (n, N + M, d)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1)
y = np.sin(2 * X[..., 0]) + 0.4 * X[..., 1] + g.normal(0, 0.5, (n, 1)) + g.normal(0, 0.2, (n, N + M)) + 0.1 * np.cumsum(g.normal(0, 1, (n, N + M)), 1)
Xtr, Xte, otr, ote, ytr = X[:, :N], X[:, N:], o[:, :N], o[:, N:], y[:, :N]; ytr = (ytr - ytr.mean()) / ytr.std()
cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2))
for name, Z, Ze, blocks in cand:
    tr = []; p = F.fit(Z, blocks, A, Gs, ytr, trace=tr); mine = run(Z, blocks, A, Gs, ytr)
    same = np.allclose([t[1] for t in tr], mine["hist"], rtol=0, atol=1e-6)
    # single-step monotonicity from random states
    bad = {w: 0 for w in ("S", "mm", "c2", "all")}; worst = {w: 0.0 for w in bad}
    for trial in range(30):
        L = g.normal(0, 0.5, (3, 3)); S = L @ L.T + 0.05 * np.eye(3); s2 = float(np.exp(g.normal(-2, 1))); ts = [float(np.exp(g.normal(-3, 1.5))) for _ in Gs]; c2 = [float(np.exp(g.normal(0, 2))) for _ in blocks]
        J0, w = crit(Z, blocks, A, Gs, ytr, S, s2, ts, c2)
        for lab, which in (("S", ("S",)), ("mm", ("s2", "ts")), ("c2", ("c2",)), ("all", ("S", "s2", "ts", "c2"))):
            S1, s21, ts1, c21 = step(Z, blocks, A, Gs, ytr, S, s2, ts, c2, w, which); J1, _ = crit(Z, blocks, A, Gs, ytr, S1, s21, ts1, c21)
            if J1 < J0 - 1e-7:
                bad[lab] += 1; worst[lab] = min(worst[lab], J1 - J0)
    print(f"{name:16s} replica matches F.fit trace: {same}; iters {p['iters']} gain {p['gain']:.2e}; decreases in 30 random starts: {bad} worst {({k: round(v, 3) for k, v in worst.items()})}")
