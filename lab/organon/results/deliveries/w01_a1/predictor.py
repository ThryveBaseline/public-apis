"""Predictor for the lumen-reed sap vats of Keth (static world, one step per episode).

Mechanism, as found by experiment:

    glow = V * S / (K * (1 + I / KI) + S + S^2 / Ks) * exp(-(W - c)^2 / (2 s^2))
    scum = c0 * exp(c1 * (W - 20)) / (1 + S / c2)

with S = thessal, I = orrin, W = warmth. The drone has no effect on either reading
and orrin has no effect on scum. Glow is a dose response with self-inhibition at
high thessal, orrin competes with thessal (it raises the half-saturation dose and
nothing else), and warmth sets a bell-shaped gain. Scum is diluted hyperbolically
by thessal and grows exponentially with warmth.

Numbers are read from params.json in this folder; the values below are the same
fit and are used if the file is missing.
"""
import json
import os

import numpy as np

_DEFAULT = {
    "glow": [9.918, 1.148, 1.9037, 5.1328, 23.9169, 6.9008],
    "scum": [1.9731, 0.0605, 3.0871],
}


def _load():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
    try:
        with open(path) as fh:
            p = json.load(fh)
        g = [float(v) for v in p["glow"]]
        s = [float(v) for v in p["scum"]]
        if len(g) == 6 and len(s) == 3 and np.all(np.isfinite(g + s)):
            return g, s
    except Exception:
        pass
    return _DEFAULT["glow"], _DEFAULT["scum"]


_G, _S = _load()


def _glow(S, I, W):
    V, K, KI, Ks, c, s = _G
    dose = V * S / (K * (1.0 + I / KI) + S + S * S / Ks)
    return dose * np.exp(-(W - c) ** 2 / (2.0 * s * s))


def _scum(S, W):
    c0, c1, c2 = _S
    return c0 * np.exp(c1 * (W - 20.0)) / (1.0 + S / c2)


def predict(hist_u, hist_y, future_u):
    """Mean readings (glow, scum) for each row of future_u = (thessal, orrin, warmth, drone)."""
    fu = np.asarray(future_u, float).reshape(-1, 4)
    S = np.maximum(fu[:, 0], 0.0)
    I = np.maximum(fu[:, 1], 0.0)
    W = fu[:, 2]
    return np.column_stack([_glow(S, I, W), _scum(S, W)])
