"""Train one ARC-04 model on the STATIC/HAW/SHIFT mixture.
python3 -s train4.py <out.npz> <kind P|R|T|RT|G> <seed> <steps> <price_loop> <price_tool> <warm>
ARC-01's schedule and optimiser (as ARC-03). Loss: cross-entropy, plus for kind G after the warm phase
price_loop * mean loop gate + price_tool * mean tool gate. During the first <warm> steps a G model's gates are
forced open and no price is charged (ARC-03b's warm start). Loop: s=3, d=1; tool enters at d=1."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model4  # noqa: E402  (puts ../arc01 on the path)
import ad, model, tasks4  # noqa: E402

out, kind, seed, steps = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
lam_l, lam_t, warm = float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
cfg, extra = model4.make_cfg(kind, D)
params = model.base_params(P) + extra
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(40_000 + seed)
log = []; t0 = time.time(); run = 0.0; rl = rt = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, info = tasks4.mix3(B, Tn, POBS, rng)
    F = tasks4.features(tasks4.tool(info)[0])
    forced = kind == "G" and it <= warm
    logits, gl, gt = model4.forward(P, tok, cfg, F, force_loop=1 if forced else None,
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
                                       "price_tool": lam_t, "warm": warm, "log": log}))
print("saved", round(time.time() - t0, 1), "s")
