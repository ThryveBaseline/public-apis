"""Predictor for the Kalvite doping bath.

Mechanism (all numbers estimated from experiments, stored in params.json):
    state: C = dopant in the bath (hidden, drawn at reset), O = bath opacity,
           D = fouling of probe B.
    uptake_t = C_t * (1 - exp(-a * drive_t)) / (1 + beta * O_{t-1})
    C_{t+1}  = C_t - uptake_t + s * topup_t        (a scoop acts from the next wafer on)
    O_t      = (rho0 + rho_stir * stir_t) * O_{t-1} + c * uptake_t
    D_t      = D_{t-1} + c_foul * O_t
    probe A  = O_t,   probe B = O_t + D_t.         rack tilt does nothing.
The hidden starting charge C_0 is estimated from the noisy first half of the
episode by maximum likelihood with a weak prior, then the model is run forward.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    P = json.load(_f)


def simulate(c0, u):
    """Noise-free readings for a whole control sequence starting from charge c0."""
    u = np.asarray(u, float).reshape(-1, 4)
    C, O, D = float(c0), 0.0, 0.0
    out = np.zeros((len(u), 3))
    for t in range(len(u)):
        d, q, st = u[t, 0], u[t, 1], u[t, 2]
        upt = C * (1.0 - np.exp(-P["a_drive"] * max(d, 0.0))) / (1.0 + P["beta"] * max(O, 0.0))
        C = max(C - upt + P["s_topup"] * max(q, 0.0), 0.0)
        O = (P["rho0"] + P["rho_stir"] * st) * O + P["c_opacity"] * upt
        D += P["c_foul"] * O
        out[t] = (upt, O, O + D)
    return out


def _nll(c0, hu, hy):
    """Negative log-likelihood of the history given the starting charge."""
    y = simulate(c0, hu)
    var_u = P["sd_upt_add"] ** 2 + (P["sd_upt_mul"] * y[:, 0]) ** 2
    v = np.sum((hy[:, 0] - y[:, 0]) ** 2 / var_u + np.log(var_u))
    v += np.sum((hy[:, 1] - y[:, 1]) ** 2) / P["sd_a"] ** 2
    v += np.sum((hy[:, 2] - y[:, 2]) ** 2) / P["sd_b"] ** 2
    v += ((c0 - P["c0_mean"]) / (2.0 * P["c0_sd"])) ** 2      # weak prior, twice the observed spread
    return float(v)


def estimate_c0(hu, hy):
    hu = np.asarray(hu, float).reshape(-1, 4)
    hy = np.asarray(hy, float).reshape(-1, 3)
    if len(hu) == 0:
        return P["c0_mean"]
    grid = np.linspace(4.0, 80.0, 77)
    vals = [_nll(c, hu, hy) for c in grid]
    i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    gr = (np.sqrt(5.0) - 1.0) / 2.0
    x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
    f1, f2 = _nll(x1, hu, hy), _nll(x2, hu, hy)
    for _ in range(40):
        if f1 < f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - gr * (hi - lo)
            f1 = _nll(x1, hu, hy)
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + gr * (hi - lo)
            f2 = _nll(x2, hu, hy)
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 3)
    fu = np.asarray(future_u, float).reshape(-1, 4)
    c0 = estimate_c0(hu, hy)
    full = simulate(c0, np.concatenate([hu, fu], axis=0))
    return full[len(hu):]
