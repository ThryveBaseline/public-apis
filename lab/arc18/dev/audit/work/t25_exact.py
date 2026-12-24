"""an outcome that is an exact function of the inputs (an identity such as y = x1 - x2, with or without a level of the subject's own): the errors and the registered log ratios"""
import numpy as np, math, sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
for own in (0, 1):
    g = np.random.default_rng(1); n, N, M = 30, 8, 12; X = g.uniform(0.5, 3.0, (n, N + M, 2)); o = np.tile(np.arange(N + M, dtype=float), (n, 1)); y = 0.8 * X[..., 0] - 0.5 * X[..., 1] + own * g.normal(0, 0.5, (n, 1))
    Xtr, Xte, otr, ote = X[:, :N], X[:, N:], o[:, :N], o[:, N:]; mu, sd = y[:, :N].mean(), y[:, :N].std(); ytr, yte = (y[:, :N] - mu) / sd, (y[:, N:] - mu) / sd; res = {}
    for form in ("OWN", "WITHIN", "RC", "ADD", "GAMM", "T18l", "T18"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); p, info = R.run(form, Xtr, otr, ytr, Xte, ote, 1)
            res[form] = float(np.sqrt(((p - yte) ** 2).mean()))
        except Exception as ex:
            res[form] = None; print("   ", form, "failed:", repr(ex)[:100])
    print(f"y = 0.8 x1 - 0.5 x2{' + level of the subject' if own else ''}, no noise: rmse " + "  ".join(f"{k} {v:.2e}" if v is not None else f"{k} failed" for k, v in res.items()))
    if res["T18"] is not None:
        print("     the registered advantage of T18 in this cell, log(rival / T18) with the analysis's floor of 1e-12: " + "  ".join(f"{k} {math.log(max(v, 1e-12) / max(res['T18'], 1e-12)):+.1f}" for k, v in res.items() if k not in ("T18", "T18l") and v is not None))
