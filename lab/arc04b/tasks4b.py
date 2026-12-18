"""ARC-04b inputs: ARC-04's worlds and tool (tasks4, unchanged), plus the tool's track record.

record(info) returns, for each position t, what the network may be given about how the tool has done so far:
  F     (B,T,7)  the tool's centred log-predictive for x_t (ARC-04's features, unchanged);
  ctx   (B,T,2)  the tool's record at the state revealed in token t: [surprise, revealed], where
                 surprise = -log(p_tool(o_{t-1}) + 1e-3) / log(1e3), computed from the tool's predictive at t-1,
                 which was made before o_{t-1} was revealed; both are 0 when nothing is revealed in token t;
  flag  (B,T)    1 once the tool has been contradicted at or before t (ARC-04's `bad`, as a number);
  bad   (B,T)    the same, as a boolean, for the evaluator.
Everything at position t uses only u_1..u_t and o_0..o_{t-1}, which token t already carries: no target information.
On HAW rows the exact filter never gives the true state probability 0, so surprise stays below
log(42)/log(1e3) = 0.54; a contradiction gives surprise exactly 1."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc04"))
sys.path.insert(0, os.path.join(HERE, "..", "arc01"))
import tasks4  # noqa: E402

M = tasks4.M
LOGK = np.log(1e3)


def record(info):
    pred, bad = tasks4.tool(info)
    prev_o = info["prev_o"]; B, Tn = prev_o.shape
    ctx = np.zeros((B, Tn, 2), np.float32)
    seen = prev_o[:, 1:] < M
    o = np.where(seen, prev_o[:, 1:], 0)
    p = np.take_along_axis(pred[:, :-1], o[..., None], -1)[..., 0]
    ctx[:, 1:, 0] = np.where(seen, -np.log(p + 1e-3) / LOGK, 0.0)
    ctx[:, 1:, 1] = seen
    return tasks4.features(pred), ctx, bad.astype(np.float32), bad
