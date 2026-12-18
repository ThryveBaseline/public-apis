"""Predictor for the Asha kettle pools. Numpy and the standard library only.

Mechanism (all numbers are read from params.json, fitted from experiments):
  heat      T <- T + r (ember - T)            pool starts cold, T = 0
  ceiling   S = s0 + s1 T                     most tint the water can hold
  inflow    C1 = C + a drip
  fume      F = h C1 / (K + C1)               h differs from pool to pool
  loss      C2 = C1 - F / c
  above S   the excess settles as crust P and tint is held at S
  below S   crust dissolves, d = min(P, phi (S - C2)), phi = phi0 + phi1 churn
  crust     P <- (1 - lam) P every watch
  veil      does nothing
The pool strength h is estimated from the first half of the run.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    _P = json.load(_f)


def _sim(h, U, state=(0.0, 0.0, 0.0)):
    p = _P
    C, T, P = state
    out = np.zeros((len(U), 2))
    for i in range(len(U)):
        drip, ember, churn = float(U[i][0]), float(U[i][1]), float(U[i][2])
        T = T + p["r"] * (ember - T)
        S = p["s0"] + p["s1"] * T
        C1 = max(C + p["a"] * drip, 0.0)
        fume = h * C1 / (p["K"] + C1)
        C2 = C1 - fume / p["c"]
        phi = min(max(p["phi0"] + p["phi1"] * churn, 0.0), 1.0)
        if C2 > S:
            P += C2 - S
            C2 = S
        else:
            d = min(P, phi * (S - C2))
            C2 += d
            P -= d
        P *= 1.0 - p["lam"]
        C = max(C2, 0.0)
        out[i, 0] = C
        out[i, 1] = fume
    return out, (C, T, P)


def _cost(h, U, Y, sig):
    p = _P
    yh, _ = _sim(h, U)
    r = (yh - Y) / sig
    return float((r ** 2).sum() + ((h - p["h_mean"]) / p["h_sd"]) ** 2)


def _sigma(h, U):
    """Reading noise grows a little with the level of the reading."""
    p = _P
    yh, _ = _sim(h, U)
    return np.column_stack([p["sig_tint0"] + p["sig_tint1"] * yh[:, 0],
                            p["sig_fume0"] + p["sig_fume1"] * yh[:, 1]])


def _fit_h(U, Y):
    p = _P
    if len(U) == 0:
        return p["h_mean"]
    h = p["h_mean"]
    for _ in range(2):                      # second pass uses noise levels from the first
        sig = _sigma(h, U)
        grid = np.linspace(p["h_lo"], p["h_hi"], 41)
        costs = [_cost(g, U, Y, sig) for g in grid]
        i = int(np.argmin(costs))
        lo = grid[max(i - 1, 0)]
        hi = grid[min(i + 1, len(grid) - 1)]
        gr = (np.sqrt(5.0) - 1.0) / 2.0
        x1 = hi - gr * (hi - lo)
        x2 = lo + gr * (hi - lo)
        f1, f2 = _cost(x1, U, Y, sig), _cost(x2, U, Y, sig)
        for _ in range(28):
            if f1 < f2:
                hi, x2, f2 = x2, x1, f1
                x1 = hi - gr * (hi - lo)
                f1 = _cost(x1, U, Y, sig)
            else:
                lo, x1, f1 = x1, x2, f2
                x2 = lo + gr * (hi - lo)
                f2 = _cost(x2, U, Y, sig)
        h = 0.5 * (lo + hi)
    return h


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    fu = np.asarray(future_u, float).reshape(-1, 4)
    h = _fit_h(hu, hy)
    _, state = _sim(h, hu)
    out, _ = _sim(h, fu, state)
    return out
