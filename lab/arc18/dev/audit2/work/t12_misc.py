"""(a) change 7: a candidate kind whose fit fails. (b) change 6: the control's exchange of inputs is a derangement. (c) the rival's grid with
three inputs (5 knots an input) against the learner's 16 knots, on one planted additive world."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
g = np.random.default_rng([10, 0]); a = null_fleet(g, 10); n = 10
F.fit = lambda Z, Oms, A, Gs, y, **k: (_ for _ in ()).throw(np.linalg.LinAlgError("forced")) if len(Oms) == 2 else ORIG_FIT(Z, Oms, A, Gs, y, **k)
p, info = F.tool(a[0], a[2], a[3], a[1], a[4], 1); print("(a) the additive kind's fit made to fail in the folds:", "kind", info["kind"], "| failed", info["failed"], "| margin", info["margin"], "candidates", info["candidates"], "| evidence keys", list(info["evidence"]), "| predictions finite", bool(np.isfinite(p).all()))
Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays("grunfeld", "spread", 3)
F.fit = lambda Z, Oms, A, Gs, y, **k: (_ for _ in ()).throw(FloatingPointError("forced")) if len(Oms) == 2 and len(A) == len(Xtr) else ORIG_FIT(Z, Oms, A, Gs, y, **k)
p, info = F.tool(Xtr, ytr, Xte, otr, ote, 3); print("    the chosen kind's fit made to fail on the whole fleet only (Grunfeld spread 3, where additive is chosen):", "kind", info["kind"], "| failed", info["failed"], "| evidence of additive", info["evidence"]["additive"], "| error", round(rmse(p, yte, ok), 4))
F.fit = lambda Z, Oms, A, Gs, y, **k: (_ for _ in ()).throw(ZeroDivisionError("forced")) if len(Oms) == 2 else ORIG_FIT(Z, Oms, A, Gs, y, **k)
try:
    F.tool(a[0], a[2], a[3], a[1], a[4], 1); print("    a failure of another type: tolerated")
except Exception as ex:
    print("    a failure of a type other than LinAlgError or FloatingPointError in one candidate fails the learner whole:", repr(ex))
F.fit = ORIG_FIT
orig_tool = F.tool; F.tool = lambda X, y, Xte, *a_, **k: ((X, Xte), {}); bad = 0; cycles = 0; tot = 0
for n_ in (2, 3, 5, 10, 18, 50):
    for seed in range(1, 201):
        X = np.tile(np.arange(n_, dtype=float)[:, None, None], (1, 8, 2)); X[..., 1] = np.arange(8)[None]; Xe = np.tile(np.arange(n_, dtype=float)[:, None, None], (1, 5, 2)); (Xn, Xen), _ = R.run("T18n", X, None, None, Xe, None, seed); who = Xn[:, 0, 0].astype(int); tot += 1
        bad += bool((who == np.arange(n_)).any() or sorted(who) != list(range(n_)) or (Xen[:, 0, 0].astype(int) != who).any() or any(sorted(Xn[i, :, 1]) != list(range(8)) for i in range(n_))); i = 0; seen = 0
        for _ in range(n_):
            i = who[i]; seen += 1
            if i == 0:
                break
        cycles += seen == n_
F.tool = orig_tool; print(f"(b) control inputs as real18.run builds them, {tot} draws over fleets of 2 to 50: a subject kept its own inputs, or the exchange was not a permutation, or the held-out inputs came from another subject than the window's, or the window was not a reordering: {bad}; one cycle through all subjects: {cycles}")
gw = np.random.default_rng(31); n, N, M = 40, 8, 12; X = gw.uniform(0.5, 3.0, (n, N + M, 3)); o = np.sort(gw.uniform(0, 10, (n, N + M)), 1); y = 1.2 * np.sin(2.5 * X[..., 0]) + 0.5 * X[..., 1] ** 2 / 3 - 0.3 * X[..., 2] + gw.normal(0, 0.5, (n, 1)) + gw.normal(0, 0.1, (n, N + M)); mu, sd = y[:, :N].mean(), y[:, :N].std(); y = (y - mu) / sd; res = {}
for form in ("ADD", "GAMM", "T18a", "T18l"):
    t0 = time.time(); p, info = R.run(form, X[:, :N], o[:, :N], y[:, :N], X[:, N:], o[:, N:], 1); res[form] = rmse(p, y[:, N:]); print(f"(c) planted additive world, three inputs, 40 subjects, noise {0.1 / sd:.3f} in scaled units: {form} error {res[form]:.4f} ({time.time() - t0:.0f}s) {info.get('smoothing', '')}", flush=True)
print(f"    log(GAMM / T18a) = {math.log(res['GAMM'] / res['T18a']):+.3f}; log(GAMM / ADD) = {math.log(res['GAMM'] / res['ADD']):+.3f}")
