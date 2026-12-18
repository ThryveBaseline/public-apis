"""ARC-04 development check: analytic gradients of model4 (every arm, with both gate prices) against central finite
differences, in float64. python3 -s gradcheck4.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model4  # noqa: E402
import ad, model, tasks4  # noqa: E402

rng = np.random.default_rng(3)
tok, xs, info = tasks4.mix3(3, 6, 0.35, rng)
F = tasks4.features(tasks4.tool(info)[0]).astype(np.float64)
worst = 0.0
for kind in ("R", "T", "RT", "G"):
    P = model.init_params(56, 16, 4, 7, 0, f=np.float64)
    cfg, extra = model4.make_cfg(kind, 16, np.float64)
    if kind == "G":
        for route in ("loop", "tool"):
            cfg[route]["gate"]["W"].v = rng.normal(0, 0.3, (16, 1)); cfg[route]["gate"]["b"].v = np.array([0.3])
    if cfg["tool"] is not None:
        cfg["tool"]["W"].v = rng.normal(0, 0.3, (7, 16))
    params = model.base_params(P) + extra

    def loss():
        lg, gl, gt = model4.forward(P, tok, cfg, F)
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
    print(kind, "worst relative error %.2e" % max(errs), "checked", len(errs))
    worst = max(worst, max(errs))
print("WORST %.2e" % worst)
