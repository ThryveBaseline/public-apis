"""E2: adaptive recirculation on a frozen base (alpha, beta, token-conditioned gate) vs full fine-tuning.
python3 -s retrofit.py <models dir> <out dir> <seed>"""
import sys, json, os, time, numpy as np, ad, model, tasks
MD, OD, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.argv = sys.argv[:1] + [MD, OD, "none"]
import evalarc as E
STEPS, B, Tn, POBS, WARM = 1000, 32, 24, 0.35, 100
def sched(lr0, it): return lr0 * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * it / STEPS)))
res = {}
for arm in ("adaptive", "finetune"):
    P, _, meta = E.load(f"P4_s{seed}"); D = meta["D"]
    rng = np.random.default_rng(20_000 + seed)
    if arm == "adaptive":
        al = ad.param(np.full(D, 0.2, np.float32)); be = ad.param(np.ones(D, np.float32))
        gate = {"W": ad.param(np.zeros((D, D), np.float32)), "b": ad.param(np.zeros(D, np.float32))}
        rec = {"s": 3, "d": 1, "alpha": al, "beta": be, "gate": gate}; params = [al, be, gate["W"], gate["b"]]; lr0 = 1e-3
    else:
        rec = None; params = model.base_params(P); lr0 = 3e-4
    opt = ad.Adam(params, lr=lr0); t0 = time.time()
    for it in range(1, STEPS + 1):
        tok, xs, _ = tasks.haw(B, Tn, POBS, rng)
        l = ad.xent(model.forward(P, tok, rec), xs, np.ones(xs.shape, np.float32)); ad.backward(l)
        if arm == "adaptive":
            for p in model.base_params(P): p.g = None
        opt.step(sched(lr0, it))
    res[arm] = {"sec": round(time.time() - t0, 1)}
    for split in ("dev", "ID", "LONG", "SPARSE"):
        ds = E.dataset(split); res[arm][split] = E.metrics(E.probs(P, ds["tok"], rec), ds)[0]
    if arm == "adaptive":
        res[arm]["alpha_mean"] = float(al.v.mean()); res[arm]["beta_mean"] = float(be.v.mean())
    print(arm, {k: round(v["excess_nll"], 4) for k, v in res[arm].items() if isinstance(v, dict)}, flush=True)
json.dump(res, open(os.path.join(OD, f"e2_s{seed}.json"), "w"), indent=1)
