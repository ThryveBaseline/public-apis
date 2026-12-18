"""Predictor for the sky-lichen terrace world.

Mechanism (all numbers in params.json were estimated from experiments and logs):
  mat M starts each run at the terrace's own capacity K (hidden, differs per run)
  sheen_t = M_t                                   (dawn reading, before grazing)
  milk_t  = herd*M / (A + B*M + D*herd)           (chime has no effect)
  moisture W_t = lam*W_{t-1} + mist_t             (W starts at 0)
  M_{t+1} = M_t - c*milk_t + (r0 + r1*W_t/(1+iw0*W_t)) * M_t * (1 - M_t/K)
K is estimated from the noisy first half of the run by least squares.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    P = json.load(_f)


def simulate(K, U):
    """K: (n,) capacities, U: (T, 3) controls. Returns milk (n, T), sheen (n, T)."""
    K = np.atleast_1d(np.asarray(K, float))
    U = np.asarray(U, float).reshape(-1, 3)
    T = U.shape[0]
    M = K.copy()
    W = 0.0
    milk = np.zeros((len(K), T))
    sheen = np.zeros((len(K), T))
    for t in range(T):
        H, mist = max(U[t, 0], 0.0), max(U[t, 1], 0.0)
        Mp = np.maximum(M, 1e-9)
        sheen[:, t] = M
        intake = H * Mp / (P["A"] + P["B"] * Mp + P["D"] * H)
        milk[:, t] = intake
        W = P["lam"] * W + mist
        r = P["r0"] + P["r1"] * W / (1.0 + P["iw0"] * W)
        M = Mp - P["c"] * intake + r * Mp * (1.0 - Mp / K)
    return milk, sheen


def _cost(Ks, hu, hy):
    milk, sheen = simulate(Ks, hu)
    sm2 = P["milk_abs"] ** 2 + (P["milk_rel"] * milk) ** 2
    j = ((sheen - hy[None, :, 1]) ** 2).sum(axis=1) / P["sheen_sd"] ** 2
    j += ((milk - hy[None, :, 0]) ** 2 / sm2).sum(axis=1)
    return j


def estimate_K(hu, hy):
    hu = np.asarray(hu, float).reshape(-1, 3)
    hy = np.asarray(hy, float).reshape(-1, 2)
    if len(hu) == 0:
        return float(P["K_mean"])
    lo, hi = P["K_lo"], P["K_hi"]
    for _ in range(4):
        grid = np.linspace(lo, hi, 41)
        j = _cost(grid, hu, hy)
        i = int(np.argmin(j))
        step = grid[1] - grid[0]
        lo, hi = max(P["K_lo"], grid[i] - step), min(P["K_hi"], grid[i] + step)
    return float(grid[i])


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    K = estimate_K(hu, hist_y)
    milk, sheen = simulate([K], np.concatenate([hu, fu], axis=0))
    k = len(hu)
    return np.column_stack([milk[0, k:], sheen[0, k:]])
