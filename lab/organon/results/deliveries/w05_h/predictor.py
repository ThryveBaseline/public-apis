"""Hask rotor store: mechanistic predictor.

State: rotor speed w (read as whine) and winding heat th (never read, cold at reset).
Each beat, in this order:
    w  <- w + a*feed*(1 - q*(w - 8)) - c*w - b*tap*w - s*max(w - wk, 0)
    yield = k * tap * w**2 / (1 + th)
    th <- th*(1 - r0 - r1*vent) + h*yield
The speed the yard crew left on the rotor is unknown at reset; it is fitted to the
first half of the episode (both gauges), then the law is run forward.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    P = json.load(_f)


def simulate(w0, U, th0=0.0):
    a, q, c, b, s, wk = P["a"], P["q"], P["c"], P["b"], P["s"], P["wk"]
    k, h, r0, r1 = P["k"], P["h"], P["r0"], P["r1"]
    w, th = float(w0), float(th0)
    out = np.zeros((len(U), 2))
    for t in range(len(U)):
        f, tp, v = float(U[t][0]), float(U[t][1]), float(U[t][2])
        w = w + a * f * (1.0 - q * (w - 8.0)) - c * w - b * tp * w - (s * (w - wk) if w > wk else 0.0)
        if w < 0.0:
            w = 0.0
        y = k * tp * w * w / (1.0 + th)
        th = th * (1.0 - r0 - r1 * v) + h * y
        if th < 0.0:
            th = 0.0
        out[t, 0] = w
        out[t, 1] = y
    return out


def _cost(w0, hu, hy):
    S = simulate(w0, hu)
    sy = np.sqrt(P["sy_abs"] ** 2 + (P["sy_rel"] * S[:, 1]) ** 2)
    sw = np.maximum(P["sw_rel"] * S[:, 0], P["sw_min"])
    return float((((S[:, 0] - hy[:, 0]) / sw) ** 2).sum() + (((S[:, 1] - hy[:, 1]) / sy) ** 2).sum())


def estimate_w0(hu, hy):
    """Least-squares fit of the speed before the first beat, by grid then golden section."""
    grid = np.linspace(0.5, 16.0, 63)
    costs = [_cost(g, hu, hy) for g in grid]
    i = int(np.argmin(costs))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    r = 0.6180339887498949
    x1, x2 = hi - r * (hi - lo), lo + r * (hi - lo)
    c1, c2 = _cost(x1, hu, hy), _cost(x2, hu, hy)
    for _ in range(40):
        if c1 < c2:
            hi, x2, c2 = x2, x1, c1
            x1 = hi - r * (hi - lo)
            c1 = _cost(x1, hu, hy)
        else:
            lo, x1, c1 = x1, x2, c2
            x2 = lo + r * (hi - lo)
            c2 = _cost(x2, hu, hy)
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 3)
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    if len(hu) == 0:
        return simulate(P["w0_mean"], fu)
    try:
        w0 = estimate_w0(hu, hy)
        out = simulate(w0, np.vstack([hu, fu]))[len(hu):]
        if np.all(np.isfinite(out)):
            return out
    except Exception:
        pass
    return simulate(P["w0_mean"], np.vstack([hu, fu]))[len(hu):]
