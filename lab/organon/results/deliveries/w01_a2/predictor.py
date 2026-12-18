"""Predictor for the lumen-reed sap vats (static world, one step per episode).

glow = Vmax(w) * t / (K (1 + o / Ki) + t + t^2 / Ks)   substrate inhibition by thessal,
                                                       competitive inhibition by orrin
Vmax(w) = exp(a0 + a1 x + a2 x^2), x = (warmth - 20) / 10   (a Gaussian optimum near 24 marks)
scum = exp(q0 + q1 x + q2 x^2) / (c + t)               orrin does nothing to scum
drone does nothing to either reading.

Numbers come from a weighted least-squares fit to the 130 lab experiments and are read
from params.json in this folder; the same numbers are embedded as a fallback.
"""
import json
import os

import numpy as np

_DEFAULT = {
    "glow": [0.099028, 0.57088, 1.64158, 2.117832, 0.815159, -1.017158],
    "scum": [1.804718, 0.590881, 0.020614, 1.142098],
}


def _load():
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as fh:
            par = json.load(fh)
        g = [float(v) for v in par["glow"]]
        s = [float(v) for v in par["scum"]]
        if len(g) == 6 and len(s) == 4 and np.all(np.isfinite(g + s)):
            return g, s
    except Exception:
        pass
    return _DEFAULT["glow"], _DEFAULT["scum"]


_G, _S = _load()


def _model(u):
    u = np.asarray(u, float).reshape(-1, 4)
    t = np.maximum(u[:, 0], 0.0)
    o = np.maximum(u[:, 1], 0.0)
    x = (u[:, 2] - 20.0) / 10.0
    k, ki, ks = np.exp(_G[0]), np.exp(_G[1]), np.exp(_G[2])
    vmax = np.exp(_G[3] + _G[4] * x + _G[5] * x * x)
    glow = vmax * t / (k * (1.0 + o / ki) + t + t * t / ks)
    scum = np.exp(_S[0] + _S[1] * x + _S[2] * x * x) / (np.exp(_S[3]) + t)
    return np.column_stack([glow, scum])


def predict(hist_u, hist_y, future_u):
    """Mean response to the future controls. The history is empty in this world and is not used."""
    return _model(future_u)
