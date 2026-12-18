"""Predictor for the Varn coupler bench (static world, one step per episode).

Mechanism fitted from 100 lab trials:
    V      = E / (1 + E/s)                 exciter drive, saturating
    I2     = V^2 / (T + r)^2               "current squared" through take-off T
    yield  = ky * I2 * T                   peaks at T = r, then falls
    warmth = w0 + kw * I2 / (1 + b*L)      louvre L adds cooling conductance
    strap  = a*yield + d*warmth + c        second yield meter drifts with warmth
The trimmer enters nowhere. A hidden draught adds zero-mean scatter to warmth
when the louvre is open; the mean response is what is returned here.
"""
import json
import os

import numpy as np

_DEFAULT = {"s": 1.3041, "r": 1.2045, "ky": 5.8927, "w0": 1.9964, "kw": 42.7115,
            "b": 1.8109, "a": 2.1842, "d": 0.2512, "c": 0.5051}


def _params():
    p = dict(_DEFAULT)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as f:
            loaded = json.load(f)
        for k in p:
            if k in loaded and np.isfinite(float(loaded[k])):
                p[k] = float(loaded[k])
    except Exception:
        pass
    return p


_P = _params()


def predict(hist_u, hist_y, future_u):
    p = _P
    fu = np.asarray(future_u, float)
    if fu.ndim == 1:
        fu = fu.reshape(1, -1)
    E = np.maximum(fu[:, 0], 0.0)
    T = np.maximum(fu[:, 1], 0.0)
    L = np.clip(fu[:, 2], 0.0, None)
    V = E / (1.0 + E / p["s"])
    I2 = V ** 2 / (T + p["r"]) ** 2
    y = p["ky"] * I2 * T
    w = p["w0"] + p["kw"] * I2 / (1.0 + p["b"] * L)
    s = p["a"] * y + p["d"] * w + p["c"]
    return np.column_stack([y, w, s])
