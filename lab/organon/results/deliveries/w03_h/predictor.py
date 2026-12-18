"""Predictor for 'Kettle pools of the Asha vent field'.

Mechanism (all numbers fitted from experiments and logs, see params.json):
  heat   T <- T + a*(ember - T)            pool starts cold, T = 0
  cap    S = S0 + s*T                      most tint the water can hold
  drip   x~ = x + g*drip
  fume   f = phi * x~/(K + x~)             phi differs from pool to pool
  loss   x' = x~ - c*f
  if x' > S : the excess settles out (store p grows), tint = S
  else      : store gives back r = min(p, (k0 + k*churn)*(S - x'))
  store  p <- (p + excess - r)*(1 - dl)    a tenth of the store is lost each watch
veil does nothing.  phi is estimated from the first half of the episode.
"""
import json
import os

import numpy as np

_DEF = {"g": 3.0, "c": 1.5, "K": 9.0, "S0": 4.5, "s": 4.5, "a": 0.447, "k": 0.6,
        "k0": 0.062, "dl": 0.1, "phi_mean": 2.85, "phi_sd": 0.6,
        "sx": 0.083, "sf0": 0.008, "sf1": 0.04}


def _load():
    p = dict(_DEF)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as fh:
            got = json.load(fh)
        for key in p:
            if key in got and np.isfinite(float(got[key])):
                p[key] = float(got[key])
    except Exception:
        pass
    return p


_P = _load()


def _simulate(u, phi, P=_P):
    """u: (T, 4) controls. phi: (M,) candidate pool factors. Returns tint, fume of shape (M, T)."""
    u = np.asarray(u, float).reshape(-1, 4)
    phi = np.asarray(phi, float).ravel()
    n, m = len(u), len(phi)
    x = np.zeros(m)
    p = np.zeros(m)
    temp = 0.0
    tint = np.zeros((m, n))
    fume = np.zeros((m, n))
    for t in range(n):
        drip, ember, churn = u[t, 0], u[t, 1], u[t, 2]
        temp = temp + P["a"] * (ember - temp)
        cap = P["S0"] + P["s"] * temp
        xin = np.maximum(x + P["g"] * drip, 0.0)
        f = phi * xin / (P["K"] + xin)
        x1 = np.maximum(xin - P["c"] * f, 0.0)
        over = np.maximum(x1 - cap, 0.0)
        under = np.maximum(cap - x1, 0.0)
        r = np.minimum(p, (P["k0"] + P["k"] * churn) * under)
        p = (p + over - r) * (1.0 - P["dl"])
        x = x1 - over + r
        tint[:, t] = x
        fume[:, t] = f
    return tint, fume


def _loss(u, y, phi, P=_P):
    tint, fume = _simulate(u, phi, P)
    sf = np.sqrt(P["sf0"] ** 2 + P["sf1"] ** 2 * np.maximum(fume, 0.0))
    L = (((tint - y[None, :, 0]) / P["sx"]) ** 2).sum(1)
    L = L + (((fume - y[None, :, 1]) / sf) ** 2 + 2.0 * np.log(sf)).sum(1)
    return L + ((phi - P["phi_mean"]) / P["phi_sd"]) ** 2


def estimate_phi(hist_u, hist_y, P=_P):
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    if len(hu) == 0 or len(hy) != len(hu) or not np.all(np.isfinite(hy)):
        return P["phi_mean"]
    lo, hi = 0.8, 5.5
    best = P["phi_mean"]
    for _ in range(4):
        grid = np.linspace(lo, hi, 48)
        L = _loss(hu, hy, grid, P)
        L = np.where(np.isfinite(L), L, np.inf)
        j = int(np.argmin(L))
        best = float(grid[j])
        step = grid[1] - grid[0]
        lo, hi = max(0.05, best - 1.5 * step), best + 1.5 * step
    return best


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 4)
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    phi = estimate_phi(hu, hist_y)
    tint, fume = _simulate(np.vstack([hu, fu]), np.array([phi]))
    out = np.column_stack([tint[0, len(hu):], fume[0, len(hu):]])
    return np.where(np.isfinite(out), out, 0.0)
