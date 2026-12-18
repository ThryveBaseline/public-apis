"""ARC-04 model: ARC-01's transformer with two optional extra routes into the shallow layer d, each with its own
learned gate:
  tool:  h_d(t) += g_tool(t) * W_tool f(t)          f(t): the external tool's centred log-predictive (tasks4.features)
  loop:  h_d(t) <- beta * h_d(t) + g_loop(t) * alpha * h_s(t-1)     (ARC-03's gated recirculation)
Both gates read the shallow state h_d(t) before either route is added (g = sigmoid(w . h + b)), so every gate is
known before the serial step. The tool route is parallel over t; only the loop is serial.
cfg = {"d": d, "s": s or None, "loop": None or {"alpha", "beta", "gate"}, "tool": None or {"W", "gate"}};
a gate entry None means the route is always on (gate 1).
Evaluation overrides: force_loop / force_tool (0 or 1) replace that route's gates; skip=tau sets gates below tau to
exactly 0 and keeps the others' values."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arc01"))
import ad      # noqa: E402
import model   # noqa: E402


def _gate(gp, h, force, skip):
    if gp is None:
        return None if force is None else ad.const(np.full(h.v.shape[:-1] + (1,), float(force), h.v.dtype))
    g = ad.sigmoid(ad.add(ad.matmul(h, gp["W"]), gp["b"]))
    if force is not None:
        return ad.const(np.full_like(g.v, float(force)))
    if skip is not None:
        return ad.const(g.v * (g.v > skip))
    return g


def forward(P, x, cfg, feats=None, force_loop=None, force_tool=None, skip=None):
    """Returns logits, loop gates (list of (B,1) per t >= 1), tool gates (list with one (B,T,1) or empty)."""
    if cfg is None or (cfg["loop"] is None and cfg["tool"] is None):
        return model.forward(P, x, None), [], []
    H, L, d = P["H"], P["L"], cfg["d"]
    h = ad.embed(x, P["E"])
    for l in range(d):
        h = model.block_full(P["blocks"][l], h, H)
    h0 = h                                            # shallow state: what every gate reads
    tgates = []
    if cfg["tool"] is not None:
        f = ad.matmul(ad.const(feats.astype(h.v.dtype)), cfg["tool"]["W"])
        g = _gate(cfg["tool"]["gate"], h0, force_tool, skip)
        if g is not None:
            if cfg["tool"]["gate"] is not None:
                tgates.append(g)
            f = ad.mul(f, g)
        h = ad.add(h, f)
    lp = cfg["loop"]
    if lp is None:
        for l in range(d, L):
            h = model.block_full(P["blocks"][l], h, H)
        return ad.matmul(ad.layernorm(h, P["gf"], P["bf"]), P["U"]), [], tgates
    s = cfg["s"]; B, Tn = x.shape
    caches = [[] for _ in range(d, s)]
    prev_s = None; outs = []; lgates = []
    for t in range(Tn):
        ht = ad.take(h, t)
        if prev_s is not None:
            a = lp["alpha"]
            g = _gate(lp["gate"], ad.take(h0, t), force_loop, skip)
            if g is not None:
                if lp["gate"] is not None:
                    lgates.append(g)
                a = ad.mul(a, g)
            ht = ad.add(ad.mul(lp["beta"], ht), ad.mul(a, prev_s))
        for i, l in enumerate(range(d, s)):
            ht = model.block_step(P["blocks"][l], ht, caches[i], H)
        prev_s = ht; outs.append(ht)
    h = ad.stack(outs)
    for l in range(s, L):
        h = model.block_full(P["blocks"][l], h, H)
    return ad.matmul(ad.layernorm(h, P["gf"], P["bf"]), P["U"]), lgates, tgates


def mean_all(ts):
    """Mean over every element of a list of tensors (a gate-use price)."""
    n = sum(t.v.size for t in ts)
    out = ad.T(np.array(sum(float(t.v.sum()) for t in ts) / n, ts[0].v.dtype), tuple(ts))

    def back(g):
        for t in ts:
            t.acc(np.full_like(t.v, g / n))
    out.back = back
    return out


def make_cfg(kind, D, rng_dtype=np.float32, s=3, d=1):
    """kind in P (plain), R (loop), T (tool), RT (both, always on), G (both gated)."""
    if kind == "P":
        return None, []
    cfg = {"d": d, "s": s, "loop": None, "tool": None}; extra = []
    if kind in ("R", "RT", "G"):
        al = ad.param(np.full(D, 0.2, rng_dtype)); be = ad.param(np.ones(D, rng_dtype))
        cfg["loop"] = {"alpha": al, "beta": be, "gate": None}; extra += [al, be]
    if kind in ("T", "RT", "G"):
        W = ad.param(np.zeros((7, D), rng_dtype))
        cfg["tool"] = {"W": W, "gate": None}; extra += [W]
    if kind == "G":
        for route in ("loop", "tool"):
            gp = {"W": ad.param(np.zeros((D, 1), rng_dtype)), "b": ad.param(np.full(1, 4.0, rng_dtype))}
            cfg[route]["gate"] = gp; extra += [gp["W"], gp["b"]]
    return cfg, extra
