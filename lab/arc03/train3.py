"""Train one ARC-03 model on the HAW/STATIC mixture.
python3 -s train3.py <out.npz> <kind plain|rec|gated> <seed> <steps> <lambda> [s d]
ARC-01's schedule and optimiser; data: tasks3.mix with p_static 0.5. Loss: cross-entropy + lambda * mean gate."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model3  # noqa: E402  (puts ../arc01 on the path)
import ad, model, tasks3  # noqa: E402

out, kind, seed, steps, lam = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
params = model.base_params(P); cfg = None
if kind in ("rec", "gated"):
    s, d = int(sys.argv[6]), int(sys.argv[7])
    al = ad.param(np.full(D, 0.2, np.float32)); be = ad.param(np.ones(D, np.float32))
    cfg = {"s": s, "d": d, "alpha": al, "beta": be, "gate": None}; params = params + [al, be]
    if kind == "gated":
        cfg["gate"] = {"W": ad.param(np.zeros((D, 1), np.float32)), "b": ad.param(np.full(1, 2.0, np.float32))}
        params = params + [cfg["gate"]["W"], cfg["gate"]["b"]]       # starts open: sigmoid(2) = 0.88
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(20_000 + seed)
log = []; t0 = time.time(); run = 0.0; rg = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, info = tasks3.mix(B, Tn, POBS, rng)
    logits, gates = model3.forward(P, tok, cfg)
    l = ad.xent(logits, xs, np.ones(xs.shape, np.float32))
    if gates and lam > 0:
        l = ad.add(l, ad.scale(model3.mean_all(gates), lam))
    ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    if gates:
        gm = float(np.mean([g.v.mean() for g in gates])); rg = 0.98 * rg + 0.02 * gm if it > 1 else gm
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "gate_ema": round(rg, 4), "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": kind, "D": D, "L": L, "seed": seed, "steps": steps, "lambda": lam,
                                       "rec": None if cfg is None else [cfg["s"], cfg["d"]], "log": log}))
print("saved", out, round(time.time() - t0, 1), "s")
