"""Kalvite doping bath predictor.

Mechanism (all numbers estimated from experiments and logs, see NOTES.md):
  bath dopant c (hidden, charged at reset), opacity O (starts at 0), fouling sum F.
  uptake_t = c_t * (1 - exp(-kappa * drive_t)) / (1 + w * O_{t-1})
  c_{t+1}  = c_t - uptake_t + beta * topup_t          (a scoop reaches the next wafer)
  O_t      = (l0 + l1 * stir_t) * O_{t-1} + alpha * uptake_t
  probe A  = O_t ;  probe B = g * O_t + gamma * sum_{j<=t} O_j
  rack tilt does nothing.
The fresh charge c_0 is estimated from the noisy first half of the episode.
"""
import json
import os

import numpy as np

_DEF = {"kappa": 0.4587, "beta": 9.956, "w": 0.5001, "l0": 0.6526, "l1": 0.2609,
        "alpha": 0.0893, "gamma": 0.05016, "g": 1.0, "c0_mean": 29.3, "c0_sd": 4.84,
        "sd_u_add": 0.11, "sd_u_rel": 0.04, "sd_a": 0.10, "sd_b": 0.03}


def _params():
    p = dict(_DEF)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as fh:
            p.update(json.load(fh))
    except Exception:
        pass
    return p


_P = _params()


def simulate(u, c0, p=None, state=None):
    """Noise-free readings for controls u (steps x 4) from fresh charge c0, or from a state."""
    p = _P if p is None else p
    u = np.asarray(u, float).reshape(-1, 4)
    c, o, f = (float(c0), 0.0, 0.0) if state is None else state
    out = np.zeros((len(u), 3))
    for t in range(len(u)):
        d, s, st = u[t, 0], u[t, 1], u[t, 2]
        up = c * (1.0 - np.exp(-p["kappa"] * max(d, 0.0))) / (1.0 + p["w"] * max(o, 0.0))
        c = c - up + p["beta"] * s
        o = (p["l0"] + p["l1"] * st) * o + p["alpha"] * up
        f += o
        out[t] = (up, o, p["g"] * o + p["gamma"] * f)
    return out, (c, o, f)


def _cost(c0, hu, hy, p):
    yh, _ = simulate(hu, c0, p)
    su = np.sqrt(p["sd_u_add"] ** 2 + (p["sd_u_rel"] * yh[:, 0]) ** 2)
    r = np.concatenate([(yh[:, 0] - hy[:, 0]) / su, (yh[:, 1] - hy[:, 1]) / p["sd_a"],
                        (yh[:, 2] - hy[:, 2]) / p["sd_b"]])
    return float(r @ r + ((c0 - p["c0_mean"]) / p["c0_sd"]) ** 2)


def estimate_c0(hist_u, hist_y, p=None):
    p = _P if p is None else p
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 3)
    if len(hu) == 0:
        return p["c0_mean"]
    grid = np.linspace(2.0, 90.0, 89)
    costs = [_cost(c, hu, hy, p) for c in grid]
    i = int(np.argmin(costs))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    gr = 0.5 * (np.sqrt(5.0) - 1.0)
    a, b = hi - gr * (hi - lo), lo + gr * (hi - lo)
    fa, fb = _cost(a, hu, hy, p), _cost(b, hu, hy, p)
    for _ in range(40):
        if fa < fb:
            hi, b, fb = b, a, fa
            a = hi - gr * (hi - lo)
            fa = _cost(a, hu, hy, p)
        else:
            lo, a, fa = a, b, fb
            b = lo + gr * (hi - lo)
            fb = _cost(b, hu, hy, p)
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    p = _P
    fu = np.asarray(future_u, float).reshape(-1, 4)
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    c0 = estimate_c0(hu, hist_y, p)
    _, state = simulate(hu, c0, p)
    yf, _ = simulate(fu, c0, p, state=state)
    return yf
