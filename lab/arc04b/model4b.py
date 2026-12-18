"""ARC-04b model: ARC-04's model (model4, unchanged) with two optional ways to show the tool's record.

  ctx:  the record enters the token embedding, h(t) = E[x_t] + W_ctx ctx(t), so every layer, the shallow state that
        the gates read included, can attend over the tool's past surprises (the record is "in context");
  flag: the contradiction flag enters each gate's pre-activation directly, g = sigmoid(w . h + b + v * flag(t))
        (the gate is handed the verdict: a ceiling, not a learned check).
Kinds: G (ARC-04's gated model, for the reproduction check), GS (G + ctx), GF (G + flag), TS (tool always on, no
loop, + ctx). W_ctx and v start at 0. Everything else is model4.forward line for line; evaluation overrides as there."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arc04"))
import model4  # noqa: E402  (puts ../arc01 on the path)
import ad      # noqa: E402
import model   # noqa: E402


def _gate(gp, h, force, skip, fl):
    if gp is None:
        return None if force is None else ad.const(np.full(h.v.shape[:-1] + (1,), float(force), h.v.dtype))
    z = ad.add(ad.matmul(h, gp["W"]), gp["b"])
    if gp.get("v") is not None:
        z = ad.add(z, ad.mul(ad.const(fl.astype(h.v.dtype)), gp["v"]))
    g = ad.sigmoid(z)
    if force is not None:
        return ad.const(np.full_like(g.v, float(force)))
    if skip is not None:
        return ad.const(g.v * (g.v > skip))
    return g


def forward(P, x, cfg, feats, ctx, flag, force_loop=None, force_tool=None, skip=None):
    """Returns logits, loop gates (list of (B,1) per t >= 1), tool gates (list with one (B,T,1) or empty)."""
    H, L, d = P["H"], P["L"], cfg["d"]
    h = ad.embed(x, P["E"])
    if cfg.get("ctx") is not None:
        h = ad.add(h, ad.matmul(ad.const(ctx.astype(h.v.dtype)), cfg["ctx"]))
    for l in range(d):
        h = model.block_full(P["blocks"][l], h, H)
    h0 = h
    tgates = []
    if cfg["tool"] is not None:
        f = ad.matmul(ad.const(feats.astype(h.v.dtype)), cfg["tool"]["W"])
        g = _gate(cfg["tool"]["gate"], h0, force_tool, skip, flag[:, :, None])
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
            g = _gate(lp["gate"], ad.take(h0, t), force_loop, skip, flag[:, t, None])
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


def make_cfg(kind, D, dt=np.float32):
    """kind in G, GS, GF, TS. Parameter order: model4's extras for its base kind, then W_ctx, then the flag weights."""
    base = {"G": "G", "GS": "G", "GF": "G", "TS": "T"}[kind]
    cfg, extra = model4.make_cfg(base, D, dt)
    cfg["ctx"] = None
    if kind in ("GS", "TS"):
        W = ad.param(np.zeros((2, D), dt)); cfg["ctx"] = W; extra.append(W)
    for route in ("loop", "tool"):
        if cfg[route] is not None and cfg[route]["gate"] is not None:
            cfg[route]["gate"]["v"] = None
            if kind == "GF":
                v = ad.param(np.zeros(1, dt)); cfg[route]["gate"]["v"] = v; extra.append(v)
    return cfg, extra
