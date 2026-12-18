"""ARC-03 model: ARC-01's cross-token loop with a learned scalar gate per token that decides how much of the deep
state of token t-1 enters the shallow layer at token t:
    h_d(t) <- beta * h_d(t) + g_t * alpha * h_s(t-1),   g_t = sigmoid(w . h_d(t) + b)
The gate reads only the current token's shallow state, so it is known before the serial step. With hard=True
(evaluation only) g_t is rounded to 0 or 1; a 0 cuts the serial link between t-1 and t."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arc01"))
import ad      # noqa: E402
import model   # noqa: E402


def forward(P, x, cfg, hard=False, force=None):
    """cfg None: plain. cfg with gate None: ungated loop. force: None, 0 or 1 overrides every gate (evaluation)."""
    if cfg is None:
        return model.forward(P, x, None), []
    H, L = P["H"], P["L"]; s, d = cfg["s"], cfg["d"]
    h = ad.embed(x, P["E"])
    for l in range(d):
        h = model.block_full(P["blocks"][l], h, H)
    B, Tn = x.shape
    caches = [[] for _ in range(d, s)]
    prev_s = None; outs = []; gates = []
    for t in range(Tn):
        ht = ad.take(h, t)
        if prev_s is not None:
            a = cfg["alpha"]
            if cfg.get("gate") is not None:
                g = ad.sigmoid(ad.add(ad.matmul(ht, cfg["gate"]["W"]), cfg["gate"]["b"]))   # (B,1)
                if force is not None:
                    g = ad.const(np.full_like(g.v, float(force)))
                elif hard:
                    g = ad.const((g.v > 0.5).astype(g.v.dtype))
                gates.append(g); a = ad.mul(a, g)
            ht = ad.add(ad.mul(cfg["beta"], ht), ad.mul(a, prev_s))
        for i, l in enumerate(range(d, s)):
            ht = model.block_step(P["blocks"][l], ht, caches[i], H)
        prev_s = ht; outs.append(ht)
    h = ad.stack(outs)
    for l in range(s, L):
        h = model.block_full(P["blocks"][l], h, H)
    return ad.matmul(ad.layernorm(h, P["gf"], P["bf"]), P["U"]), gates


def mean_all(ts):
    """Mean over every element of a list of tensors (the gate-use penalty)."""
    n = sum(t.v.size for t in ts)
    out = ad.T(np.array(sum(float(t.v.sum()) for t in ts) / n, ts[0].v.dtype), tuple(ts))
    def back(g):
        for t in ts:
            t.acc(np.full_like(t.v, g / n))
    out.back = back
    return out
