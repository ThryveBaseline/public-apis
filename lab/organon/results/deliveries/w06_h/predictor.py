"""Predictor for the Tessel ring crate.

Mechanism (all numbers in params.json, estimated from experiments and logs):
  each ring has a hidden cold resonance mark c0 and a hidden brightness G;
  d      = collar - c0 - heat                  (detuning in collar marks)
  L      = w^2 / (w^2 + d^2)                   (resonance line)
  glow   = G * push^2 * L * exp(-wear)
  lean   = d / sqrt(w^2 + d^2)
  heat  <- heat + alpha*push^2*L - beta*(1 + sig*sluice)*heat
  wear  <- wear + kap*push^2*L
The ring starts cold and unworn. The vane does nothing. Readings at a beat
use the state left by the earlier beats. The history is used to estimate c0
and G for the ring in hand; the future is then simulated.
"""
import json
import os

import numpy as np

_P = None
_DEFAULT = {"w": 5.0038, "n": 2.0, "m": 2.0, "k": 2.0, "alpha": 1.7494, "beta": 0.3517,
            "sig": 0.7117, "kap": 0.0457, "sd_lean": 0.0105, "sd_glow_a": 0.025,
            "sd_glow_b": 0.015, "G_mean": 8.0, "G_sd": 1.5, "G_lo": 5.6, "G_hi": 10.4,
            "c0_box_lo": 46.9, "c0_box_hi": 53.1, "c0_box_sd": 0.3, "c0_mean": 50.0,
            "c0_lo": 43.0, "c0_hi": 57.0}


def _params():
    """Numbers of the mechanism: params.json beside this file, else the built-in copy."""
    global _P
    if _P is None:
        _P = dict(_DEFAULT)
        try:
            here = os.path.dirname(os.path.abspath(__file__))
            with open(os.path.join(here, "params.json")) as fh:
                _P.update(json.load(fh))
        except Exception:
            pass
    return _P


def _advance(P, c0, heat, wear, u):
    """One beat. c0, heat, wear may be arrays. Returns shape, lean, new heat, new wear."""
    push, collar, sluice = float(u[0]), float(u[1]), float(u[2])
    w2 = P["w"] ** 2
    d = collar - c0 - heat
    L = w2 / (w2 + d * d)
    shape = push ** P["n"] * L * np.exp(-wear)
    lean = d / np.sqrt(w2 + d * d)
    absorbed = push ** P["m"] * L
    cool = P["beta"] * (1.0 + P["sig"] * sluice)
    heat2 = heat + P["alpha"] * absorbed - cool * heat
    wear2 = wear + P["kap"] * push ** P["k"] * L
    return shape, lean, heat2, wear2


def _cost(P, c0, hu, hy):
    """Profile cost over candidate c0 (array). G is solved in closed form."""
    c0 = np.asarray(c0, float)
    heat = np.zeros_like(c0)
    wear = np.zeros_like(c0)
    cl = np.zeros_like(c0)
    sxx = np.zeros_like(c0)
    sxy = np.zeros_like(c0)
    syy = 0.0
    for t in range(len(hu)):
        shape, lean, heat, wear = _advance(P, c0, heat, wear, hu[t])
        cl += ((lean - hy[t, 1]) / P["sd_lean"]) ** 2
        sg = P["sd_glow_a"] + P["sd_glow_b"] * max(float(hy[t, 0]), 0.0)
        sxx += (shape / sg) ** 2
        sxy += shape * hy[t, 0] / sg ** 2
        syy += (hy[t, 0] / sg) ** 2
    pg = 1.0 / P["G_sd"] ** 2
    G = (sxy + pg * P["G_mean"]) / (sxx + pg)
    G = np.clip(G, P["G_lo"], P["G_hi"])
    cg = syy - 2 * G * sxy + G * G * sxx + pg * (G - P["G_mean"]) ** 2
    out = np.maximum(P["c0_box_lo"] - c0, 0.0) + np.maximum(c0 - P["c0_box_hi"], 0.0)
    cost = cl + cg + (out / P["c0_box_sd"]) ** 2
    return cost, G, heat, wear


def _estimate(P, hu, hy):
    if len(hu) == 0:
        return P["c0_mean"], P["G_mean"], 0.0, 0.0
    grid = np.linspace(P["c0_lo"], P["c0_hi"], 401)
    span = grid[1] - grid[0]
    for _ in range(4):
        cost, G, heat, wear = _cost(P, grid, hu, hy)
        i = int(np.argmin(cost))
        best = (float(grid[i]), float(G[i]), float(heat[i]), float(wear[i]))
        grid = np.linspace(grid[i] - span, grid[i] + span, 41)
        span = grid[1] - grid[0]
    return best


def predict(hist_u, hist_y, future_u):
    P = _params()
    hu = np.asarray(hist_u, float).reshape(-1, 4)
    hy = np.asarray(hist_y, float).reshape(-1, 2)
    fu = np.asarray(future_u, float).reshape(-1, 4)
    c0, G, heat, wear = _estimate(P, hu, hy)
    out = np.zeros((len(fu), 2))
    for t in range(len(fu)):
        shape, lean, heat, wear = _advance(P, c0, heat, wear, fu[t])
        out[t, 0] = G * shape
        out[t, 1] = lean
    return out
