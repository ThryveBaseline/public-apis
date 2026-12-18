"""Train one ARC-07 plain transformer (no tool, no record, no loop). python3 -s train7.py <out.npz> <seed> <steps> <arm>
Arms:
  P256   D 256, L 4, 8 heads; trained on ARC-04/05's STATIC/HAW/SHIFT stream (tasks4.mix3), the same batches TX saw.
  P256G  the same model trained on STATIC/HAW/SHIFT/NEG/DBL at 0.2 each (tasks5.mix5): the repairing tool's knowledge
         given as data instead of as a mechanism.
Schedule and optimiser are ARC-01's to ARC-06's: batch 32, length 24, p_obs 0.35, Adam lr 1e-3, 200 warm-up steps,
cosine decay to 0.1, stream seed 40000 + seed."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import tasks6  # noqa: E402  (puts ../arc05, ../arc04 and ../arc01 on the path)
import tasks5  # noqa: E402
import ad, model, tasks4  # noqa: E402

ARMS = {"P256": None, "P256G": (0, 1, 2, 3, 4)}
out, seed, steps, arm = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
kinds = ARMS[arm]
D, L, H, B, Tn, POBS, LR, WARM = 256, 4, 8, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed, H=H)
params = model.base_params(P)
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(40_000 + seed)
log = []; t0 = time.time(); run = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    if kinds is None:
        tok, xs, info = tasks4.mix3(B, Tn, POBS, rng)
    else:
        tok, xs, info = tasks5.mix5(B, Tn, POBS, rng, kinds)
    l = ad.xent(model.forward(P, tok, None), xs, np.ones(xs.shape, np.float32))
    ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": "P", "D": D, "L": L, "H": H, "seed": seed, "steps": steps, "arm": arm,
                                       "kinds": kinds, "train_sec": round(time.time() - t0, 1), "log": log}))
print("saved", round(time.time() - t0, 1), "s")
