"""Vessene panel press: mechanistic predictor (static world, one step per episode).

stiffness = S0 * (1 - c1*(h-1)) * (1 - exp(-k1*h^q*t)) * exp(-k2*t)
    k1 = k0*exp(a*(T-180))   cure rate,        rises with platen heat
    k2 = kd*exp(b*(T-220))   degradation rate, rises faster with platen heat
void_index = v0 * h^ph / (1 + cv*vent) * (1 + g*max(0, T - T0))
T platen_heat, t press_beats, h hardener_parts. Numbers are in params.json.
"""
import json
import os

import numpy as np

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")) as _f:
    _P = json.load(_f)


def _stiffness(U):
    S0, k0, a, kd, b, c1, q = _P["stiff"]
    T, t, h = U[:, 0], np.maximum(U[:, 1], 0.0), np.maximum(U[:, 2], 1e-6)
    k1 = k0 * np.exp(a * (T - 180.0))
    k2 = kd * np.exp(b * (T - 220.0))
    smax = S0 * np.maximum(0.0, 1.0 - c1 * (h - 1.0))
    return smax * (1.0 - np.exp(-k1 * h ** q * t)) * np.exp(-k2 * t)


def _void(U):
    v0, ph, cv, g, T0 = _P["void"]
    T, h, v = U[:, 0], np.maximum(U[:, 2], 1e-6), np.maximum(U[:, 3], 0.0)
    return v0 * h ** ph / (1.0 + cv * v) * (1.0 + g * np.maximum(0.0, T - T0))


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 4)
    return np.column_stack([_stiffness(fu), _void(fu)])
