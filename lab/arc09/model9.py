"""ARC-09 model: one set of weights, four architectures.

The network is ARC-04's RT model (model4: a recirculation loop and an external tool route, both always on), with
ARC-04b's record route (W_ctx). The record's input is widened by a one-hot of the configuration, so the shared
weights know which architecture they are running:
  ctx9(t) = [record(t) if the tool is on else 0, onehot(conf)]     (width 2 + 4; W_ctx starts at 0, as in ARC-04b)

Configurations (CONFS, as (loop, tool)):
  0 plain   no loop, no tool, no record
  1 loop    ARC-01's cross-time recirculation (layers 1-2 run serially, fed the previous step's layer-3 state)
  2 tool    ARC-05's repairing tool (features at layer 1) and its record
  3 both    loop and tool

Each configuration runs model4b.forward (file unchanged) on a cfg dict whose routes point to the same parameter
objects. A route that is off is None, so the plain and tool configurations take the parallel path and only the loop
configurations take the serial one."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc04b"))
import model4b  # noqa: E402  (puts ../arc04 and ../arc01 on the path)
import model4  # noqa: E402
import ad  # noqa: E402

CONFS = ((False, False), (True, False), (False, True), (True, True))
CNAMES = ("plain", "loop", "tool", "both")
NC = len(CONFS)


def make(D, dt=np.float32):
    """Shared routes. Parameter order after the base parameters: loop alpha, loop beta, tool W (model4 'RT'), W_ctx."""
    cfg, extra = model4.make_cfg("RT", D, dt)
    W = ad.param(np.zeros((2 + NC, D), dt)); extra.append(W)
    cfg["ctx"] = W
    return cfg, extra


def cfg_for(base, c):
    lp, tl = CONFS[c]
    return {"d": base["d"], "s": base["s"], "loop": base["loop"] if lp else None,
            "tool": base["tool"] if tl else None, "ctx": base["ctx"]}


def ctx_for(ctx, c):
    B, Tn, _ = ctx.shape
    oh = np.zeros((B, Tn, NC), np.float32); oh[..., c] = 1.0
    rec = ctx.astype(np.float32) if CONFS[c][1] else np.zeros(ctx.shape, np.float32)
    return np.concatenate([rec, oh], -1)


def forward(P, tok, base, F, ctx, flag, c):
    """Logits of configuration c."""
    return model4b.forward(P, tok, cfg_for(base, c), F, ctx_for(ctx, c), flag)[0]
