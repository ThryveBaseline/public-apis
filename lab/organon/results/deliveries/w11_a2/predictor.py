"""Ostrel sink predictor.

Mechanism: a tank of volume V starts every shift at V0.  Each bell
    tail = kappa * gate**alpha * (V/V0)**b1      (kappa hidden, redrawn each shift)
    side = s0 * (V/V0)**b2
    V   <- V + pump - tail - side                (readings show the state before the update)
The rake does nothing.  kappa is estimated from the first half of the shift.
"""
import json
import os

import numpy as np

_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))


def _sim(kappa, u):
    V0, b1, s0, b2, al = _P["V0"], _P["b1"], _P["s0"], _P["b2"], _P["alpha"]
    V = V0
    out = np.zeros((len(u), 2))
    for t in range(len(u)):
        x = max(V, 0.0) / V0
        tail = kappa * max(u[t, 1], 0.0) ** al * x ** b1
        side = s0 * x ** b2
        out[t, 0], out[t, 1] = tail, side
        V = V + u[t, 0] - tail - side
    return out


def _cost(kappa, hu, hy):
    yh = _sim(kappa, hu)
    sd_t = np.sqrt(_P["na_tail"] ** 2 + (_P["nb_tail"] * yh[:, 0]) ** 2)
    sd_s = np.sqrt(_P["na_side"] ** 2 + (_P["nb_side"] * yh[:, 1]) ** 2)
    c = np.sum(((hy[:, 0] - yh[:, 0]) / sd_t) ** 2) + np.sum(((hy[:, 1] - yh[:, 1]) / sd_s) ** 2)
    return c + ((kappa - _P["kappa_mean"]) / _P["kappa_sd"]) ** 2


def _kappa(hu, hy):
    if len(hu) == 0:
        return _P["kappa_mean"]
    grid = np.linspace(0.3, 5.0, 95)
    costs = [_cost(k, hu, hy) for k in grid]
    i = int(np.argmin(costs))
    a, b = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    gr = 0.6180339887498949
    c, d = b - gr * (b - a), a + gr * (b - a)
    fc, fd = _cost(c, hu, hy), _cost(d, hu, hy)
    for _ in range(40):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = _cost(c, hu, hy)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = _cost(d, hu, hy)
    return 0.5 * (a + b)


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    kappa = _kappa(hu, hy)
    full = _sim(kappa, np.concatenate([hu, fu], axis=0))
    return full[len(hu):]
