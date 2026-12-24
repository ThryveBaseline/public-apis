"""near-noiseless outcomes: do the ridge-held redundant directions break the learner?  planted worlds with the noise turned down"""
import numpy as np, math, sys, os, warnings, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib2 import *
import real18 as R, planted18 as PL
def world(kind, seed, noise, own, n=60, N=8, M=12):
    g = np.random.default_rng(seed); X = g.uniform(0.5, 3.0, (n, N + M, 2)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1); lev = g.normal(0, 0.5, (n, 1)); sl = g.normal(0, 0.2, (n, 1))
    y = PL.SURF[kind](X[..., 0], X[..., 1]) + own * (lev + sl * (X[..., 0] - 1.75)) + g.normal(0, noise, (n, N + M)); idx = np.argsort(g.random((n, N + M)), 1); tr, te = np.sort(idx[:, :N], 1), np.sort(idx[:, N:], 1)
    tk = lambda a, i: np.take_along_axis(a, i, 1); mu, sd = tk(y, tr).mean(), tk(y, tr).std()
    return np.take_along_axis(X, tr[..., None], 1), tk(o, tr), (tk(y, tr) - mu) / sd, np.take_along_axis(X, te[..., None], 1), tk(o, te), (tk(y, te) - mu) / sd
for kind, noise, own in [("plane", 0.0, 1), ("plane", 1e-3, 1), ("plane", 0.0, 0), ("additive", 0.0, 1), ("additive", 1e-3, 1), ("product", 0.0, 1), ("ratio", 1e-3, 1)]:
    Xtr, otr, ytr, Xte, ote, yte = world(kind, 1, noise, own); out = {}; t0 = time.time()
    for form in ("OWN", "RC", "GAMM", "T18l", "T18a", "T18s", "T18"):
        try:
            with warnings.catch_warnings(record=True) as wl:
                warnings.simplefilter("always"); p, info = R.run(form, Xtr, otr, ytr, Xte, ote, 1)
            out[form] = f"{float(np.sqrt(((p - yte) ** 2).mean())):.4f}" + (f" ({info.get('kind')}, steps {info.get('iters')}, last step {info.get('gain')}, noise {info.get('noise')})" if form.startswith("T18") else "") + (f" [{len(wl)} warnings: {str(wl[0].message)[:40]}]" if wl else "")
        except Exception as ex:
            out[form] = "FAILED " + repr(ex)[:80]
    try:
        p2, i2 = tool2(Xtr, ytr, Xte, otr, ote, 1); out["T18 in full rank"] = f"{float(np.sqrt(((p2 - yte) ** 2).mean())):.4f} ({i2['kind']})"
    except Exception as ex:
        out["T18 in full rank"] = "FAILED " + repr(ex)[:80]
    print(f"{kind}, noise {noise}, own level and slope {'on' if own else 'off'} ({time.time() - t0:.0f}s):"); [print(f"     {k}: {v}") for k, v in out.items()]; sys.stdout.flush()
