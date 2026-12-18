"""Predictor for the lumen-reed sap vats (static world, one step per episode).

glow = V * exp(-0.5*((warmth-w0)/s)^2) * t / (K*(1 + orrin/Ki) + t + t^2/Ks)
scum = B * exp(k*(warmth-20)/10) / (t + d)
with t = thessal. Drone has no effect. Numbers are read from params.json.
"""
import json
import os

import numpy as np

_DEFAULT = {"glow": [10.5959, 1.3342, 2.0223, 4.5919, 23.9696, 7.0310],
            "scum": [5.9590, 0.5972, 2.9508]}


def _params():
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as fh:
            p = json.load(fh)
        g = [float(v) for v in p["glow"]]
        s = [float(v) for v in p["scum"]]
        if len(g) == 6 and len(s) == 3 and np.all(np.isfinite(g + s)):
            return g, s
    except Exception:
        pass
    return _DEFAULT["glow"], _DEFAULT["scum"]


_G, _S = _params()


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 4)
    t = np.maximum(fu[:, 0], 0.0)
    o = np.maximum(fu[:, 1], 0.0)
    w = fu[:, 2]
    V, K, Ki, Ks, w0, s = _G
    B, k, d = _S
    glow = V * np.exp(-0.5 * ((w - w0) / s) ** 2) * t / (K * (1.0 + o / Ki) + t + t * t / Ks)
    scum = B * np.exp(k * (w - 20.0) / 10.0) / (t + d)
    return np.column_stack([glow, scum])
