"""Predictor for the kettle pools of the Asha vent field.

Mechanism (every number in params.json was estimated from experiments):

    T    <- T + kT (ember - T)                  pool temperature, starts cold (0)
    cap   = c0 + c1 T                           most tint the water can hold
    Wp    = W + a drip                          tint after the drip goes in
    fume  = V Wp / (K + Wp)                     the mat strips tint and gives off fume
    W1    = Wp - kap fume
    W1 < cap:  the settled store S gives back min(S, (f0 + f1 churn)(cap - W1))
    W1 > cap:  the excess W1 - cap settles into S and tint reads cap
    S    <- (1 - dl) S                          the store wastes away
    tint  = W

V differs from pool to pool and is the only hidden quantity. It is inferred
from the first half of the run: a grid of V values is simulated in one pass,
each is weighted by the likelihood of the noisy history, and the forecast is
the weighted mean of the simulated second halves. veil does nothing.
"""
import json
import os

import numpy as np

_DEFAULT = {
    "g": [0.4468657507452714, 4.501218177625684, 4.496937609616523,
          2.9910355065180054, 9.00748190597898, 1.493065845654273,
          0.057072186814766564, 0.6035157961018065, 0.10176193630149828],
    "noise": [0.036, 0.088, 0.008, 0.03],
    "V_lo": 1.9, "V_hi": 3.7, "V_soft": 0.15,
}


def _load():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
    try:
        with open(path) as fh:
            par = json.load(fh)
        for key, val in _DEFAULT.items():
            par.setdefault(key, val)
        if len(par["g"]) != 9 or len(par["noise"]) != 4:
            return dict(_DEFAULT)
        return par
    except Exception:
        return dict(_DEFAULT)


_PAR = _load()
_GRID = np.arange(1.0, 5.0001, 0.005)


def _simulate(V, U, state=None):
    """Run the mechanism for every V in the array at once.

    Returns (tint, fume, state), tint and fume of shape (steps, len(V)).
    """
    kT, c0, c1, a, K, kap, f0, f1, dl = _PAR["g"]
    V = np.asarray(V, float)
    if state is None:
        W = np.zeros_like(V)
        S = np.zeros_like(V)
        T = 0.0
    else:
        W, S, T = state
    n = len(U)
    tint = np.zeros((n, len(V)))
    fume = np.zeros((n, len(V)))
    for t in range(n):
        drip, ember, churn = float(U[t][0]), float(U[t][1]), float(U[t][2])
        T = T + kT * (ember - T)
        cap = c0 + c1 * T
        Wp = W + a * drip
        fm = V * Wp / (K + Wp)
        W1 = Wp - kap * fm
        gap = cap - W1
        give = np.minimum(S, (f0 + f1 * churn) * np.maximum(gap, 0.0))
        below = gap > 0
        W = np.where(below, W1 + give, cap)
        S = np.where(below, S - give, S - gap)
        S = S * (1.0 - dl)
        tint[t] = W
        fume[t] = fm
    return tint, fume, (W, S, T)


def _log_prior(V):
    lo, hi, soft = _PAR["V_lo"], _PAR["V_hi"], _PAR["V_soft"]
    d = np.maximum(lo - V, 0.0) + np.maximum(V - hi, 0.0)
    return -0.5 * (d / soft) ** 2


def _posterior(hist_u, hist_y):
    """Weights over the V grid given the noisy first half, and the end state."""
    s0, s1, s2, s3 = _PAR["noise"]
    logp = _log_prior(_GRID)
    state = None
    if len(hist_u):
        tint, fume, state = _simulate(_GRID, hist_u)
        churn = np.clip(hist_u[:, 2], 0.0, 1.0)[:, None]
        sd_t = s0 + s1 * churn
        sd_f = s2 + s3 * np.abs(fume)
        ok_t = np.isfinite(hist_y[:, 0])[:, None]
        ok_f = np.isfinite(hist_y[:, 1])[:, None]
        yt = np.where(ok_t, hist_y[:, 0][:, None], 0.0)
        yf = np.where(ok_f, hist_y[:, 1][:, None], 0.0)
        ll_t = -0.5 * ((tint - yt) / sd_t) ** 2
        ll_f = -0.5 * ((fume - yf) / sd_f) ** 2 - np.log(sd_f)
        logp = logp + np.where(ok_t, ll_t, 0.0).sum(axis=0) + np.where(ok_f, ll_f, 0.0).sum(axis=0)
    w = np.exp(logp - logp.max())
    return w / w.sum(), state


def predict(hist_u, hist_y, future_u):
    hist_u = np.asarray(hist_u, float).reshape(-1, 4)
    hist_y = np.asarray(hist_y, float).reshape(-1, 2)
    future_u = np.asarray(future_u, float).reshape(-1, 4)
    n = min(len(hist_u), len(hist_y))
    hist_u, hist_y = hist_u[:n], hist_y[:n]
    w, state = _posterior(hist_u, hist_y)
    keep = w > 1e-12 * w.max()
    if state is not None:
        state = (state[0][keep], state[1][keep], state[2])
    tint, fume, _ = _simulate(_GRID[keep], future_u, state)
    wk = w[keep] / w[keep].sum()
    return np.column_stack([tint @ wk, fume @ wk])
