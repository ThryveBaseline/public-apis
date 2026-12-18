"""Quillon ribbon lehr predictor. Mechanistic model; numbers in params.json.

T_t   = T_{t-1} + a*(b0 + b1*power_t - T_{t-1}),  T_{-1} = x0          (pyrometer)
Tc_t  = c0 - c1*(base-1) + sf*flux_{t-2}                               (coil threshold, raised by flux)
X_t   = X_{t-1} + k*max(0, T_t - Tc_t)*(1 - X_{t-1})                   (irreversible haze fraction)
haze  = base*(1 + A*X_t) + cf*flux_{t-2}
temper= at*(T_t - T0)*mist/(mist+K)*(1 - c*X_t)
base is the coil's hidden resting haze; it is estimated from the first half of the run.
"""
import json
import os

import numpy as np

_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))


def _simulate(u, base, P=_P):
    u = np.asarray(u, float).reshape(-1, 3)
    n = len(u)
    T = np.zeros(n)
    X = np.zeros(n)
    F = np.zeros(n)
    x, prev = 0.0, P["x0"]
    if P.get("tcform", "lin") == "lin":
        tc0 = P["c0"] - P["c1"] * (base - 1.0)
    else:
        tc0 = P["c0"] - P["c1"] * np.log(base)
    for t in range(n):
        prev = prev + P["a"] * (P["b0"] + P["b1"] * u[t, 0] - prev)
        T[t] = prev
        F[t] = u[t - 2, 2] if t >= 2 else 0.0
        r = P["k"] * max(0.0, prev - tc0 - P["sf"] * F[t])
        x = x + min(r, 1.0) * (1.0 - x)
        X[t] = x
    m = u[:, 1]
    haze = base * (1.0 + P["A"] * X) + P["cf"] * F
    temper = P["at"] * (T - P["T0"]) * m / (m + P["K"]) * (1.0 - P["c"] * X)
    return np.column_stack([T, haze, temper])


def _fit_base(hu, hy, P=_P):
    if len(hu) == 0:
        return P["base_default"]
    h = hy[:, 1]
    best = (np.inf, P["base_default"])
    grid = np.linspace(0.5, 3.2, 136)
    for rnd in range(2):
        for b in grid:
            y = _simulate(hu, b, P)
            s = float((((h - y[:, 1]) / (P["s0"] + P["s1"] * y[:, 1])) ** 2).sum())
            s += ((b - P["base_default"]) / P["base_prior_sd"]) ** 2
            if s < best[0]:
                best = (s, b)
        grid = np.linspace(best[1] - 0.02, best[1] + 0.02, 41)
    return best[1]


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 3)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    base = _fit_base(hu, hy)
    y = _simulate(np.vstack([hu, fu]), base)
    return y[len(hu):]
