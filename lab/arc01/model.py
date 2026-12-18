"""Small pre-LN causal transformer with optional recirculation.

Residual stream h_l(t): h_0 = embedding, h_{l+1} = block_l(h_l). Recirculation (s, d, alpha, beta):
for t >= 1,  h_d(t) <- beta * h_d(t) + alpha * h_s(t-1),  with d < s.
alpha and beta may be scalars or per-dimension vectors; an optional token-conditioned gate
multiplies alpha by sigmoid(h_d(t) @ Wg + bg) (the 'adaptive' form).
Blocks below d and at or above s run over the whole sequence at once; blocks d..s-1 run token by token."""
import numpy as np
import ad

def init_params(V, D, L, nout, seed, H=4, mlp=4, f=np.float32):
    r = np.random.default_rng(seed)
    def w(i, o, s=None): return ad.param(r.normal(0, s if s else 1 / np.sqrt(i), (i, o)).astype(f))
    P = {"E": ad.param(r.normal(0, 1, (V, D)).astype(f) * 0.5), "H": H, "L": L, "D": D}
    P["blocks"] = []
    for l in range(L):
        P["blocks"].append({
            "g1": ad.param(np.ones(D, f)), "b1": ad.param(np.zeros(D, f)),
            "Wqkv": w(D, 3 * D), "Wo": w(D, D, 1 / np.sqrt(D) / np.sqrt(2 * L)),
            "g2": ad.param(np.ones(D, f)), "b2": ad.param(np.zeros(D, f)),
            "W1": w(D, mlp * D), "W2": w(mlp * D, D, 1 / np.sqrt(mlp * D) / np.sqrt(2 * L))})
    P["gf"] = ad.param(np.ones(D, f)); P["bf"] = ad.param(np.zeros(D, f)); P["U"] = w(D, nout)
    return P

def base_params(P):
    out = [P["E"], P["gf"], P["bf"], P["U"]]
    for b in P["blocks"]: out += [b[k] for k in ("g1", "b1", "Wqkv", "Wo", "g2", "b2", "W1", "W2")]
    return out

def block_full(b, h, H):
    a = ad.attn_full(ad.matmul(ad.layernorm(h, b["g1"], b["b1"]), b["Wqkv"]), H)
    h = ad.add(h, ad.matmul(a, b["Wo"]))
    m = ad.matmul(ad.gelu(ad.matmul(ad.layernorm(h, b["g2"], b["b2"]), b["W1"])), b["W2"])
    return ad.add(h, m)

def block_step(b, h, cache, H):
    cache.append(ad.matmul(ad.layernorm(h, b["g1"], b["b1"]), b["Wqkv"]))
    a = ad.attn_step(cache, H)
    h = ad.add(h, ad.matmul(a, b["Wo"]))
    m = ad.matmul(ad.gelu(ad.matmul(ad.layernorm(h, b["g2"], b["b2"]), b["W1"])), b["W2"])
    return ad.add(h, m)

def forward(P, x, rec=None, return_states=False):
    """x: (B,T) int tokens -> logits (B,T,nout). rec: None or dict(s, d, alpha, beta, gate)
    where alpha/beta are ad.T (scalar or (D,)), gate None or dict(W, b)."""
    H = P["H"]; L = P["L"]
    h = ad.embed(x, P["E"])
    states = [h]
    if rec is None or rec.get("off"):
        for l in range(L):
            h = block_full(P["blocks"][l], h, H); states.append(h)
    else:
        s, d = rec["s"], rec["d"]; assert 0 <= d < s <= L
        for l in range(d):
            h = block_full(P["blocks"][l], h, H); states.append(h)
        B, Tn = x.shape
        caches = [[] for _ in range(d, s)]
        prev_s = None; outs = []
        for t in range(Tn):
            ht = ad.take(h, t)
            if prev_s is not None:
                a = rec["alpha"]
                if rec.get("gate") is not None:
                    g = ad.sigmoid(ad.add(ad.matmul(ht, rec["gate"]["W"]), rec["gate"]["b"]))
                    a = ad.mul(a, g)
                src = prev_s
                if rec.get("norm"):   # paper form: deep state rescaled to the destination's L2 norm (factor held constant)
                    r_ = np.linalg.norm(ht.v, axis=-1, keepdims=True) / (np.linalg.norm(prev_s.v, axis=-1, keepdims=True) + 1e-6)
                    src = ad.mul(prev_s, ad.const(r_.astype(prev_s.v.dtype)))
                ht = ad.add(ad.mul(rec["beta"], ht), ad.mul(a, src))
            for i, l in enumerate(range(d, s)):
                ht = block_step(P["blocks"][l], ht, caches[i], H)
            prev_s = ht; outs.append(ht)
        h = ad.stack(outs)
        for l in range(s, L):
            h = block_full(P["blocks"][l], h, H); states.append(h)
    logits = ad.matmul(ad.layernorm(h, P["gf"], P["bf"]), P["U"])
    return (logits, states) if return_states else logits

def rec_cfg(s, d, alpha, beta=None, D=None, gate=None):
    a = ad.const(np.asarray(alpha, float)); b = ad.const(np.asarray(1 - alpha if beta is None else beta, float))
    return {"s": s, "d": d, "alpha": a, "beta": b, "gate": gate}
