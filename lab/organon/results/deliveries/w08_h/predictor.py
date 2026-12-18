"""Kalvite doping bath: mechanistic predictor.

State per run: bath dopant C (hidden start value), bath opacity O, fouling of probe B.
  uptake_t = C_t * g(drive_t) / (1 + kap * O_{t-1})        g(d) = d (1 + km) / (1 + km d)
  O_t      = (r0 + r1 * stir_t) * O_{t-1} + c * uptake_t      (fresh bath: O = 0)
  C_{t+1}  = C_t - eta * uptake_t + beta * topup_t            (a scoop acts from the next wafer on)
  probe A  = a1 * O_t ;  probe B = O_t + gam * sum_{s<t} O_s
The start value C_0 is fitted to the first half of the run, then the run is simulated on.
"""
import json
import os

import numpy as np

_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))


def _g(d, P):
    d = max(float(d), 0.0)
    return d * (1.0 + P["km"]) / (1.0 + P["km"] * d)


def simulate(u, c0, P=_P):
    """Noise-free readings for a whole run that starts with bath strength c0."""
    C, O, cs = float(c0), 0.0, 0.0
    out = np.zeros((len(u), 3))
    for t in range(len(u)):
        d, tau, st = float(u[t][0]), float(u[t][1]), float(u[t][2])
        up = max(C, 0.0) * _g(d, P) / (1.0 + P["kap"] * max(O, 0.0))
        O = (P["r0"] + P["r1"] * st) * O + P["c"] * up
        out[t] = (up, P["a1"] * O, O + P["gam"] * cs)
        cs += O
        C = C - P["eta"] * up + P["beta"] * tau
    return out


def _chi2(c0, hu, hy, P):
    pr = simulate(hu, c0, P)
    s_up = P["noise_up_rel"] * np.abs(pr[:, 0]) + P["noise_up_abs"]
    r = np.concatenate([(pr[:, 0] - hy[:, 0]) / s_up, (pr[:, 1] - hy[:, 1]) / P["noise_a"],
                        (pr[:, 2] - hy[:, 2]) / P["noise_b"]])
    prior = ((c0 - P["c0_mean"]) / P["c0_sd"]) ** 2
    return float(r @ r + prior + 2.0 * np.sum(np.log(s_up)))


def fit_c0(hu, hy, P=_P):
    """Bath strength at the start of the run, from the observed first part."""
    if len(hu) == 0:
        return P["c0_mean"]
    grid = np.linspace(2.0, 30.0, 57)
    vals = [_chi2(c, hu, hy, P) for c in grid]
    i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    for _ in range(40):                      # golden-section refinement
        a = lo + 0.382 * (hi - lo)
        b = lo + 0.618 * (hi - lo)
        if _chi2(a, hu, hy, P) < _chi2(b, hu, hy, P):
            hi = b
        else:
            lo = a
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    fu = np.asarray(future_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 3)
    c0 = fit_c0(hu, hy)
    full = simulate(np.vstack([hu, fu]), c0)
    return full[len(hu):]
