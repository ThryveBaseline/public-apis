"""ARC-02 model variants, beside ARC-01's model.py (unchanged, imported).

same      the loop d..s-1 run twice on the same token: the second pass reads beta*h_d + alpha*h_s of
          the same token. Weights shared, all tokens in parallel. Extra depth, no state passed
          between tokens except through attention, as in the plain model.
rec       ARC-01's cross-token loop (model.forward with rec), one pass per token: layer d at token t
          reads beta*h_d(t) + alpha*h_s(t-1).
same@K    evaluation only: the trained same-token loop run K extra times instead of once (K = 0 skips it).
rec_ablate  the trained cross-token loop evaluated with its channel cut (alpha = 0) or fed from another
          sequence of the batch (rows shifted by one), to measure how much the model relies on it.
"""
import os
import sys

import numpy as np

ARC01 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arc01")
sys.path.insert(0, ARC01)
import ad      # noqa: E402
import model   # noqa: E402


def forward_same(P, x, cfg):
    H, L = P["H"], P["L"]; s, d = cfg["s"], cfg["d"]
    h = ad.embed(x, P["E"])
    for l in range(d):
        h = model.block_full(P["blocks"][l], h, H)
    hd = h
    for l in range(d, s):
        h = model.block_full(P["blocks"][l], h, H)
    for _ in range(cfg.get("iters", 1)):   # trained with 1 extra pass; other counts only at evaluation
        h = ad.add(ad.mul(cfg["beta"], hd), ad.mul(cfg["alpha"], h))
        for l in range(d, s):
            h = model.block_full(P["blocks"][l], h, H)
    for l in range(s, L):
        h = model.block_full(P["blocks"][l], h, H)
    return ad.matmul(ad.layernorm(h, P["gf"], P["bf"]), P["U"])


def forward_rec_shuffled(P, x, rec):
    """model.forward's loop path, except that layer d at token t reads h_s(t-1) of the NEXT sequence in
    the batch (rows rolled by one): same statistics, wrong sequence. Evaluation only."""
    H, L = P["H"], P["L"]; s, d = rec["s"], rec["d"]
    h = ad.embed(x, P["E"])
    for l in range(d):
        h = model.block_full(P["blocks"][l], h, H)
    B, Tn = x.shape
    caches = [[] for _ in range(d, s)]
    prev_s = None; outs = []
    for t in range(Tn):
        ht = ad.take(h, t)
        if prev_s is not None:
            src = ad.const(np.roll(prev_s.v, 1, axis=0))
            ht = ad.add(ad.mul(rec["beta"], ht), ad.mul(rec["alpha"], src))
        for i, l in enumerate(range(d, s)):
            ht = model.block_step(P["blocks"][l], ht, caches[i], H)
        prev_s = ht; outs.append(ht)
    h = ad.stack(outs)
    for l in range(s, L):
        h = model.block_full(P["blocks"][l], h, H)
    return ad.matmul(ad.layernorm(h, P["gf"], P["bf"]), P["U"])


def forward(P, x, kind, cfg):
    if kind == "plain":
        return model.forward(P, x, None)
    if kind == "rec":
        return model.forward(P, x, cfg)
    if kind == "same":
        return forward_same(P, x, cfg)
    if kind.startswith("same@"):          # evaluation only: the same-token loop run K extra times (K = 0: no loop)
        c = dict(cfg); c["iters"] = int(kind[5:])
        return forward_same(P, x, c)
    if kind == "rec_cut":
        c = dict(cfg); c["alpha"] = ad.const(np.zeros_like(cfg["alpha"].v))
        return model.forward(P, x, c)
    if kind == "rec_shuffled":
        return forward_rec_shuffled(P, x, cfg)
    raise ValueError(kind)
