"""the rival's grid with three inputs: is the gap of t12_misc.py (c) the grid? The same planted additive world with the rival at 5 knots an
input (as coded) and at 6; and a milder world (the planted check's own additive surface with a third, straight input)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
for lab, surf in (("strong curve, 1.2 sin(2.5 x1) + x2^2/6 - 0.3 x3", lambda X: 1.2 * np.sin(2.5 * X[..., 0]) + 0.5 * X[..., 1] ** 2 / 3 - 0.3 * X[..., 2]), ("milder curve, sin(2 x1) + x2^2/6 - 0.3 x3", lambda X: np.sin(2 * X[..., 0]) + 0.5 * X[..., 1] ** 2 / 3 - 0.3 * X[..., 2])):
    gw = np.random.default_rng(31); n, N, M = 40, 8, 12; X = gw.uniform(0.5, 3.0, (n, N + M, 3)); o = np.sort(gw.uniform(0, 10, (n, N + M)), 1); y = surf(X) + gw.normal(0, 0.5, (n, 1)) + gw.normal(0, 0.1, (n, N + M)); mu, sd = y[:, :N].mean(), y[:, :N].std(); y = (y - mu) / sd; res = {}
    for form, K in (("T18a", None), ("ADD", None), ("GAMM", 5)) + ((("GAMM", 6),) if lab.startswith("strong") else ()):
        t0 = time.time(); R.GK[3] = K or 5; p, info = R.run(form, X[:, :N], o[:, :N], y[:, :N], X[:, N:], o[:, N:], 1); R.GK[3] = 5; res[(form, K)] = rmse(p, y[:, N:]); print(f"{lab}: {form}{'' if K is None else f' with {K} knots an input'} error {res[(form, K)]:.4f} ({time.time() - t0:.0f}s)", flush=True)
    print(f"   log(GAMM as coded / T18a) = {math.log(res[('GAMM', 5)] / res[('T18a', None)]):+.3f}" + (f"; with 6 knots {math.log(res[('GAMM', 6)] / res[('T18a', None)]):+.3f}" if ("GAMM", 6) in res else ""))
