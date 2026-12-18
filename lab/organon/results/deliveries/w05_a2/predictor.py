"""Predictor for the Hask rotor store.

Mechanism (all numbers estimated from experiments, stored in params.json):
  hidden state: rotor speed w (read as whine) and winding heat h (0 at reset).
  w' = w + G*feed*(1 - w/Wd) - mu*w - c*max(0, w - Ws) - kap*tap*w
  yield = ky * tap * w'^2 / (1 + h)
  h' = h*(1 - k0 - k1*vent) + al * tap * w'^2 / (1 + h)
The start speed w0 differs between runs; it is estimated from the history.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    _P = json.load(_f)


def _simulate(u, w, h):
    """Run the mechanism from state (w, h). Returns readings and the final state."""
    P = _P
    out = np.zeros((len(u), 2))
    for t in range(len(u)):
        f, tap, vent = float(u[t][0]), float(u[t][1]), float(u[t][2])
        eff = 1.0 / (1.0 + h)
        wn = (w + P["G"] * f * (1.0 - w / P["Wd"]) - P["mu"] * w
              - P["c"] * max(0.0, w - P["Ws"]) - P["kap"] * tap * w)
        wn = max(wn, 0.0)
        raw = tap * wn * wn
        out[t, 0] = wn
        out[t, 1] = P["ky"] * raw * eff
        h = h * max(0.0, 1.0 - P["k0"] - P["k1"] * vent) + P["al"] * raw * eff
        w = wn
    return out, w, h


def _cost(w0, hu, hy):
    P = _P
    sim, _, _ = _simulate(hu, w0, 0.0)
    sw = P["sw_rel"] * np.abs(hy[:, 0]) + P["sw_abs"]
    sy = P["sy_abs"] + P["sy_rel"] * np.abs(hy[:, 1])
    r = ((sim[:, 0] - hy[:, 0]) / sw) ** 2 + ((sim[:, 1] - hy[:, 1]) / sy) ** 2
    prior = ((w0 - P["w0_mean"]) / P["w0_sd"]) ** 2
    return float(r.sum() + prior)


def _estimate_w0(hu, hy):
    """Least-squares start speed: coarse grid, then golden-section refinement."""
    grid = np.linspace(0.0, 16.0, 81)
    costs = [_cost(g, hu, hy) for g in grid]
    i = int(np.argmin(costs))
    lo = grid[max(i - 1, 0)]
    hi = grid[min(i + 1, len(grid) - 1)]
    gr = (np.sqrt(5.0) - 1.0) / 2.0
    a, b = lo, hi
    c1 = b - gr * (b - a)
    c2 = a + gr * (b - a)
    f1, f2 = _cost(c1, hu, hy), _cost(c2, hu, hy)
    for _ in range(40):
        if f1 < f2:
            b, c2, f2 = c2, c1, f1
            c1 = b - gr * (b - a)
            f1 = _cost(c1, hu, hy)
        else:
            a, c1, f1 = c1, c2, f2
            c2 = a + gr * (b - a)
            f2 = _cost(c2, hu, hy)
    return 0.5 * (a + b)


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    if len(hu) == 0:
        w, h = _P["w0_mean"], 0.0
    else:
        w0 = _estimate_w0(hu, hy)
        _, w, h = _simulate(hu, w0, 0.0)
    out, _, _ = _simulate(fu, w, h)
    return out
