"""ARC-04b development check: analytic gradients of model4b (GS, GF, TS, with both gate prices) against central
finite differences in float64; and model4b with kind G equals model4 with kind G to float precision.
python3 -s gradcheck4b.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import ad, model, model4, tasks4  # noqa: E402

rng = np.random.default_rng(3)
tok, xs, info = tasks4.mix3(4, 7, 0.5, rng)
info["kind"][:] = 2
F, ctx, flag, _ = tasks4b.record(info)
F = F.astype(np.float64); ctx = ctx.astype(np.float64)
worst = 0.0
for kind in ("GS", "GF", "TS"):
    P = model.init_params(56, 16, 4, 7, 0, f=np.float64)
    cfg, extra = model4b.make_cfg(kind, 16, np.float64)
    for p in extra:
        p.v = rng.normal(0, 0.3, p.v.shape)
    params = model.base_params(P) + extra

    def loss():
        lg, gl, gt = model4b.forward(P, tok, cfg, F, ctx, flag)
        l = ad.xent(lg, xs, np.ones(xs.shape))
        if gl:
            l = ad.add(l, ad.scale(model4.mean_all(gl), 0.3))
        if gt:
            l = ad.add(l, ad.scale(model4.mean_all(gt), 0.2))
        return l
    for p in params:
        p.g = None
    l = loss(); ad.backward(l)
    errs = []
    for p in params[-len(extra):] + params[:3]:
        flat = p.v.reshape(-1)
        for j in rng.choice(flat.size, min(4, flat.size), replace=False):
            old = flat[j]; e = 1e-6
            flat[j] = old + e; lp = float(loss().v); flat[j] = old - e; lm = float(loss().v); flat[j] = old
            num = (lp - lm) / (2 * e); an = float(p.g.reshape(-1)[j]) if p.g is not None else 0.0
            errs.append(abs(num - an) / max(1e-8, abs(num) + abs(an)))
    print(kind, "worst relative error %.2e" % max(errs), "checked", len(errs), "flag rows", int(flag.sum()))
    worst = max(worst, max(errs))
P = model.init_params(56, 16, 4, 7, 1, f=np.float64)
c4, e4 = model4.make_cfg("G", 16, np.float64); cb, eb = model4b.make_cfg("G", 16, np.float64)
for a, b in zip(e4, eb):
    a.v = rng.normal(0, 0.3, a.v.shape); b.v = a.v.copy()
assert len(e4) == len(eb)
l4 = model4.forward(P, tok, c4, F)[0].v; lb = model4b.forward(P, tok, cb, F, ctx, flag)[0].v
print("G reproduction max abs diff %.1e" % np.abs(l4 - lb).max())
print("WORST %.2e" % worst)
