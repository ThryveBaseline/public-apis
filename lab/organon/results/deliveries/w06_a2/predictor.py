"""Tessel ring crate predictor.

Mechanism (found by experiment):
  d    = collar - c0 - h            detuning from the ring's glow-peak mark
  L    = 1 / (1 + (d/W)^2)          resonance line
  P    = push^p * L                 absorbed drive
  glow = A * m * P                  A = ring brightness, m = wear (starts at 1)
  lean = d / sqrt(d^2 + W^2)
  h   <- h + a*push^q*L - (b0 + b1*sluice)*h     heat, starts at 0 (ring set down cold)
  m   <- m * exp(-k*push^r*L)                    wear
The vane does nothing. c0 and A differ from ring to ring; they are
estimated from the first half of the episode, then the law is run forward.
"""
import json
import os

import numpy as np

_DEF = {"W": 4.97996, "p": 2.0, "a": 1.74462, "q": 2.0, "b0": 0.35, "b1": 0.24822, "k": 0.04586, "r": 2.0,
        "c0_mean": 50.13413, "c0_sd": 2.6626, "A_mean": 8.12276, "A_sd": 1.09575,
        "sg_abs": 0.04, "sg_rel": 0.018, "sl": 0.0105}
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")) as _f:
        _P = dict(_DEF, **json.load(_f))
except Exception:
    _P = dict(_DEF)


def _sim(c0, u, P=_P):
    """Run the law for a vector of candidate c0. Returns glow/A and lean, shape (T, n)."""
    c0 = np.atleast_1d(np.asarray(c0, float))
    T = len(u)
    h = np.zeros_like(c0)
    m = np.ones_like(c0)
    B = np.zeros((T, len(c0)))
    Le = np.zeros((T, len(c0)))
    W = P["W"]
    for t in range(T):
        push, col, s = float(u[t][0]), float(u[t][1]), float(u[t][2])
        d = col - c0 - h
        L = 1.0 / (1.0 + (d / W) ** 2)
        B[t] = push ** P["p"] * m * L
        Le[t] = d / np.sqrt(d * d + W * W)
        h = h + P["a"] * push ** P["q"] * L - (P["b0"] + P["b1"] * s) * h
        m = m * np.exp(-P["k"] * push ** P["r"] * L)
    return B, Le


def _fit_ring(hu, hy, P=_P):
    """Best c0 and A for the history, by grid search on c0 with A in closed form."""
    if len(hu) == 0:
        return P["c0_mean"], P["A_mean"]
    yg, yl = hy[:, 0], hy[:, 1]
    wg = 1.0 / (P["sg_abs"] ** 2 + (P["sg_rel"] * np.abs(yg)) ** 2)
    wl = 1.0 / P["sl"] ** 2
    pa = 1.0 / P["A_sd"] ** 2

    def cost(c):
        B, Le = _sim(c, hu, P)
        A = ((wg[:, None] * B * yg[:, None]).sum(0) + pa * P["A_mean"]) / ((wg[:, None] * B * B).sum(0) + pa)
        J = (wg[:, None] * (A * B - yg[:, None]) ** 2).sum(0) + wl * ((Le - yl[:, None]) ** 2).sum(0)
        J = J + ((c - P["c0_mean"]) / P["c0_sd"]) ** 2 + pa * (A - P["A_mean"]) ** 2
        return J, A

    grid = np.arange(40.0, 60.0001, 0.1)
    J, A = cost(grid)
    best = grid[int(np.argmin(J))]
    for step in (0.01, 0.001):
        grid = best + np.arange(-12, 13) * step
        J, A = cost(grid)
        best = grid[int(np.argmin(J))]
    return float(best), float(A[int(np.argmin(J))])


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    fu = np.asarray(future_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    c0, A = _fit_ring(hu, hy)
    B, Le = _sim(c0, np.concatenate([hu, fu]))
    k = len(hu)
    return np.column_stack([A * B[k:, 0], Le[k:, 0]])
