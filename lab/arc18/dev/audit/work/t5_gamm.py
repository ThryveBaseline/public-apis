import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glib import *
g = np.random.default_rng(5)
for d in (2, 3):
    n, N, M = 9, 7, 6
    X = g.uniform(0.5, 3.0, (n, N + M, d)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1)
    y = np.sin(2 * X[..., 0]) + 0.4 * X[..., 1] * X[..., 0] + g.normal(0, 0.5, (n, 1)) + g.normal(0, 0.2, (n, N + M)) + 0.1 * np.cumsum(g.normal(0, 1, (n, N + M)), 1)
    Xtr, Xte, otr, ote, ytr = X[:, :N], X[:, N:], o[:, :N], o[:, N:], y[:, :N]; ytr = (ytr - ytr.mean()) / ytr.std()
    Z, Ze, _, _ = F.coords(Xtr, Xte); mo, so = float(otr.mean()), float(otr.std()); oz, oze = (otr - mo) / so, (ote - mo) / so
    m = setup(Z, oz, Ze, oze); k = d + 1
    # replica against the coded function
    info = {}; pc = R.gamm(Z, oz, ytr, Ze, oze, info=info); pr = grun(m, ytr); print(f"d {d}: q {m['q']} rank {m['rank']}; replica max |pred diff| {np.abs(gpred(m, pr) - pc).max():.2e}; steps coded {info['steps']} replica {pr['steps']}; rank of Sl numerically {np.linalg.matrix_rank(sum(m['Ss']))}")
    diffs = []; bad = {w: 0 for w in ("S", "mm", "lam", "all")}; worst = {w: 0.0 for w in bad}
    for trial in range(25):
        L = g.normal(0, 0.5, (k, k)); S = L @ L.T + 0.05 * np.eye(k); s2 = float(np.exp(g.normal(-2, 1))); ts = [float(np.exp(g.normal(-3, 1.5)))]; lam = [float(np.exp(g.normal(0, 2.5))) for _ in range(d)]
        ll, w = gcrit(m, ytr, S, s2, ts, lam)
        if trial < 5:
            diffs.append(ll - gbrute(m, ytr, S, s2, ts, lam))
        for lab, which in (("S", ("S",)), ("mm", ("s2", "ts")), ("lam", ("lam",)), ("all", ("S", "s2", "ts", "lam"))):
            S1, s21, ts1, lam1 = gstep(m, ytr, S, s2, ts, lam, w, which); l1, _ = gcrit(m, ytr, S1, s21, ts1, lam1)
            if l1 < ll - 1e-7:
                bad[lab] += 1; worst[lab] = min(worst[lab], l1 - ll)
    print(f"   ll - brute REML at 5 random parameter values: {np.round(diffs, 5)} (spread {np.ptp(diffs):.1e})")
    print(f"   decreases of ll after one step from 25 random states: {bad}, worst {({k_: round(v, 3) for k_, v in worst.items()})}")
