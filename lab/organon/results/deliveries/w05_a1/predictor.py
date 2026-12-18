"""Predictor for the Hask rotor store.

Mechanism found by experiment (all numbers are in params.json, fitted to 13 lab episodes):

  whine  w' = w + a*feed*(1 - w/wm) - c*w - d*tap*w - k*max(0, w - ws)
         a drive whose push falls with speed, light friction, a tap load in
         proportion to speed, and a strong extra loss above the whine ws.
  yield  y  = eta0 * tap * w'^2 * g(heat)       (heat before this beat's warming)
  heat   h' = h + q*source - (r0 + r1*vent)*h   (stone cold at reset)
         two equally good readings of the heat law are averaged:
         source = yield, g = 1/(1+h)   and   source = tap*w^2, g = 1/sqrt(1+h).
  hidden the rotor's starting whine differs from run to run. It is estimated
         from the whine readings of the first half of the run.
"""
import json
import os

import numpy as np

_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))
_A, _C, _D, _K, _WS, _WM = _P["w"]
_HEAT = _P["heat"]
_MU0, _SD0, _SIG = _P["w0_mean"], _P["w0_sd"], _P["w_noise"]


def _wstep(w, f, tp):
    w = w + _A * f * (1.0 - w / _WM) - _C * w - _D * tp * w - _K * max(0.0, w - _WS)
    return max(w, 0.0)


def _whine(w0, U):
    out = np.empty(len(U))
    w = w0
    for t in range(len(U)):
        w = _wstep(w, U[t, 0], U[t, 1])
        out[t] = w
    return out


def _yield(ws, U, model):
    eta0, q, r0, r1 = model["th"][:4]
    n = model["n"]
    by_yield = model["drive"] == "y"
    out = np.empty(len(U))
    h = 0.0
    for t in range(len(U)):
        tp, v = U[t, 1], U[t, 2]
        x = tp * ws[t] * ws[t]
        y = eta0 * x / (1.0 + max(h, 0.0)) ** n
        h = h + q * (y if by_yield else x) - (r0 + r1 * v) * h
        h = max(h, 0.0)
        out[t] = y
    return out


def _start(hu, hy):
    """Starting whine that best explains the whine readings of the history."""
    if len(hu) == 0:
        return _MU0
    obs = hy[:, 0]
    lam = (_SIG / (3.0 * _SD0)) ** 2          # a weak pull toward the usual starting level

    def cost(w0):
        return float(np.sum((_whine(w0, hu) - obs) ** 2) + lam * (w0 - _MU0) ** 2)

    grid = np.linspace(0.0, 18.0, 73)
    vals = [cost(g) for g in grid]
    i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    gr = 0.6180339887498949
    x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
    f1, f2 = cost(x1), cost(x2)
    for _ in range(40):
        if f1 < f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - gr * (hi - lo)
            f1 = cost(x1)
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + gr * (hi - lo)
            f2 = cost(x2)
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 3)
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    w0 = _start(hu, hy)
    U = np.vstack([hu, fu])
    ws = _whine(w0, U)
    ys = np.mean([_yield(ws, U, m) for m in _HEAT], axis=0)
    k = len(hu)
    return np.column_stack([ws[k:], ys[k:]])
