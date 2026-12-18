"""ARC-03b: train3.py with a warm start. For the first <warm> steps every gate is forced open (the model trains as the
ungated loop, and no price is charged); after that the gate and its price act as in train3.py. The gate's bias starts
at 4 (sigmoid 0.98) so that the switch from forced-open is small.
python3 -s train3b.py <out.npz> <seed> <steps> <lambda> <warm> [s d]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model3  # noqa: E402  (puts ../arc01 on the path)
import ad, model, tasks3  # noqa: E402

out, seed, steps, lam, warm = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
kind = "gated"
D, L, B, Tn, POBS, LR, WARM = 64, 4, 32, 24, 0.35, 1e-3, 200
P = model.init_params(56, D, L, 7, seed)
params = model.base_params(P); cfg = None
if kind in ("rec", "gated"):
    s, d = int(sys.argv[6]), int(sys.argv[7])
    al = ad.param(np.full(D, 0.2, np.float32)); be = ad.param(np.ones(D, np.float32))
    cfg = {"s": s, "d": d, "alpha": al, "beta": be, "gate": None}; params = params + [al, be]
    if kind == "gated":
        cfg["gate"] = {"W": ad.param(np.zeros((D, 1), np.float32)), "b": ad.param(np.full(1, 4.0, np.float32))}
        params = params + [cfg["gate"]["W"], cfg["gate"]["b"]]       # starts open: sigmoid(4) = 0.98
opt = ad.Adam(params, lr=LR)
rng = np.random.default_rng(20_000 + seed)
log = []; t0 = time.time(); run = 0.0; rg = 0.0
for it in range(1, steps + 1):
    lr = LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / steps))))
    tok, xs, info = tasks3.mix(B, Tn, POBS, rng)
    forced = it <= warm
    logits, gates = model3.forward(P, tok, cfg, force=1 if forced else None)
    l = ad.xent(logits, xs, np.ones(xs.shape, np.float32))
    if gates and lam > 0 and not forced:
        l = ad.add(l, ad.scale(model3.mean_all(gates), lam))
    ad.backward(l); opt.step(lr)
    run = 0.98 * run + 0.02 * float(l.v) if it > 1 else float(l.v)
    if gates:
        gm = float(np.mean([g.v.mean() for g in gates])); rg = 0.98 * rg + 0.02 * gm if it > 1 else gm
    if it % 200 == 0:
        log.append({"it": it, "loss_ema": round(run, 4), "gate_ema": round(rg, 4), "sec": round(time.time() - t0, 1)})
        print(json.dumps(log[-1]), flush=True)
save = {f"p{i}": p.v for i, p in enumerate(params)}
np.savez(out, **save, meta=json.dumps({"kind": kind, "D": D, "L": L, "seed": seed, "steps": steps, "lambda": lam, "warm": warm,
                                       "rec": None if cfg is None else [cfg["s"], cfg["d"]], "log": log}))
print("saved", out, round(time.time() - t0, 1), "s")
