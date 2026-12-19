"""Train one ARC-09 supernet. python3 -s train9.py <out.npz> <seed> <steps> <arm>
Arms:
  S   the training stream of ARC-05's TX: tasks4.mix3 (STATIC/HAW/SHIFT) from default_rng(40000 + seed), batch for
      batch the same data TX saw
  SO  the stream of ARC-06's TXO: STATIC/HAW/SHIFT/TRI at 0.3/0.3/0.3/0.1 from default_rng(40000 + seed)
At every step one configuration (model9.CONFS) is drawn uniformly from default_rng(50000 + seed), a separate
generator, so the data stream is untouched; the step's loss is that configuration's.
Everything else is ARC-05/06's: D 64, L 4, 4 heads, batch 32, length 24, p_obs 0.35, the repairing tool with
grammar HAW/OFFSET/NEG/DBL and its record of width 2 (tasks6.record6), Adam lr 1e-3, 200 warm-up steps, cosine
decay to 0.1."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model9  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import tasks6  # noqa: E402
import ad, model  # noqa: E402

ARMS = {"S": False, "SO": True}
out, seed, steps, arm = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
outside = ARMS[arm]
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
base, extra = model9.make(D)
params = model.base_params(P) + extra
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(40_000 + seed)
crng = np.random.default_rng(50_000 + seed)
log = []; t0 = time.time(); ema = [None] * model9.NC; n = [0] * model9.NC
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, info = tasks6.train_batch(B, Tn, POBS, rng, outside)
    F, ctx, flag, _, _ = tasks6.record6(info, 2)
    c = int(crng.integers(model9.NC))
    logits = model9.forward(P, tok, base, F, ctx, flag, c)
    l = ad.xent(logits, xs, np.ones(xs.shape, np.float32))
    ad.backward(l); opt.step(lr)
    v = float(l.v); n[c] += 1
    ema[c] = v if ema[c] is None else 0.95 * ema[c] + 0.05 * v
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": {model9.CNAMES[k]: (round(ema[k], 4) if ema[k] is not None else None)
                                           for k in range(model9.NC)}, "steps_by_conf": list(n),
                    "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": "SUPER", "D": D, "L": L, "seed": seed, "steps": steps,
                                       "tool": "repair", "grammar": list(tasks6.GRAMMAR), "arm": arm,
                                       "confs": list(model9.CNAMES), "outside": outside, "log": log}))
print("saved", round(time.time() - t0, 1), "s")
