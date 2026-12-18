"""Train one ARC-02 model on the hidden affine world: ARC-01's train.py with one more kind.
python3 -s train2.py <out.npz> <kind plain|rec|same> <D> <L> <seed> <steps> [s d]
Same data stream (seed 10000 + seed), batch, schedule and optimiser as ARC-01's train.py."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model2  # noqa: E402  (puts ../arc01 on the path)
import ad, model, tasks  # noqa: E402

out, kind, D, L, seed, steps = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
B, Tn, POBS, LR, WARM = 32, 24, 0.35, (1e-3 if D <= 64 else 7e-4), 200
P = model.init_params(56, D, L, 7, seed)
params = model.base_params(P); cfg = None
if kind in ("rec", "same"):
    s, d = int(sys.argv[7]), int(sys.argv[8])
    al = ad.param(np.full(D, 0.2, np.float32)); be = ad.param(np.ones(D, np.float32))
    cfg = {"s": s, "d": d, "alpha": al, "beta": be, "gate": None}; params = params + [al, be]
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(10_000 + seed)
log = []; t0 = time.time(); run = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, _ = tasks.haw(B, Tn, POBS, rng)
    l = ad.xent(model2.forward(P, tok, kind, cfg), xs, np.ones(xs.shape, np.float32)); ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "sec": round(time.time() - t0, 1)}); print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": kind, "D": D, "L": L, "seed": seed, "steps": steps,
                                       "rec": None if cfg is None else [cfg["s"], cfg["d"]], "log": log}))
print("saved", out, round(time.time() - t0, 1), "s")
