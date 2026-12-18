"""Train one ARC-05 model on ARC-04's STATIC/HAW/SHIFT mixture (same schedule, optimiser and training stream).
python3 -s train5.py <out.npz> <seed> <steps>
The model is ARC-04b's TS (tool always on, no loop, the tool's record in context), unchanged. The one difference is
the tool: tasks5's repairing tool with grammar HAW, OFFSET, NEG, DBL in place of ARC-04's HAW-only tool. Only STATIC,
HAW and SHIFT sequences are seen in training."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arc04b"))
import model4b  # noqa: E402
import tasks5  # noqa: E402
import ad, model, model4, tasks4  # noqa: E402

out, seed, steps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
kind, lam_l, lam_t, warm = "TS", 0.0, 0.0, 0
GRAMMAR = ("HAW", "OFFSET", "NEG", "DBL")
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
cfg, extra = model4b.make_cfg(kind, D)
params = model.base_params(P) + extra
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(40_000 + seed)
gated = kind in ("GS", "GF")
log = []; t0 = time.time(); run = 0.0; rl = rt = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, info = tasks4.mix3(B, Tn, POBS, rng)
    F, ctx, flag, _, _ = tasks5.record5(info, GRAMMAR)
    forced = gated and it <= warm
    logits, gl, gt = model4b.forward(P, tok, cfg, F, ctx, flag, force_loop=1 if forced else None,
                                     force_tool=1 if forced else None)
    l = ad.xent(logits, xs, np.ones(xs.shape, np.float32))
    if not forced:
        if gl and lam_l > 0:
            l = ad.add(l, ad.scale(model4.mean_all(gl), lam_l))
        if gt and lam_t > 0:
            l = ad.add(l, ad.scale(model4.mean_all(gt), lam_t))
    ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    if gl:
        m = float(np.mean([g.v.mean() for g in gl])); rl = 0.98 * rl + 0.02 * m if it > 1 else m
    if gt:
        m = float(gt[0].v.mean()); rt = 0.98 * rt + 0.02 * m if it > 1 else m
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "gate_loop_ema": round(rl, 4), "gate_tool_ema": round(rt, 4),
                    "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": kind, "D": D, "L": L, "seed": seed, "steps": steps, "price_loop": lam_l,
                                       "price_tool": lam_t, "warm": warm, "tool": "repair",
                                       "grammar": list(GRAMMAR), "log": log}))
print("saved", round(time.time() - t0, 1), "s")
