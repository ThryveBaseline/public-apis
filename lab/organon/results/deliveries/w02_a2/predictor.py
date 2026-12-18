"""Predictor for the sky-lichen terrace world.

Mechanism (all numbers estimated from experiments, stored in params.json):
  state B  = lichen mat (what `sheen` reads at dawn), B_0 = K (hidden, per terrace)
  state W  = stored moisture, W_0 = 0, W <- W + kap * (mist - W) each night
  intake   = a * herd * B / (1 + c * herd + d * B)
  milk     = e * intake
  B_next   = B - intake + (r0 + r1 * W / (1 + W / m0)) * B * (1 - B / K)
  chime does nothing.
K is estimated from the noisy first half of the episode, then the mechanism is
run forward over the future controls.
"""
import json
import os

import numpy as np

_P = None


def _params():
    global _P
    if _P is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")) as f:
            _P = json.load(f)
    return _P


def _run(p, K, U, B=None, W=0.0):
    """Simulate. Returns predictions [milk, sheen] per step and the end state."""
    a, c, d, e = p["a"], p["c"], p["d"], p["e"]
    r0, r1, m0, kap = p["r0"], p["r1"], p["m0"], p["kap"]
    if B is None:
        B = K
    out = np.zeros((len(U), 2))
    for t in range(len(U)):
        h, m = max(float(U[t][0]), 0.0), max(float(U[t][1]), 0.0)
        Bc = max(B, 0.0)
        I = min(a * h * Bc / (1.0 + c * h + d * Bc), Bc)
        out[t, 0] = e * I
        out[t, 1] = B
        W = W + kap * (m - W)
        r = r0 + r1 * W / (1.0 + W / m0)
        B = max(B - I + r * B * (1.0 - B / K), 0.0)
    return out, B, W


def _loss(p, K, hu, hy):
    pred, _, _ = _run(p, K, hu)
    vm = p["m_add"] ** 2 + (p["m_mul"] * pred[:, 0]) ** 2
    vs = p["s_sd"] ** 2
    prior = ((K - p["K_mean"]) / p["K_sd"]) ** 2
    return float(np.sum((pred[:, 0] - hy[:, 0]) ** 2 / vm) + np.sum((pred[:, 1] - hy[:, 1]) ** 2 / vs) + prior)


def _estimate_K(p, hu, hy):
    if len(hu) == 0:
        return p["K_mean"]
    grid = np.linspace(p["K_lo"], p["K_hi"], 61)
    vals = [_loss(p, K, hu, hy) for K in grid]
    i = int(np.argmin(vals))
    lo = grid[max(i - 1, 0)]
    hi = grid[min(i + 1, len(grid) - 1)]
    g = (np.sqrt(5.0) - 1.0) / 2.0
    x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
    f1, f2 = _loss(p, x1, hu, hy), _loss(p, x2, hu, hy)
    for _ in range(40):
        if f1 < f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - g * (hi - lo)
            f1 = _loss(p, x1, hu, hy)
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + g * (hi - lo)
            f2 = _loss(p, x2, hu, hy)
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    p = _params()
    fu = np.asarray(future_u, float).reshape(-1, 3)
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    K = _estimate_K(p, hu, hy)
    if len(hu):
        _, B, W = _run(p, K, hu)
    else:
        B, W = K, 0.0
    out, _, _ = _run(p, K, fu, B=B, W=W)
    return out
