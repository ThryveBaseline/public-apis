"""Predictor for the Tessel ring crate.

Mechanism (all numbers in params.json, estimated from experiments and logs):
  detuning   d_t = collar_t - c0 - h_t          (c0: resting mark of this ring, hidden)
  line       L_t = 1 / (1 + (d_t / w)^2)
  power      P_t = push_t^n * L_t
  glow_t     = G * e_t * P_t                    (G: quality of this ring, hidden)
  lean_t     = d_t / sqrt(d_t^2 + w^2)
  heat       h_{t+1} = h_t * (1 - b0 - b1 * sluice_t) + a * P_t,   h_0 = 0
  wear       e_{t+1} = e_t * exp(-k * P_t),                         e_0 = 1
The vane does nothing. c0 and G are fitted to the first half of the episode.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        PAR = json.load(_f)
except Exception:  # fall back to the values found in the lab
    PAR = {}
_DEF = {"w": 5.0185, "a": 1.7499, "b0": 0.3501, "b1": 0.2512, "k": 0.0453, "n": 2.0,
        "c0_mean": 50.0, "c0_sd": 2.5, "G_mean": 7.7, "G_sd": 1.5,
        "sg_rel": 0.018, "sg_abs": 0.04, "sl": 0.011}
for _k, _v in _DEF.items():
    PAR.setdefault(_k, _v)


def _simulate(u, c0, par=PAR):
    """Unit-quality glow shape (e_t * P_t) and lean for a control sequence from a cold ring."""
    u = np.asarray(u, float)
    T = len(u)
    shape = np.zeros(T)
    lean = np.zeros(T)
    w, a, b0, b1, k, n = par["w"], par["a"], par["b0"], par["b1"], par["k"], par["n"]
    h, e = 0.0, 1.0
    for t in range(T):
        p, col, s = u[t, 0], u[t, 1], u[t, 2]
        d = col - c0 - h
        L = 1.0 / (1.0 + (d / w) ** 2)
        P = max(p, 0.0) ** n * L
        shape[t] = e * P
        lean[t] = d / np.sqrt(d * d + w * w)
        h = h * max(1.0 - b0 - b1 * s, 0.0) + a * P
        e = e * np.exp(-k * P)
    return shape, lean


def _fit_ring(hu, hy, par=PAR):
    """Best (c0, G) for the observed first part of an episode."""
    k = len(hu)
    if k == 0:
        return par["c0_mean"], par["G_mean"]
    yg, yl = hy[:, 0], hy[:, 1]
    sig_g = np.sqrt(par["sg_abs"] ** 2 + (par["sg_rel"] * yg) ** 2)
    wg = 1.0 / sig_g ** 2
    wl = 1.0 / par["sl"] ** 2

    def cost(c0):
        shape, lean = _simulate(hu, c0, par)
        # G is linear given c0; weak prior keeps it sane when the ring is far off line
        num = np.sum(wg * yg * shape) + par["G_mean"] / par["G_sd"] ** 2
        den = np.sum(wg * shape * shape) + 1.0 / par["G_sd"] ** 2
        G = num / den
        c = np.sum(wg * (yg - G * shape) ** 2) + wl * np.sum((yl - lean) ** 2)
        c += ((c0 - par["c0_mean"]) / par["c0_sd"]) ** 2 + ((G - par["G_mean"]) / par["G_sd"]) ** 2
        return c, G

    lo, hi, step = 40.0, 60.0, 0.25
    best = None
    for _ in range(4):
        grid = np.arange(lo, hi + 1e-9, step)
        vals = [cost(c)[0] for c in grid]
        j = int(np.argmin(vals))
        best = grid[j]
        lo, hi, step = best - step, best + step, step / 8.0
    c, G = cost(best)
    if not np.isfinite(G) or G <= 0:
        G = par["G_mean"]
    return float(best), float(G)


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float)
    fu = fu.reshape(len(fu), -1)
    m = fu.shape[1]
    hu = np.asarray(hist_u, float).reshape(-1, m)
    hy = np.asarray(hist_y, float).reshape(len(hu), -1) if len(hu) else np.zeros((0, 2))
    c0, G = _fit_ring(hu, hy)
    shape, lean = _simulate(np.concatenate([hu, fu], axis=0), c0)
    k = len(hu)
    return np.column_stack([G * shape[k:], lean[k:]])
