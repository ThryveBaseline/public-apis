"""Predictor for the Vessene panel press (static world, one step per episode).

Controls, in order: platen_heat, press_beats, hardener_parts, vent_pulses.
Observables, in order: stiffness, void_index.

Mechanism fitted from 200 experiments and 40 archive panels:
  stiffness = S0 * M(h) * (1 - exp(-k1(T) h t)) * exp(-k2(T) t)
      k1(T) = exp(c1 + a1 (T - 180))   cure rate, proportional to hardener
      k2(T) = exp(c2 + a2 (T - 220))   scorch rate, steeper in heat than cure
      M(h)  = falls slowly with hardener (two near-equal forms are averaged)
  void    = b h^p (1 + s max(0, T - T0)) / (1 + c v)
Press time does not enter the void index. Vent pulses do not enter stiffness.
"""
import json
import os

import numpy as np

_DEFAULT = {
    "stiff_exp": [77.30494, -2.12229, 0.0341, -2.55416, 0.06067, 0.21905],
    "stiff_inv": [84.3413, -2.16093, 0.03389, -2.52035, 0.05834, 0.32005],
    "void": [2.01558, 1.39875, 0.08132, 196.07502, 0.31172],
    "lo": [140.0, 2.0, 0.4, 0.0],
    "hi": [240.0, 18.0, 2.0, 6.0],
}


def _load():
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as f:
            p = json.load(f)
        for k in _DEFAULT:
            if k not in p:
                return dict(_DEFAULT)
        return p
    except Exception:
        return dict(_DEFAULT)


_P = _load()


def _core(p, T, t, h):
    k1 = np.exp(p[1] + p[2] * (T - 180.0))
    k2 = np.exp(p[3] + p[4] * (T - 220.0))
    return (1.0 - np.exp(-k1 * h * t)) * np.exp(-k2 * t)


def _stiffness(T, t, h):
    pe, pi = _P["stiff_exp"], _P["stiff_inv"]
    s_exp = pe[0] * np.exp(-pe[5] * h) * _core(pe, T, t, h)
    s_inv = pi[0] / (1.0 + pi[5] * h) * _core(pi, T, t, h)
    return 0.5 * (s_exp + s_inv)


def _void(T, h, v):
    b, p, s, T0, c = _P["void"]
    return b * h ** p * (1.0 + s * np.maximum(T - T0, 0.0)) / (1.0 + c * v)


def predict(hist_u, hist_y, future_u):
    fu = np.asarray(future_u, float).reshape(-1, 4)
    fu = np.clip(fu, np.asarray(_P["lo"], float), np.asarray(_P["hi"], float))
    T, t, h, v = fu[:, 0], fu[:, 1], fu[:, 2], fu[:, 3]
    return np.column_stack([_stiffness(T, t, h), _void(T, h, v)])
