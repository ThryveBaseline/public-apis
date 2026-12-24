"""the rival's grid with three inputs: error and time at 5, 6 and 7 knots an input on two planted additive worlds (the second check's) and on one real panel"""
import sys, os, time, math, json
import numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import real18 as R
rmse = lambda p, y: float(np.sqrt(np.mean((p - y) ** 2)))
for lab, surf in (("strong", lambda X: 1.2 * np.sin(2.5 * X[..., 0]) + 0.5 * X[..., 1] ** 2 / 3 - 0.3 * X[..., 2]), ("milder", lambda X: np.sin(2 * X[..., 0]) + 0.5 * X[..., 1] ** 2 / 3 - 0.3 * X[..., 2])):
    gw = np.random.default_rng(31); n, N, M = 40, 8, 12; X = gw.uniform(0.5, 3.0, (n, N + M, 3)); o = np.sort(gw.uniform(0, 10, (n, N + M)), 1); y = surf(X) + gw.normal(0, 0.5, (n, 1)) + gw.normal(0, 0.1, (n, N + M)); mu, sd = y[:, :N].mean(), y[:, :N].std(); y = (y - mu) / sd; res = {}
    for form, K in (("T18a", None), ("ADD", None), ("GAMM", 5), ("GAMM", 6), ("GAMM", 7)):
        t0 = time.time(); R.GK[3] = K or 5; p, info = R.run(form, X[:, :N], o[:, :N], y[:, :N], X[:, N:], o[:, N:], 1); res[(form, K)] = rmse(p, y[:, N:])
        print(f"{lab}: {form} {K or ''} error {res[(form, K)]:.4f} log vs T18a {math.log(res[(form, K)] / res[('T18a', None)]):+.3f} ({time.time() - t0:.0f}s) {info.get('steps', '')} {info.get('capped', '')}", flush=True)
