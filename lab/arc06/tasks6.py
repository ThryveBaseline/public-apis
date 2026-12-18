"""ARC-06 worlds and record: ARC-05's (tasks5, file unchanged) plus three worlds outside the repair grammar, and a
count of the tool's failed repairs.

Extra kinds, added to tasks5.KIND_MC at import (tasks5.py itself is not modified):
  TRI     x_t = a x_{t-1} + 3 u_t          (kind 5; the one outside world that some arms see in training)
  NEGOFF  x_t = a x_{t-1} - u_t + c        (kind 6; test only: NEG composed with OFFSET)
  QUAD    x_t = a x_{t-1} + 4 u_t          (kind 7; test only)
No family of the grammar (HAW, OFFSET, NEG, DBL) fits any of them.

contra_count(ctx): for each position t, how many revealed states up to and including the one revealed at t were
  given probability 0 by the family that was active when it was predicted. The first is the HAW family's
  contradiction (the tool starts on HAW); each later one is a failed repair. Read off record5's surprise column: a
  probability of exactly 0 gives surprise exactly 1; every non-zero probability of the exact filter is at least
  1/252, which gives surprise below 0.78 (check6.py checks the count against the tool's predictive directly).
record6(info, ctx_dim): record5 with the full grammar. With ctx_dim 3 the record has a third column,
  min(contra_count / 4, 1).
train_batch(B, Tn, p_obs, rng, outside): the training stream. outside=False is tasks4.mix3 (ARC-04 and ARC-05's
  stream); outside=True is mix5 with STATIC, HAW, SHIFT, TRI at 0.3, 0.3, 0.3, 0.1."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc05"))
import tasks5  # noqa: E402
import tasks4  # noqa: E402

tasks5.KIND_MC.setdefault(5, (3, 0))
tasks5.KIND_MC.setdefault(6, (tasks5.M - 1, "c"))
tasks5.KIND_MC.setdefault(7, (4, 0))
GRAMMAR = ("HAW", "OFFSET", "NEG", "DBL")
TRAIN_OUT = ((0, 1, 2, 5), (0.3, 0.3, 0.3, 0.1))
NAMES = {0: "static", 1: "haw", 2: "shift", 3: "neg", 4: "dbl", 5: "tri", 6: "negoff", 7: "quad"}


def contra_count(ctx):
    hit = (ctx[..., 1] > 0) & (ctx[..., 0] > 0.99)
    return np.cumsum(hit, axis=1)


def record6(info, ctx_dim):
    F, ctx, flag, bad, act = tasks5.record5(info, GRAMMAR)
    if ctx_dim == 2:
        return F, ctx, flag, bad, act
    assert ctx_dim == 3
    rep = np.minimum(contra_count(ctx) / 4.0, 1.0)[..., None].astype(np.float32)
    return F, np.concatenate([ctx, rep], -1), flag, bad, act


def train_batch(B, Tn, p_obs, rng, outside):
    if not outside:
        return tasks4.mix3(B, Tn, p_obs, rng)
    return tasks5.mix5(B, Tn, p_obs, rng, *TRAIN_OUT)
