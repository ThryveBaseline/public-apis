"""ARC-06 pre-run checks. python3 -s -B check6.py <scratch dir>
1. contra_count (read off the record's surprise column) equals the count computed from the tool's predictive
   directly (probability exactly 0 at a revealed state), on every world kind.
2. record6 with width 2 is record5 exactly.
3. train6.py arm TX reproduces ARC-05's train5.py exactly (every parameter, 30 steps, seed 0).
4. A width-3 model whose third W_ctx row is zero gives the width-2 model's logits exactly."""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model6  # noqa: E402
import tasks6  # noqa: E402
import tasks5  # noqa: E402
import model  # noqa: E402

M = 7; res = {}
tok, xs, info = tasks5.mix5(3000, 24, 0.35, np.random.default_rng(7), tuple(range(8)))
pred, bad, act = tasks5.tool5(info, tasks6.GRAMMAR)
po = info["prev_o"]; seen = po[:, 1:] < M; o = np.where(seen, po[:, 1:], 0)
p = np.take_along_axis(pred[:, :-1], o[..., None], -1)[..., 0]
direct = np.zeros(po.shape, int); direct[:, 1:] = np.cumsum(seen & (p <= 0), 1)
R2 = tasks6.record6(info, 2); R5 = tasks5.record5(info, tasks6.GRAMMAR)
res["1_count_equal"] = bool((tasks6.contra_count(R2[1]) == direct).all())
res["1_min_nonzero_p"] = float(p[seen & (p > 0)].min())
res["2_record_equal"] = bool(all(np.array_equal(a, b) for a, b in zip(R2, R5)))
scr = sys.argv[1]
a5, a6 = os.path.join(scr, "chk_train5.npz"), os.path.join(scr, "chk_train6.npz")
subprocess.run([sys.executable, "-s", "-B", os.path.join(HERE, "..", "arc05", "train5.py"), a5, "0", "30"], check=True,
               capture_output=True)
subprocess.run([sys.executable, "-s", "-B", os.path.join(HERE, "train6.py"), a6, "0", "30", "TX"], check=True,
               capture_output=True)
z5, z6 = np.load(a5), np.load(a6)
keys = [k for k in z5.files if k != "meta"]
res["3_params"] = len(keys)
res["3_max_abs_diff"] = float(max(np.abs(z5[k] - z6[k]).max() for k in keys)) if set(keys) == set(
    k for k in z6.files if k != "meta") else "key mismatch"
P = model.init_params(56, 64, 4, 7, 0)
cfg2, ex2 = model6.make_cfg(64, 2); cfg3, ex3 = model6.make_cfg(64, 3)
rng = np.random.default_rng(1)
ex2[-1].v = rng.normal(0, 0.3, ex2[-1].v.shape).astype(np.float32)
ex3[-1].v = np.concatenate([ex2[-1].v, np.zeros((1, 64), np.float32)])
for a, b in zip(ex2[:-1], ex3[:-1]):
    b.v = a.v
R3 = tasks6.record6(info, 3)
l2 = model6.forward(P, tok[:200], cfg2, R2[0][:200], R2[1][:200], R2[2][:200])[0].v
l3 = model6.forward(P, tok[:200], cfg3, R3[0][:200], R3[1][:200], R3[2][:200])[0].v
res["4_logit_diff"] = float(np.abs(l2 - l3).max())
res["4_count_feature_max"] = float(R3[1][..., 2].max())
print(json.dumps(res, indent=1))
for f in (a5, a6):
    os.remove(f)
