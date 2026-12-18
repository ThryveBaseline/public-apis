"""Predictor for the Varn coupler bench (static world, one step per episode).

Mechanism fitted from 140 settled readings (70 engine, 40 logged, 30 own):
    drive   phi = E / (E + K)                      saturating exciter
    yield       = A * g * N / (N + r)^2            matched-load law, peak at N = r
    warmth      = w0 + B * g / ((N + r)^2 (1 + c L))   internal loss, cooled by louvre
    strap_yield = s0 + s1 * yield + s2 * warmth    second meter drifts with warmth
with g = phi^2 (1 + K)^2. The trimmer does nothing.
"""
import json
import os

import numpy as np

_DEFAULT = {"A": 1.8912, "K": 1.2898, "r": 1.1961, "w0": 1.9927, "B": 13.5777,
            "c": 1.8044, "s0": 0.5105, "s1": 2.2033, "s2": 0.2475}


def _params():
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")) as f:
            p = json.load(f)
        return {k: float(p[k]) for k in _DEFAULT}
    except Exception:
        return dict(_DEFAULT)


_P = _params()


def predict(hist_u, hist_y, future_u):
    p = _P
    fu = np.asarray(future_u, float).reshape(-1, 4)
    E, N, L = fu[:, 0], fu[:, 1], fu[:, 2]
    E = np.maximum(E, 0.0)
    N = np.maximum(N, 0.0)
    g = (E / (E + p["K"])) ** 2 * (1.0 + p["K"]) ** 2
    D = (N + p["r"]) ** 2
    y = p["A"] * g * N / D
    w = p["w0"] + p["B"] * g / (D * (1.0 + p["c"] * np.maximum(L, 0.0)))
    s = p["s0"] + p["s1"] * y + p["s2"] * w
    return np.column_stack([y, w, s])
