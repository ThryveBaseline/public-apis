"""Predictor for the Vessene panel press (static world, one step per episode).

stiffness  = A / (1 + c*h) * (1 - exp(-k1*h^q*b)) * exp(-kd*b)
             k1 = exp(a + cT*(T-180)/40)   cure rate, grows with heat and hardener
             kd = exp(d + dT*(T-220)/20)   heat damage rate, grows faster with heat
void_index = v0 * h^p / (1 + cv*vents) * (1 + s*max(0, T - Ts))
T platen_heat, b press_beats, h hardener_parts. Numbers come from params.json.
"""
import json
import os

import numpy as np

_DEFAULT = {
    "S": [94.462, -2.2409, 1.3271, 1.0341, 0.3858, -2.4646, 1.1130],
    "V": [2.0267, 1.3844, 0.3059, 0.0815, 196.2832],
}


def _load():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
    try:
        with open(path) as f:
            par = json.load(f)
        if len(par["S"]) == 7 and len(par["V"]) == 5:
            return {"S": [float(x) for x in par["S"]], "V": [float(x) for x in par["V"]]}
    except Exception:
        pass
    return _DEFAULT


_P = _load()


def _stiffness(T, b, h, p):
    A, a, cT, q, c, d, dT = p
    k1 = np.exp(np.clip(a + cT * (T - 180.0) / 40.0, -50, 50)) * np.power(h, q)
    kd = np.exp(np.clip(d + dT * (T - 220.0) / 20.0, -50, 50))
    cure = 1.0 - np.exp(-np.clip(k1 * b, 0, 700))
    return A / (1.0 + abs(c) * h) * cure * np.exp(-np.clip(kd * b, 0, 700))


def _void(T, h, v, p):
    v0, ph, cv, s, Ts = p
    return v0 * np.power(h, ph) / (1.0 + cv * v) * (1.0 + s * np.maximum(0.0, T - Ts))


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 4)
    T, b, v = fu[:, 0], np.maximum(fu[:, 1], 0.0), np.maximum(fu[:, 3], 0.0)
    h = np.maximum(fu[:, 2], 1e-6)
    out = np.column_stack([_stiffness(T, b, h, _P["S"]), _void(T, h, v, _P["V"])])
    return np.nan_to_num(out, nan=0.0, posinf=1e6, neginf=-1e6)
