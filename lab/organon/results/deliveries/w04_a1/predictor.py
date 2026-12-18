"""Predictor for the Varn coupler bench (static world, one step per episode).

Mechanism fitted from 100 lab experiments:
    drive  D = (exciter / (exciter + K))**2            saturating exciter
    flow   F = D / (takeoff + r)**2                    series loss r shared by all gauges
    yield       = c * F * takeoff                      peaks at takeoff = r
    warmth      = w0 + h * F / (1 + k * louvre)        louvre only cools
    strap_yield = s0 + g * yield + m * (warmth - w0)   strap meter also picks up shell heat
The trimmer does nothing.  History is ignored: the world has no memory.
"""
import json
import os

import numpy as np

_DEFAULT = {"K": 1.296925, "c": 9.885101, "r": 1.185726, "w0": 2.003811, "h": 70.412293, "k": 1.795227, "s0": 1.001649, "g": 2.211759, "m": 0.247416}


def _load():
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as f:
            got = json.load(f)
        return {key: float(got.get(key, val)) for key, val in _DEFAULT.items()}
    except Exception:
        return dict(_DEFAULT)


_P = _load()


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float)
    if fu.ndim == 1:
        fu = fu[None, :]
    e = np.maximum(fu[:, 0], 0.0)
    n = np.maximum(fu[:, 1], 0.0)
    lv = np.clip(fu[:, 2], 0.0, 1.0)
    drive = (e / (e + _P["K"])) ** 2
    flow = drive / (n + _P["r"]) ** 2
    yld = _P["c"] * flow * n
    heat = _P["h"] * flow / (1.0 + _P["k"] * lv)
    warmth = _P["w0"] + heat
    strap = _P["s0"] + _P["g"] * yld + _P["m"] * heat
    return np.column_stack([yld, warmth, strap])
