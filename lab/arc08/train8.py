"""Train one ARC-08 model. python3 -s train8.py <out.npz> <seed> <steps> <arm>
Arms (tool, training stream):
  LX0  LAZY tool; STATIC/HAW/SHIFT (tasks4.mix3: the same batches TX saw)
  LXS  LAZY tool; STATIC/HAW/SHIFT/SQR at 0.3/0.3/0.3/0.1 (one world outside even the grown space, SQR, as ARC-06's
       TXO saw one world outside its grammar)
The model is ARC-06's: ARC-04b's TS with a width-2 record (model6), from the LAZY tool (tasks8.record8). Schedule and
optimiser as ARC-05/06 (4000 steps, D 64, L 4, batch 32, length 24, p_obs 0.35, Adam lr 1e-3, 200 warm-up steps,
cosine decay to 0.1, stream seed 40000 + seed)."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tasks8  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import model6  # noqa: E402
import ad, model, tasks4  # noqa: E402

ARMS = {"LX0": None, "LXS": ((0, 1, 2, 8), (0.3, 0.3, 0.3, 0.1))}
out, seed, steps, arm = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
stream = ARMS[arm]
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
cfg, extra = model6.make_cfg(D, 2)
params = model.base_params(P) + extra
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(40_000 + seed)
log = []; t0 = time.time(); run = 0.0; grown = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    if stream is None:
        tok, xs, info = tasks4.mix3(B, Tn, POBS, rng)
    else:
        tok, xs, info = tasks8.mix8(B, Tn, POBS, rng, *stream)
    F, ctx, flag, _, g, _ = tasks8.record8(info)
    logits, _, _ = model6.forward(P, tok, cfg, F, ctx, flag)
    l = ad.xent(logits, xs, np.ones(xs.shape, np.float32))
    ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    grown = 0.98 * grown + 0.02 * float(g.any(1).mean()) if it > 1 else float(g.any(1).mean())
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "grown_ema": round(grown, 4), "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": "TS", "D": D, "L": L, "seed": seed, "steps": steps, "tool": "lazy",
                                       "arm": arm, "ctx_dim": 2, "stream": stream, "log": log}))
print("saved", round(time.time() - t0, 1), "s")
