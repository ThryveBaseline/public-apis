"""Train one ARC-06 model. python3 -s train6.py <out.npz> <seed> <steps> <arm>
Arms (record width, training stream):
  TX    2, STATIC/HAW/SHIFT (tasks4.mix3)                      = ARC-05's TX (check6.py checks the reproduction)
  TXR   3, STATIC/HAW/SHIFT                                      the count of failed repairs is visible
  TXO   2, STATIC/HAW/SHIFT/TRI at 0.3/0.3/0.3/0.1               an outside world is experienced
  TXRO  3, STATIC/HAW/SHIFT/TRI at 0.3/0.3/0.3/0.1               both
Everything else is ARC-05's train5.py: TS model, repairing tool with grammar HAW/OFFSET/NEG/DBL, D 64, L 4, batch 32,
length 24, p_obs 0.35, Adam lr 1e-3 with 200 warm-up steps and cosine decay to 0.1, stream seed 40000 + seed."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model6  # noqa: E402
import tasks6  # noqa: E402
import ad, model  # noqa: E402

ARMS = {"TX": (2, False), "TXR": (3, False), "TXO": (2, True), "TXRO": (3, True)}
out, seed, steps, arm = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
ctx_dim, outside = ARMS[arm]
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
cfg, extra = model6.make_cfg(D, ctx_dim)
params = model.base_params(P) + extra
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(40_000 + seed)
log = []; t0 = time.time(); run = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, info = tasks6.train_batch(B, Tn, POBS, rng, outside)
    F, ctx, flag, _, _ = tasks6.record6(info, ctx_dim)
    logits, _, _ = model6.forward(P, tok, cfg, F, ctx, flag)
    l = ad.xent(logits, xs, np.ones(xs.shape, np.float32))
    ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": "TS", "D": D, "L": L, "seed": seed, "steps": steps, "tool": "repair",
                                       "grammar": list(tasks6.GRAMMAR), "arm": arm, "ctx_dim": ctx_dim,
                                       "outside": outside, "log": log}))
print("saved", round(time.time() - t0, 1), "s")
