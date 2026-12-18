"""Predictor for the sky-lichen terrace world.

Mechanism (all numbers fitted from experiments and logs, stored in params.json):

    B_1 = K                      mat starts at the terrace's own capacity K (hidden, drawn per run)
    W_0 = 0                      soil moisture starts dry
    sheen_t = B_t
    milk_t  = a * herd_t * B_t / (B_t + k + c * herd_t)
    W_t     = rho * W_{t-1} + mist_t
    B_{t+1} = B_t + (r0 + r1 * W_t / (W_t + km)) * B_t * (1 - B_t / K) - cm * milk_t

chime does nothing.  K is estimated from the first half of the episode by
weighted least squares on the noisy sheen and milk readings, then the same
recursion is run forward over the future controls.
"""
import json
import os

import numpy as np

_DEFAULT = {"a": 0.3355, "k": 0.8390, "c": 0.0681, "r0": 0.1486, "r1": 0.5975,
            "cm": 0.2502, "km": 1.9441, "rho": 0.6033,
            "ss": 0.0143, "sm0": 0.0141, "sm1": 0.0414,
            "Kmean": 0.968, "Ksd": 0.233, "Kmin": 0.60, "Kmax": 1.40}


def _load():
    p = dict(_DEFAULT)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "params.json")) as f:
            got = json.load(f)
        for key in p:
            if key in got and np.isfinite(float(got[key])):
                p[key] = float(got[key])
    except Exception:
        pass
    return p


P = _load()


def _milk(h, B, p):
    return p["a"] * h * B / (B + p["k"] + p["c"] * h)


def _run(K, u, p, B=None, W=None):
    """Run the recursion for a vector of candidate capacities K over controls u (T, >=2).

    Returns milk (G, T), sheen (G, T) and the state (B, W) after the last step.
    """
    K = np.atleast_1d(np.asarray(K, float))
    B = K.copy() if B is None else np.asarray(B, float).copy()
    W = np.zeros_like(K) if W is None else np.asarray(W, float).copy()
    T = len(u)
    milk = np.zeros((len(K), T))
    sheen = np.zeros((len(K), T))
    for t in range(T):
        h = max(float(u[t, 0]), 0.0)
        m = max(float(u[t, 1]), 0.0)
        ml = _milk(h, B, p)
        sheen[:, t] = B
        milk[:, t] = ml
        W = p["rho"] * W + m
        r = p["r0"] + p["r1"] * W / (W + p["km"])
        B = B + r * B * (1.0 - B / K) - p["cm"] * ml
        B = np.maximum(B, 1e-6)
    return milk, sheen, B, W


def _loss(K, hu, hy, p):
    milk, sheen, _, _ = _run(K, hu, p)
    ls = ((sheen - hy[None, :, 1]) / p["ss"]) ** 2
    sm = np.sqrt(p["sm0"] ** 2 + (p["sm1"] * milk) ** 2)
    lm = ((milk - hy[None, :, 0]) / sm) ** 2 + 2.0 * np.log(sm / p["sm0"])
    # weak prior: K was seen between about 0.6 and 1.4 over 42 terraces
    prior = ((np.atleast_1d(K) - p["Kmean"]) / (3.0 * p["Ksd"])) ** 2
    return ls.sum(axis=1) + lm.sum(axis=1) + prior


def _estimate_K(hu, hy, p):
    if len(hu) == 0:
        return p["Kmean"]
    lo, hi = 0.15, 2.6
    best = p["Kmean"]
    for n in (246, 61, 61):
        grid = np.linspace(lo, hi, n)
        L = _loss(grid, hu, hy, p)
        L = np.where(np.isfinite(L), L, np.inf)
        j = int(np.argmin(L))
        best = float(grid[j])
        step = grid[1] - grid[0]
        lo, hi = max(best - 1.5 * step, 0.05), best + 1.5 * step
    return best


def predict(hist_u, hist_y, future_u):
    p = P
    fu = np.asarray(future_u, float)
    fu = fu.reshape(len(fu), -1)
    hu = np.asarray(hist_u, float)
    hu = hu.reshape(len(hu), -1) if hu.size else np.zeros((0, 3))
    hy = np.asarray(hist_y, float)
    hy = hy.reshape(len(hy), -1) if hy.size else np.zeros((0, 2))
    try:
        ok = np.all(np.isfinite(hy), axis=1) if len(hy) else np.zeros(0, bool)
        if len(hu) and ok.all():
            K = _estimate_K(hu, hy, p)
        else:
            K = p["Kmean"]
    except Exception:
        K = p["Kmean"]
    if len(hu):
        _, _, B, W = _run([K], hu, p)
    else:
        B, W = np.array([K]), np.zeros(1)
    milk, sheen, _, _ = _run([K], fu, p, B=B, W=W)
    out = np.column_stack([milk[0], sheen[0]])
    if not np.all(np.isfinite(out)):
        out = np.where(np.isfinite(out), out, 0.0)
    return out
