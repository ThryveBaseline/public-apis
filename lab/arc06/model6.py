"""ARC-06 model: ARC-04b's TS (model4b, unchanged file), with the record's width as a parameter.
make_cfg(D, ctx_dim): model4b.make_cfg("TS", D) with W_ctx of shape (ctx_dim, D), zeros at the start as in ARC-04b.
With ctx_dim 2 it is model4b's TS exactly. forward is model4b.forward."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arc04b"))
import model4b  # noqa: E402
import ad  # noqa: E402

forward = model4b.forward


def make_cfg(D, ctx_dim, dt=np.float32):
    cfg, extra = model4b.make_cfg("TS", D, dt)
    if ctx_dim != 2:
        assert extra[-1] is cfg["ctx"]
        W = ad.param(np.zeros((ctx_dim, D), dt)); extra[-1] = W; cfg["ctx"] = W
    return cfg, extra
