import numpy as np, ad, model
r = np.random.default_rng(0)
P = model.init_params(V=11, D=16, L=3, nout=5, seed=1, H=2, f=np.float64)
x = r.integers(0, 11, (3, 7)); y = r.integers(0, 5, (3, 7)); m = (r.random((3, 7)) > 0.3).astype(float)
D = 16
gate = {"W": ad.param(r.normal(0, .3, (D, D))), "b": ad.param(r.normal(0, .3, D))}
alpha = ad.param(r.uniform(0.1, 0.4, D)); beta = ad.param(r.uniform(0.7, 1.0, D))
def loss(rec):
    return ad.xent(model.forward(P, x, rec), y, m)
for name, rec in [("plain", None), ("rec", {"s": 3, "d": 1, "alpha": alpha, "beta": beta, "gate": gate}),
                  ("rec02", {"s": 2, "d": 0, "alpha": alpha, "beta": beta, "gate": None})]:
    params = model.base_params(P) + ([alpha, beta, gate["W"], gate["b"]] if rec else [])
    for p in params: p.g = None
    l = loss(rec); ad.backward(l)
    worst = 0
    for p in params:
        if p.g is None: continue
        for _ in range(4):
            i = tuple(r.integers(0, s) for s in p.v.shape)
            old = p.v[i]; eps = 1e-6
            p.v[i] = old + eps; lp = loss(rec).v; p.v[i] = old - eps; lm = loss(rec).v; p.v[i] = old
            num = (lp - lm) / (2 * eps); an = p.g[i]
            worst = max(worst, abs(num - an) / max(1e-7, abs(num) + abs(an)))
    print(name, "loss", float(l.v), "worst rel err", worst)
# alpha = 0 sequential == parallel
rec0 = model.rec_cfg(3, 1, 0.0)
a = model.forward(P, x, None).v; b = model.forward(P, x, rec0).v
print("seq(alpha=0) vs parallel max abs diff", np.abs(a - b).max())
