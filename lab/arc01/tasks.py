"""Hidden affine world (HAW): an ORGANON-style hidden mechanism with hidden state, in discrete form.

Per sequence: hidden gain a in {1..m-1} (units mod m, m prime) and hidden start x_0 in Z_m.
Step t = 1..T: input u_t uniform in Z_m;  x_t = (a * x_{t-1} + u_t) mod m.
After step t the state is revealed with probability p_obs.
Token at step t encodes (u_t, o_{t-1}) where o_{t-1} = x_{t-1} if revealed, else m ('none').
Target at step t: x_t. The exact Bayes filter over (a, x) gives the optimal predictive distribution."""
import numpy as np

def haw(B, Tn, p_obs, rng, m=7, p_first=None):
    a = rng.integers(1, m, B); x = rng.integers(0, m, B)
    u = rng.integers(0, m, (B, Tn)); xs = np.zeros((B, Tn), int)
    obs = rng.random((B, Tn)) < p_obs
    if p_first is not None: obs[:, 0] = rng.random(B) < p_first
    for t in range(Tn):
        x = (a * x + u[:, t]) % m; xs[:, t] = x
    prev_o = np.full((B, Tn), m)
    prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], m)
    tok = u * (m + 1) + prev_o
    return tok, xs, {"a": a, "u": u, "obs": obs, "prev_o": prev_o}

def bayes(info, m=7):
    """Exact filter. Returns predictive probs (B,T,m) for x_t."""
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    A = np.arange(1, m)                                  # hypotheses a
    post = np.full((B, m - 1, m), 1.0 / ((m - 1) * m))   # over (a, x_{t-1}); x_0 uniform
    out = np.zeros((B, Tn, m))
    xg = np.arange(m)
    for t in range(Tn):
        o = prev_o[:, t]
        seen = o < m
        if seen.any():
            mask = (xg[None, :] == o[:, None]).astype(float)       # (B,m)
            post[seen] = post[seen] * mask[seen][:, None, :]
            post[seen] /= post[seen].sum((1, 2), keepdims=True)
        # push forward: x_t = a x + u
        nxt = (A[:, None] * xg[None, :])[None] + u[:, t][:, None, None]   # (B,m-1,m)
        nxt %= m
        newp = np.zeros_like(post)
        bi = np.repeat(np.arange(B), (m - 1) * m); ai = np.tile(np.repeat(np.arange(m - 1), m), B)
        np.add.at(newp, (bi, ai, nxt.reshape(-1)), post.reshape(-1))
        post = newp
        out[:, t] = post.sum(1)
    return out

def gap_since_obs(info):
    """Steps since the state was last revealed (counting from the revealed state), per step; large if never."""
    prev_o = info["prev_o"]; m_ = prev_o.max(); B, Tn = prev_o.shape
    g = np.zeros((B, Tn), int); cur = np.full(B, 10 ** 6)
    for t in range(Tn):
        cur = np.where(prev_o[:, t] < m_, 1, cur + 1); g[:, t] = cur
    return g
