"""ARC-03 task mixture: each sequence is either the hidden affine world (HAW, ARC-01's tasks.haw) or a STATIC world
(hidden state never changes: x_t = x_0, input u_t = 0 always). Same token encoding, same targets. The kind is not
given; the exact oracle marginalises over kind, gain and start by enumeration (49 hypotheses per sequence)."""
import numpy as np
import tasks

M = 7


def mix(B, Tn, p_obs, rng, p_static=0.5):
    tok, xs, info = tasks.haw(B, Tn, p_obs, rng, m=M)
    static = rng.random(B) < p_static
    x0 = rng.integers(0, M, B)
    if static.any():
        n = int(static.sum())
        xs[static] = x0[static][:, None]
        info["u"][static] = 0
        prev_o = info["prev_o"]; obs = info["obs"]
        po = np.full((n, Tn), M); po[:, 1:] = np.where(obs[static][:, :-1], xs[static][:, :-1], M)
        prev_o[static] = po
        tok[static] = info["u"][static] * (M + 1) + po
    info["static"] = static
    return tok, xs, info


def oracle(info, p_static=0.5):
    """Exact predictive P(x_t | u_1..t, o_0..o_{t-1}) under the mixture prior, by enumeration over
    (kind, a, x_0): HAW a in 1..6 with prior (1-p_static)/42 and u-likelihood 7^-t; STATIC prior p_static/7 with
    u-likelihood 1 if every u so far is 0 else 0."""
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    hyp_a = np.concatenate([np.repeat(np.arange(1, M), M), np.ones(M, int)])        # 49
    hyp_x = np.concatenate([np.tile(np.arange(M), M - 1), np.arange(M)])
    hyp_st = np.concatenate([np.zeros(42, bool), np.ones(M, bool)])
    with np.errstate(divide="ignore"):
        logw = np.log(np.where(hyp_st, p_static / M, (1 - p_static) / 42))[None].repeat(B, 0)
    x = np.repeat(hyp_x[None], B, 0).astype(int)        # x_{t-1} per hypothesis (x_0 at start)
    out = np.zeros((B, Tn, M)); allzero = np.ones(B, bool)
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        bad = seen[:, None] & (x != o[:, None])
        logw = np.where(bad, -np.inf, logw)
        allzero &= u[:, t] == 0
        x = np.where(hyp_st[None], x, (hyp_a[None] * x + u[:, t][:, None]) % M)
        lw = logw + np.where(hyp_st[None], np.where(allzero[:, None], 0.0, -np.inf), -(t + 1) * np.log(M))
        w = np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
        np.add.at(out[:, t], (np.repeat(np.arange(B), 49), x.ravel()), w.ravel())
    return out
