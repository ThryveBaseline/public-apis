"""Predictor for the Harrow Gap crossing (static world, one step per episode).

Mechanism found by experiment (see NOTES.md):
  demand      D = a * exp(-k * levy)
  crossings   D                 if D <= theta * booths   (free flow)
              cj * booths       otherwise                (jammed, capacity drop)
  wait        wA * r^p / (r0^p + r^p) / (1 + beta * marshals),  r = D / booths
  takings     levy * crossings - cb * booths + c0
The beacon moves nothing. Marshals move only the wait.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT = {"a": 59.90, "k": 0.4540, "theta": 12.0, "cj": 10.19,
            "wA": 3.0337, "wr0": 12.465, "wp": 2.4134, "wbeta": 0.6577,
            "cb": 6.012, "c0": 0.07}
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        P = dict(_DEFAULT, **json.load(_f))
except Exception:
    P = dict(_DEFAULT)


def mean_response(u):
    """Noise-free readings (crossings, wait, takings) for rows of controls."""
    u = np.atleast_2d(np.asarray(u, float))
    levy, booths, marshals = u[:, 0], np.maximum(u[:, 1], 1e-9), np.maximum(u[:, 2], 0.0)
    demand = P["a"] * np.exp(-P["k"] * levy)
    free = demand <= P["theta"] * booths
    crossings = np.where(free, demand, P["cj"] * booths)
    r = demand / booths
    rp = r ** P["wp"]
    wait = P["wA"] * rp / (P["wr0"] ** P["wp"] + rp) / (1.0 + P["wbeta"] * marshals)
    takings = levy * crossings - P["cb"] * booths + P["c0"]
    return np.column_stack([crossings, wait, takings])


def predict(hist_u, hist_y, future_u):
    """Episodes have one step and no memory, so the history is not used."""
    return mean_response(future_u)
