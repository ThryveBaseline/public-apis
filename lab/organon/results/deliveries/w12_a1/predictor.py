"""Senn Cross relay: predictor for the second half of a shift.

Mechanism (all numbers in params.json were estimated from experiments):
  arrivals a_t = feed_{t-2}                      (the road is a pure two-turn delay)
  side loop:   switches ON when a_t >= th_on, OFF when a_t <= th_off, else keeps
               its state (hysteresis); a shift starts OFF.
               when ON it takes kap*shutter_t*a_t of the arrivals away from the
               desk and delivers eta*shutter_t*a_t to the terminus at once.
  desk:        queue q = L_{t-1} + a_t - taken; cleared d = min(q, c0*hands_t**p);
               L_t = q - d.   L before the first turn is the hidden backlog q0.
  terminus_t  = d + delivered by the side loop
  staleness_t = b + L_t / (c0*hands_t**p)
The only hidden quantity is q0. It is inferred from the first half of the
shift by a grid posterior, and the forecast is the posterior mean.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    _P = json.load(_f)

_GRID = np.linspace(0.0, float(_P.get("q0_max", 14.0)), int(_P.get("q0_n", 281)))


def _simulate(U, q0, P=_P):
    """Run the mechanism for every q0 in the array `q0` at once.

    U is (T, 3): feed, hands, shutter. Returns (n_q0, T, 2)."""
    U = np.asarray(U, float)
    T = len(U)
    L = np.array(q0, float).copy()
    out = np.zeros((len(L), T, 2))
    on = False
    for t in range(T):
        a = U[t - 2, 0] if t >= 2 else 0.0
        h = max(U[t, 1], 1e-6)
        s = U[t, 2]
        if a >= P["th_on"]:
            on = True
        elif a <= P["th_off"]:
            on = False
        taken = P["kap"] * s * a if on else 0.0
        side = P["eta"] * s * a if on else 0.0
        c = P["c0"] * h ** P["p"]
        q = L + max(a - taken, 0.0)
        d = np.minimum(q, c)
        L = q - d
        out[:, t, 0] = d + side
        out[:, t, 1] = P["b"] + L / c
    return out


def _posterior(pred_hist, hy, P=_P):
    """Weights over the q0 grid given the noisy first-half readings."""
    st = P["nt0"] + P["nt1"] * np.abs(pred_hist[:, :, 0])
    ss = P["ns0"] + P["ns1"] * np.abs(pred_hist[:, :, 1])
    z = ((hy[None, :, 0] - pred_hist[:, :, 0]) / st) ** 2 + 2.0 * np.log(st)
    z = z + ((hy[None, :, 1] - pred_hist[:, :, 1]) / ss) ** 2 + 2.0 * np.log(ss)
    loss = z.sum(axis=1) + ((_GRID - P["q0_mean"]) / P["q0_sd"]) ** 2
    loss = loss - loss.min()
    w = np.exp(-0.5 * loss / P.get("temper", 1.0))
    return w / w.sum()


def predict(hist_u, hist_y, future_u):
    m = 3
    hu = np.asarray(hist_u, float).reshape(-1, m)
    fu = np.asarray(future_u, float).reshape(-1, m)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    k = len(hu)
    U = np.vstack([hu, fu]) if k else fu
    if k == 0:
        lo, hi = _P["q0_mean"] - 1.7 * _P["q0_sd"], _P["q0_mean"] + 1.7 * _P["q0_sd"]
        w = ((_GRID >= lo) & (_GRID <= hi)).astype(float)
        w = w / w.sum()
        return np.tensordot(w, _simulate(U, _GRID), axes=1)
    sims = _simulate(U, _GRID)
    try:
        w = _posterior(sims[:, :k, :], hy)
        if not np.all(np.isfinite(w)):
            raise ValueError
    except Exception:
        w = np.zeros(len(_GRID))
        w[int(np.argmin(np.abs(_GRID - _P["q0_mean"])))] = 1.0
    out = np.tensordot(w, sims[:, k:, :], axes=1)
    return out.reshape(len(fu), 2)
