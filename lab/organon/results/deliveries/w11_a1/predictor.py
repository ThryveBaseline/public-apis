"""Ostrel sink predictor.

Mechanism (found by experiment): one hidden store V (the sink), reset to V0
each shift.  Each bell, from the level at the start of the bell:
    tailflow = k * gate * V**a        k = bed permeability, drawn anew each shift
    sideflow = s * V**b
    V <- V + pump - tailflow - sideflow
The rake does nothing.  k is the only hidden per-episode quantity; it is
estimated here from the first half of the episode by free-run output error.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    _P = json.load(_f)

V0, A, B, S = _P["V0"], _P["a"], _P["b"], _P["s"]
K_MED, K_LOGSD = _P["k_median"], _P["k_logsd"]
N0, N1 = _P["noise_abs"], _P["noise_rel"]


def _simulate(k, u, v):
    """Free run from store v under controls u. Returns readings and final store."""
    out = np.zeros((len(u), 2))
    for t in range(len(u)):
        vp = max(v, 1e-9)
        tail = k * u[t, 1] * vp ** A
        side = S * vp ** B
        out[t, 0] = tail
        out[t, 1] = side
        v = v + u[t, 0] - tail - side
    return out, v


def _cost(k, u, y):
    p, _ = _simulate(k, u, V0)
    sd = N0 + N1 * np.maximum(np.abs(y), np.abs(p))
    c = float((((y - p) / sd) ** 2).sum())
    return c + (np.log(k / K_MED) / (3.0 * K_LOGSD)) ** 2      # very weak prior


def _fit_k(u, y):
    ks = np.geomspace(K_MED / 8.0, K_MED * 8.0, 41)
    cs = [_cost(k, u, y) for k in ks]
    i = int(np.argmin(cs))
    lo, hi = ks[max(i - 1, 0)], ks[min(i + 1, len(ks) - 1)]
    g = (np.sqrt(5.0) - 1.0) / 2.0
    c, d = hi - g * (hi - lo), lo + g * (hi - lo)
    fc, fd = _cost(c, u, y), _cost(d, u, y)
    for _ in range(40):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - g * (hi - lo)
            fc = _cost(c, u, y)
        else:
            lo, c, fc = c, d, fd
            d = lo + g * (hi - lo)
            fd = _cost(d, u, y)
    return 0.5 * (lo + hi)


def predict(hist_u, hist_y, future_u):
    hu = np.asarray(hist_u, float).reshape(-1, 3)
    fu = np.asarray(future_u, float).reshape(-1, 3)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    if len(hu) == 0 or len(hy) != len(hu):
        k, v = K_MED, V0
    else:
        k = _fit_k(hu, hy)
        _, v = _simulate(k, hu, V0)
    out, _ = _simulate(k, fu, v)
    return out
