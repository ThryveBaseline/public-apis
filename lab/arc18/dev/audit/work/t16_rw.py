"""a small synthetic witness for the one-part drift: a plane in two inputs plus each subject's own random walk along time.
30 subjects, 20 occasions, windows of 8 at random places, three draws. GAMM as coded; GAMM with the learner's two-part drift; the learner's line."""
import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glib import *
out = []
for seed in (1, 2, 3):
    g = np.random.default_rng(seed); n, T, N = 30, 20, 8
    t = np.tile(np.arange(T, dtype=float), (n, 1)); X = g.uniform(0.5, 3.0, (n, T, 2)); y = 0.8 * X[..., 0] - 0.5 * X[..., 1] + g.normal(0, 0.5, (n, 1)) + np.cumsum(g.normal(0, 0.3, (n, T)), 1) + g.normal(0, 0.1, (n, T))
    s = g.integers(0, T - N + 1, n); tr = (np.arange(T)[None] >= s[:, None]) & (np.arange(T)[None] < s[:, None] + N); pick = lambda a, m: a[m].reshape((n, -1) + a.shape[2:])
    Xtr, Xte, otr, ote = pick(X, tr), pick(X, ~tr), pick(t, tr), pick(t, ~tr); mu, sd = pick(y, tr).mean(), pick(y, tr).std(); ytr, yte = (pick(y, tr) - mu) / sd, (pick(y, ~tr) - mu) / sd
    rm = lambda p: float(np.sqrt(((p - yte) ** 2).mean())); Z, Ze, _, _ = F.coords(Xtr, Xte); mo, so = float(otr.mean()), float(otr.std()); oz, oze = (otr - mo) / so, (ote - mo) / so
    r = {"RC": rm(R.run("RC", Xtr, otr, ytr, Xte, ote, seed)[0]), "GAMM as coded": rm(R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed)[0])}
    m2 = setup(Z, oz, Ze, oze, parts=(1, 2)); r["GAMM, two-part drift"] = rm(gpred(m2, grun(m2, ytr))); r["T18l"] = rm(R.run("T18l", Xtr, otr, ytr, Xte, ote, seed)[0]); r["T18"] = rm(R.run("T18", Xtr, otr, ytr, Xte, ote, seed)[0]); out.append(r)
    print(seed, {k: round(v, 3) for k, v in r.items()}, flush=True)
print("advantage of T18 over GAMM as coded:", round(float(np.mean([math.log(r["GAMM as coded"] / r["T18"]) for r in out])), 3), "| over GAMM with the two-part drift:", round(float(np.mean([math.log(r["GAMM, two-part drift"] / r["T18"]) for r in out])), 3))
