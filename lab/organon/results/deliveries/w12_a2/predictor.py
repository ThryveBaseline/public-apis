"""Senn Cross relay predictor.

Mechanism (all numbers estimated from experiments, stored in params.json):
  road   : feed reaches the relay desk exactly two turns later (road empty at reset)
  loop   : the side loop OPENS when the arriving batch a >= th_hi, CLOSES when a < th_lo,
           and keeps its previous state in between (closed at reset)
           open: X = a*(x0 + x1*shutter) leaves the desk stream, Y = a*(y0 + y1*shutter)
                 reaches the terminus the same turn, the rest is lost
  desk   : backlog B (hidden, drawn at reset) + arrivals; cleared = min(B, c1*hands**p)
  terminus  = cleared + Y
  staleness = s0 + backlog_after_clearing / capacity
The hidden opening backlog is fitted to the first half of the episode.
"""
import json
import os

import numpy as np

_DEF = {"c1": 2.2, "p": 0.75, "x0": 0.0, "x1": 0.9, "y0": -0.01, "y1": 0.558, "s0": 0.8,
        "th_hi": 6.94, "th_lo": 3.48, "b0_prior": 2.9}
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")) as _f:
        P = dict(_DEF, **json.load(_f))
except Exception:
    P = dict(_DEF)


def simulate(U, B0=0.0, state=None):
    """Run the mechanism. Returns readings (T,2) and the final state (B, road, open)."""
    if state is None:
        B, road, op = float(B0), [0.0, 0.0], False
    else:
        B, road, op = float(state[0]), list(state[1]), bool(state[2])
    U = np.asarray(U, float).reshape(-1, 3)
    out = np.zeros((len(U), 2))
    for t in range(len(U)):
        f, h, s = U[t]
        a = road.pop(0)
        road.append(float(f))
        if a >= P["th_hi"]:
            op = True
        elif a < P["th_lo"]:
            op = False
        if op:
            X = min(max(a * (P["x0"] + P["x1"] * s), 0.0), a)
            Yd = min(max(a * (P["y0"] + P["y1"] * s), 0.0), X)
        else:
            X = Yd = 0.0
        c = P["c1"] * max(h, 1e-6) ** P["p"]
        Q = B + a - X
        cl = min(Q, c)
        B = Q - cl
        out[t, 0] = cl + Yd
        out[t, 1] = P["s0"] + B / c
    return out, (B, road, op)


def _weights(Y):
    return np.stack([1.0 / (0.04 + 0.025 * np.abs(Y[:, 0])),
                     1.0 / (0.065 + 0.03 * np.abs(Y[:, 1]))], axis=1)


def fit_backlog(hu, hy):
    """Hidden opening backlog that best explains the observed first half."""
    if len(hu) == 0:
        return P["b0_prior"]
    W = _weights(hy)

    def loss(b):
        S, _ = simulate(hu, b)
        return float((((S - hy) * W) ** 2).sum())

    grid = np.linspace(0.0, 9.0, 37)
    vals = [loss(b) for b in grid]
    i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    for _ in range(40):
        m1, m2 = lo + 0.382 * (hi - lo), lo + 0.618 * (hi - lo)
        if loss(m1) < loss(m2):
            hi = m2
        else:
            lo = m1
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    b0 = fit_backlog(hu, hy)
    _, state = simulate(hu, b0)
    out, _ = simulate(fu, state=state)
    return out
