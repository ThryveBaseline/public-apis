"""Harrow Gap crossing: mechanistic predictor (static world, one step per episode).

demand D = D0 exp(-k levy); capacity is theta wagons per booth.  If D > theta*booths
the approach jams and crossings drop to kappa*booths, otherwise crossings = D.
wait = Wm x^n/(1+x^n) / (1 + km*marshals), x = D/(booths*x0).
takings = levy*crossings - cb*booths.  The beacon does nothing.
"""
import json
import os

import numpy as np

_P = None


def _params():
    global _P
    if _P is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as f:
            _P = json.load(f)
    return _P


def predict(hist_u, hist_y, future_u):
    p = _params()
    fu = np.asarray(future_u, float).reshape(-1, 4)
    levy, booths, marshals = fu[:, 0], np.maximum(fu[:, 1], 1e-6), np.maximum(fu[:, 2], 0.0)
    demand = p["D0"] * np.exp(-p["k"] * levy)
    load = demand / booths
    # jam probability: a hard switch at theta, blurred by what is not known about theta
    z = np.clip((load - p["theta"]) / p["theta_width"], -60.0, 60.0)
    pj = 1.0 / (1.0 + np.exp(-z))
    crossings = pj * p["kappa"] * booths + (1.0 - pj) * demand
    x = (load / p["x0"]) ** p["n"]
    wait = p["Wm"] * x / (1.0 + x) / (1.0 + p["km"] * marshals)
    takings = levy * crossings - p["cb"] * booths
    return np.column_stack([crossings, wait, takings])
