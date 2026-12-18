"""Predictor for the Quillon ribbon lehr.

Mechanism (all numbers in params.json were estimated from experiments and logs):
  T_t     = a*T_{t-1} + (1-a)*(amb + gain*zone_power_t),  T_{-1} = T0      (pyrometer)
  f_t     = flux_feed_{t-2}                                (flux reaches the zone two stations late)
  theta   = tha + thb*base + dth*f_t                       (haze onset; base is the coil's own clean haze)
  D_t     = D_{t-1} + rho*max(T_t-theta,0)^p * (1 - D_{t-1}/Dmax)   (scorch, never heals)
  haze_t  = base*(1+D_t) + cf*f_t
  temper_t= kt*(T_t-Tq)*mist/(mist+m0)*(1-lam*D_t)
The coil's base haze is hidden; it is estimated from the first half of the episode.
"""
import json
import os

import numpy as np

_P = {"a": 0.6, "amb": 300.0, "gain": 600.0, "T0": 450.0, "dth": 88.0, "cf": 0.533,
      "kt": 0.08246, "Tq": 299.5, "m0": 0.3905, "lam": 0.1495, "rho": 0.004092, "p": 1.0,
      "Dmax": 4.019, "tha": 841.7, "thb": -108.6, "base_mean": 1.56, "base_sd": 0.32,
      "base_lo": 0.7, "base_hi": 3.0, "sd_haze": 0.07, "sd_temper": 0.5}
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")) as _f:
        _P.update(json.load(_f))
except Exception:
    pass


def _temps(P):
    out = np.zeros(len(P))
    x = _P["T0"]
    for i, p in enumerate(P):
        x = _P["a"] * x + (1.0 - _P["a"]) * (_P["amb"] + _P["gain"] * p)
        out[i] = x
    return out


def simulate(u, base):
    """Noise-free pyrometer, haze and temper for a control sequence and a coil base haze."""
    u = np.asarray(u, float).reshape(-1, 3)
    n = len(u)
    T = _temps(u[:, 0])
    M = u[:, 1]
    f = np.zeros(n)
    f[2:] = u[:n - 2, 2] if n > 2 else 0.0
    th0 = _P["tha"] + _P["thb"] * base
    D = 0.0
    out = np.zeros((n, 3))
    for t in range(n):
        dT = T[t] - th0 - _P["dth"] * f[t]
        if dT > 0.0:
            D = D + _P["rho"] * dT ** _P["p"] * max(1.0 - D / _P["Dmax"], 0.0)
            D = min(D, _P["Dmax"])
        out[t, 0] = T[t]
        out[t, 1] = base * (1.0 + D) + _P["cf"] * f[t]
        out[t, 2] = _P["kt"] * (T[t] - _P["Tq"]) * M[t] / (M[t] + _P["m0"]) * max(1.0 - _P["lam"] * D, 0.0)
    return out


def _cost(base, hu, hy):
    s = simulate(hu, base)
    sh = _P["sd_haze"] * np.sqrt(np.maximum(s[:, 1], 0.5))
    c = np.sum(((hy[:, 1] - s[:, 1]) / sh) ** 2) + np.sum(((hy[:, 2] - s[:, 2]) / _P["sd_temper"]) ** 2)
    return c + ((base - _P["base_mean"]) / (3.0 * _P["base_sd"])) ** 2


def estimate_base(hu, hy):
    hu = np.asarray(hu, float).reshape(-1, 3)
    hy = np.asarray(hy, float).reshape(-1, 3)
    if len(hu) == 0:
        return _P["base_mean"]
    grid = np.arange(_P["base_lo"], _P["base_hi"] + 1e-9, 0.02)
    costs = np.array([_cost(b, hu, hy) for b in grid])
    b0 = grid[int(np.argmin(costs))]
    fine = np.arange(b0 - 0.03, b0 + 0.0301, 0.002)
    costs = np.array([_cost(b, hu, hy) for b in fine])
    return float(fine[int(np.argmin(costs))])


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 3)
    base = estimate_base(hu, hy)
    full = simulate(np.concatenate([hu, fu]), base)
    return full[len(hu):]
