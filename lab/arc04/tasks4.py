"""ARC-04 worlds: a three-kind mixture, and an external tool that is exact for one kind and wrong for another.

Kinds, drawn per sequence (prior 1/3 each), all with ARC-01's token encoding (u_t, o_{t-1}) and target x_t:
  STATIC  x_t = x_0, input u_t = 0 always (ARC-03's STATIC);
  HAW     x_t = (a x_{t-1} + u_t) mod 7, a in 1..6 (ARC-01's hidden affine world);
  SHIFT   x_t = (a x_{t-1} + u_t + c) mod 7, a in 1..6, c in 1..6 (a world the tool's model does not contain).
The state is revealed after each step with probability p_obs.

oracle4: the exact predictive under the mixture prior, by enumeration over 7 + 42 + 252 = 301 hypotheses.
tool: the exact HAW filter (ARC-01's tasks.bayes), which knows nothing of STATIC or SHIFT. When a revealed state
contradicts every HAW hypothesis, it restarts from a uniform gain with the state set to the revealed value. It also
returns whether it has been contradicted at or before each step."""
import numpy as np
import tasks

M = 7


def mix3(B, Tn, p_obs, rng, p=(1 / 3, 1 / 3, 1 / 3)):
    tok, xs, info = tasks.haw(B, Tn, p_obs, rng, m=M)
    kind = rng.choice(3, size=B, p=np.asarray(p, float))        # 0 STATIC, 1 HAW, 2 SHIFT
    c = rng.integers(1, M, B)
    x0 = rng.integers(0, M, B)
    a = info["a"]; u = info["u"]; obs = info["obs"]
    for i in np.where(kind != 1)[0]:
        if kind[i] == 0:
            u[i] = 0; xs[i] = x0[i]
        else:
            x = x0[i]
            for t in range(Tn):
                x = (a[i] * x + u[i, t] + c[i]) % M; xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=kind, c=np.where(kind == 2, c, 0), static=kind == 0)
    return u * (M + 1) + prev_o, xs, info


def _hyps():
    ks, As, Cs, Xs = [], [], [], []
    for x in range(M):
        ks.append(0); As.append(1); Cs.append(0); Xs.append(x)
    for a in range(1, M):
        for x in range(M):
            ks.append(1); As.append(a); Cs.append(0); Xs.append(x)
    for a in range(1, M):
        for c in range(1, M):
            for x in range(M):
                ks.append(2); As.append(a); Cs.append(c); Xs.append(x)
    return np.array(ks), np.array(As), np.array(Cs), np.array(Xs)


def oracle4(info, p=(1 / 3, 1 / 3, 1 / 3)):
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    hk, ha, hc, hx = _hyps(); H = len(hk)
    n_in = np.array([M, (M - 1) * M, (M - 1) * (M - 1) * M])
    with np.errstate(divide="ignore"):
        logw = np.log(np.asarray(p, float)[hk] / n_in[hk])[None].repeat(B, 0)
    x = np.repeat(hx[None], B, 0).astype(int)
    out = np.zeros((B, Tn, M)); allzero = np.ones(B, bool); st = (hk == 0)[None]
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        logw = np.where(seen[:, None] & (x != o[:, None]), -np.inf, logw)
        allzero &= u[:, t] == 0
        x = np.where(st, x, (ha[None] * x + u[:, t][:, None] + hc[None]) % M)
        lw = logw + np.where(st, np.where(allzero[:, None], 0.0, -np.inf), -(t + 1) * np.log(M))
        w = np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
        np.add.at(out[:, t], (np.repeat(np.arange(B), H), x.ravel()), w.ravel())
    return out


def tool(info):
    """HAW filter with restart. Returns (pred (B,T,M), contradicted_so_far (B,T) bool)."""
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    A = np.arange(1, M); xg = np.arange(M)
    post = np.full((B, M - 1, M), 1.0 / ((M - 1) * M))
    out = np.zeros((B, Tn, M)); bad = np.zeros((B, Tn), bool); ever = np.zeros(B, bool)
    bi = np.repeat(np.arange(B), (M - 1) * M); ai = np.tile(np.repeat(np.arange(M - 1), M), B)
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        if seen.any():
            mask = (xg[None, :] == o[:, None]).astype(float)
            new = post * np.where(seen[:, None, None], mask[:, None, :], 1.0)
            tot = new.sum((1, 2))
            dead = seen & (tot <= 0)
            ever |= dead
            reset = np.zeros_like(post); reset[:, :, :] = mask[:, None, :] / (M - 1)
            new = np.where(dead[:, None, None], reset, new)
            post = new / new.sum((1, 2), keepdims=True)
        bad[:, t] = ever
        nxt = ((A[:, None] * xg[None, :])[None] + u[:, t][:, None, None]) % M
        newp = np.zeros_like(post)
        np.add.at(newp, (bi, ai, nxt.reshape(-1)), post.reshape(-1))
        post = newp
        out[:, t] = post.sum(1)
    return out, bad


def features(pred):
    """What the network receives from the tool: centred log-probabilities."""
    lp = np.log(pred + 1e-3)
    return (lp - lp.mean(-1, keepdims=True)).astype(np.float32)
