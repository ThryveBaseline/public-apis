"""ARC-08 worlds and a tool that grows its own hypothesis space.

Worlds (mod 7, a in 1..6, c in 1..6; ARC-01's tokens (u_t, o_{t-1}); STATIC worlds have u = 0):
  kinds 0-7 as in ARC-06 (STATIC, HAW, SHIFT, NEG, DBL, TRI, NEGOFF, QUAD: all affine, x' = a x + m u + c);
  SQR  (8)  x_t = a x_{t-1}^2 + u_t
  FIB  (9)  x_t = x_{t-1} + a x_{t-2} + u_t         (x_{-2} uniform)
mix8(B, Tn, p_obs, rng, kinds, p): sequences of the listed kinds, drawn as tasks5.mix5 (for kinds 8 and 9 the
  ARC-06 post-hoc generator's rules). oracle8(info, kinds, p): the exact predictive for that mixture, by enumeration.

LAZY tool (lazy_tool): Bayesian model averaging over the four families of ARC-05's grammar (HAW, OFFSET, NEG, DBL;
  equal prior, exact posteriors, no restarts). When every one of them has been contradicted, the tool grows: from that
  position on it publishes the exact posterior predictive of AFF, the family of all affine laws x' = a x + m u + c
  (a, m in 1..6, c in 0..6), computed over the whole history (if AFF too is contradicted, it restarts from a uniform
  gain at the revealed state, as ARC-04's tool does). AFF is computed only for sequences that grow, so its cost is
  paid only where the problem demands it. Returns pred (B,T,7), grown (B,T) bool, and the hypothesis-steps used.
record8(info): (F, ctx, flag, bad, grown) with ARC-04b's feature and record definitions applied to the LAZY tool."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import tasks6  # noqa: E402  (registers kinds 5-7 in tasks5.KIND_MC)
import tasks5  # noqa: E402
import tasks   # noqa: E402
import tasks4  # noqa: E402

M = 7
LOGK = np.log(1e3)
NAMES = {**tasks6.NAMES, 8: "sqr", 9: "fib"}
xg = np.arange(M)


def _step(k, a, x, y, u):
    if k == 0:
        return x, y
    if k == 8:
        return (a * x * x + u) % M, x
    if k == 9:
        return (x + a * y + u) % M, x
    raise AssertionError("affine kinds are drawn in mix8 directly")


def mix8(B, Tn, p_obs, rng, kinds, p=None):
    p = np.full(len(kinds), 1 / len(kinds)) if p is None else np.asarray(p, float)
    tok, xs, info = tasks.haw(B, Tn, p_obs, rng, m=M)
    kind = np.asarray(kinds)[rng.choice(len(kinds), size=B, p=p)]
    c = rng.integers(1, M, B); x0 = rng.integers(0, M, B); y0 = rng.integers(0, M, B)
    a = info["a"]; u = info["u"]; obs = info["obs"]
    for i in np.where(kind != 1)[0]:
        k = kind[i]
        if k == 0:
            u[i] = 0; xs[i] = x0[i]; continue
        x, y = x0[i], y0[i]
        for t in range(Tn):
            if k in (8, 9):
                x, y = _step(k, a[i], x, y, u[i, t])
            else:
                mm, cc = tasks5.KIND_MC[k]; cc = c[i] if cc == "c" else cc
                x = (a[i] * x + mm * u[i, t] + cc) % M
            xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=kind)
    return u * (M + 1) + prev_o, xs, info


def oracle8(info, kinds, p=None):
    p = np.full(len(kinds), 1 / len(kinds)) if p is None else np.asarray(p, float)
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    hk, ha, hm, hc, hx, hy = [], [], [], [], [], []
    for k in kinds:
        for x in range(M):
            if k == 0:
                hk.append(0); ha.append(1); hm.append(0); hc.append(0); hx.append(x); hy.append(0); continue
            if k in (8, 9):
                for a in range(1, M):
                    for y in (range(M) if k == 9 else [0]):
                        hk.append(k); ha.append(a); hm.append(1); hc.append(0); hx.append(x); hy.append(y)
                continue
            mm, cc = tasks5.KIND_MC[k]
            for a in range(1, M):
                for c in (range(1, M) if cc == "c" else [cc]):
                    hk.append(k); ha.append(a); hm.append(mm); hc.append(c); hx.append(x); hy.append(0)
    hk, ha, hm, hc = (np.array(v) for v in (hk, ha, hm, hc)); H = len(hk)
    count = {k: (hk == k).sum() for k in kinds}
    prior = np.array([p[list(kinds).index(k)] / count[k] for k in hk])
    with np.errstate(divide="ignore"):
        logw = np.log(prior)[None].repeat(B, 0)
    x = np.repeat(np.array(hx)[None], B, 0).astype(int); y = np.repeat(np.array(hy)[None], B, 0).astype(int)
    out = np.zeros((B, Tn, M)); allzero = np.ones(B, bool); st = (hk == 0)[None]
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        logw = np.where(seen[:, None] & (x != o[:, None]), -np.inf, logw)
        allzero &= u[:, t] == 0
        ut = u[:, t][:, None]
        nx = np.where(hk[None] == 8, (ha[None] * x * x + ut) % M,
             np.where(hk[None] == 9, (x + ha[None] * y + ut) % M,
             np.where(st, x, (ha[None] * x + hm[None] * ut + hc[None]) % M)))
        y = np.where(st, y, x); x = nx
        lw = logw + np.where(st, np.where(allzero[:, None], 0.0, -np.inf), -(t + 1) * np.log(M))
        w = np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
        np.add.at(out[:, t], (np.repeat(np.arange(B), H), x.ravel()), w.ravel())
    return out


def _rows(name):
    if name == "AFF":
        return [(a, m, c) for a in range(1, M) for m in range(1, M) for c in range(M)]
    return [(a, mm, c) for (mm, c) in tasks5.FAMILIES[name] for a in range(1, M)]


def _filter(rows, u, prev_o, restart):
    """Exact filter over rows (a, m, c) x state. Returns predictive (B,T,7), log-evidence after each position's
    observation (B,T), and alive (B,T) (False once contradicted, when restart is False)."""
    B, Tn = u.shape
    A = np.array([r[0] for r in rows]); Mm = np.array([r[1] for r in rows]); C = np.array([r[2] for r in rows])
    H = len(rows); post = np.full((B, H, M), 1.0 / (H * M)); logev = np.zeros(B); alive = np.ones(B, bool)
    out = np.zeros((B, Tn, M)); LE = np.zeros((B, Tn)); AL = np.zeros((B, Tn), bool)
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        mask = (xg[None] == np.where(seen, o, 0)[:, None]).astype(float)
        mass = (post * mask[:, None, :]).sum((1, 2))
        new = post * np.where(seen[:, None, None], mask[:, None, :], 1.0)
        dead = seen & (new.sum((1, 2)) <= 0)
        logev = logev + np.where(seen & alive, np.log(np.maximum(mass, 1e-300)), 0.0)
        if restart:
            new = np.where(dead[:, None, None], np.repeat(mask[:, None, :] / H, H, 1), new)
        else:
            alive &= ~dead
        s = new.sum((1, 2), keepdims=True)
        post = np.where(s > 0, new / np.where(s > 0, s, 1), new)
        nxt = (A[None, :, None] * xg[None, None, :] + Mm[None, :, None] * u[:, t][:, None, None] + C[None, :, None]) % M
        newp = np.zeros_like(post); np.put_along_axis(newp, nxt, post, axis=2); post = newp
        out[:, t] = post.sum(1); LE[:, t] = logev; AL[:, t] = alive
    return out, LE, AL


def lazy_tool(info):
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    preds, LEs, ALs = [], [], []
    for name in tasks6.GRAMMAR:
        pr, le, al = _filter(_rows(name), u, prev_o, restart=False)
        preds.append(pr); LEs.append(le); ALs.append(al)
    AL = np.stack(ALs, -1); LE = np.where(AL, np.stack(LEs, -1), -np.inf)
    anyal = AL.any(-1)
    LEm = np.where(anyal[..., None], LE, 0.0)
    w = np.exp(LEm - LEm.max(-1, keepdims=True)) * AL; w = w / np.maximum(w.sum(-1, keepdims=True), 1e-300)
    pred = np.einsum("btf,fbtk->btk", w, np.stack(preds, 0))
    grown = ~anyal
    g = grown.any(1)
    cost = {"hyp_steps_g0": float(sum(len(_rows(n)) for n in tasks6.GRAMMAR) * M * Tn),
            "hyp_steps_aff_mean": float(g.mean() * len(_rows("AFF")) * M * Tn), "share_grown": float(g.mean())}
    if g.any():
        pa, _, _ = _filter(_rows("AFF"), u[g], prev_o[g], restart=True)
        pred[g] = np.where(grown[g][..., None], pa, pred[g])
    return pred, grown, cost


def record8(info):
    pred, grown, cost = lazy_tool(info)
    prev_o = info["prev_o"]; B, Tn = prev_o.shape
    ctx = np.zeros((B, Tn, 2), np.float32)
    seen = prev_o[:, 1:] < M
    o = np.where(seen, prev_o[:, 1:], 0)
    p = np.take_along_axis(pred[:, :-1], o[..., None], -1)[..., 0]
    ctx[:, 1:, 0] = np.where(seen, -np.log(p + 1e-3) / LOGK, 0.0)
    ctx[:, 1:, 1] = seen
    _, bad = tasks4.tool(info)
    return tasks4.features(pred), ctx, bad.astype(np.float32), bad, grown, cost
