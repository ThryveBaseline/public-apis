"""does the drift continue a subject's own straight trend along the order value beyond the window? 40 subjects, 20 occasions, window = 8 in the middle or at the start;
y = level_i + slope_i * t + noise 0.05, two inputs unrelated to y. Reference: each subject's own least-squares line in t."""
import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glib import *
g = np.random.default_rng(7); n, T, N = 40, 20, 8
t = np.tile(np.arange(T, dtype=float), (n, 1)); X = g.normal(0, 1, (n, T, 2)); y = g.normal(0, 1, (n, 1)) + g.normal(0.0, 0.15, (n, 1)) * t + g.normal(0, 0.05, (n, T))
for start in (0, 6):
    tr = np.zeros(T, bool); tr[start:start + N] = True; mu, sd = y[:, tr].mean(), y[:, tr].std(); ytr, yte = (y[:, tr] - mu) / sd, (y[:, ~tr] - mu) / sd; Xtr, Xte, otr, ote = X[:, tr], X[:, ~tr], t[:, tr], t[:, ~tr]
    rm = lambda p: float(np.sqrt(((p - yte) ** 2).mean()))
    ref = np.stack([np.polyval(np.polyfit(otr[i], ytr[i], 1), ote[i]) for i in range(n)])
    res = {"own line in t (reference)": rm(ref)}
    for form in ("OWN", "RC", "GAMM", "T18l"):
        res[form] = rm(R.run(form, Xtr, otr, ytr, Xte, ote, 1)[0])
    for parts, lab in (((2,), "learner's line, integrated random walk only"), ((1,), "learner's line, random walk only"), ((), "learner's line, no drift")):
        res[lab] = rm(F.tool(Xtr, ytr, Xte, otr, ote, 1, only="line", parts=parts)[0])
    # the same learner with the order value given a level-and-slope of its own (the drift's null space kept, with a fitted spread)
    cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2)); mo, so = otr.mean(), otr.std(); A2 = np.concatenate([A, ((otr - mo) / so)[..., None]], -1); Ae2 = np.concatenate([Ae, ((ote - mo) / so)[..., None]], -1)
    p = F.fit(A, [], A2, Gs, ytr); res["learner's line with a slope of its own along the order value"] = rm(F.evaluate(p, A, A2, Gs, ytr, Ae, Ae2, Ges)[1])
    print(f"window at occasions {start}..{start + N - 1}: " + "; ".join(f"{k} {v:.3f}" for k, v in res.items()))
