"""ARC-05 worlds and a self-repairing tool.

Kinds (all with ARC-01's tokens (u_t, o_{t-1}) and target x_t; u uniform on 0..6 except STATIC, where u = 0):
  STATIC  x_t = x_0                       (kind 0)
  HAW     x_t = a x_{t-1} + u_t           (kind 1)
  SHIFT   x_t = a x_{t-1} + u_t + c       (kind 2; c in 1..6)
  NEG     x_t = a x_{t-1} - u_t           (kind 3; never used in training)
  DBL     x_t = a x_{t-1} + 2 u_t         (kind 4; never used in training)
everything mod 7, a in 1..6. Kinds 0-2 are ARC-04's mixture (training uses tasks4.mix3 unchanged).

mix5(B, Tn, p_obs, rng, kinds, p): sequences of the listed kinds, drawn like tasks4.mix3.
oracle5(info, kinds, p): the exact predictive under that mixture prior, by enumeration. With kinds (0, 1, 2) it is
  tasks4.oracle4.

tool5(info, grammar): the repairing tool. It keeps one exact filter per family in its grammar (each a family of
  transitions x' = a x + m u + c over its parameters), and publishes the predictive of one ACTIVE family, starting with
  HAW. Each family scores its record: the sum over revealed states of log(p_family(o) + 1e-3). When a revealed state
  contradicts the active family (probability 0), the tool switches to the family with the highest score (ties: the
  earlier family in the grammar). A family that is contradicted restarts from a uniform gain at the revealed state, as
  ARC-04's tool does. With grammar ("HAW",) it is ARC-04's tool exactly.
  Returns pred (B,T,7), bad (B,T): the HAW family contradicted at or before t (ARC-04's flag), and active (B,T).
record5(info, grammar): (F, ctx, flag, bad, active) with ARC-04b's feature and record definitions applied to tool5."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc04"))
sys.path.insert(0, os.path.join(HERE, "..", "arc01"))
import tasks   # noqa: E402
import tasks4  # noqa: E402

M = 7
LOGK = np.log(1e3)
FAMILIES = {                     # name: list of (m, c) per parameter row, crossed with a in 1..6
    "HAW": [(1, 0)],
    "OFFSET": [(1, c) for c in range(1, M)],
    "NEG": [(M - 1, 0)],
    "DBL": [(2, 0)],
}
KIND_MC = {1: (1, 0), 2: (1, "c"), 3: (M - 1, 0), 4: (2, 0)}


def mix5(B, Tn, p_obs, rng, kinds, p=None):
    p = np.full(len(kinds), 1 / len(kinds)) if p is None else np.asarray(p, float)
    tok, xs, info = tasks.haw(B, Tn, p_obs, rng, m=M)
    kind = np.asarray(kinds)[rng.choice(len(kinds), size=B, p=p)]
    c = rng.integers(1, M, B)
    x0 = rng.integers(0, M, B)
    a = info["a"]; u = info["u"]; obs = info["obs"]
    for i in np.where(kind != 1)[0]:
        if kind[i] == 0:
            u[i] = 0; xs[i] = x0[i]
            continue
        mm, cc = KIND_MC[kind[i]]
        cc = c[i] if cc == "c" else cc
        x = x0[i]
        for t in range(Tn):
            x = (a[i] * x + mm * u[i, t] + cc) % M; xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=kind)
    return u * (M + 1) + prev_o, xs, info


def _hyps(kinds):
    ks, As, Ms, Cs, Xs = [], [], [], [], []
    for k in kinds:
        for x in range(M):
            if k == 0:
                ks.append(0); As.append(1); Ms.append(0); Cs.append(0); Xs.append(x)
                continue
            mm, cc = KIND_MC[k]
            for a in range(1, M):
                for c in (range(1, M) if cc == "c" else [cc]):
                    ks.append(k); As.append(a); Ms.append(mm); Cs.append(c); Xs.append(x)
    return [np.array(v) for v in (ks, As, Ms, Cs, Xs)]


def oracle5(info, kinds, p=None):
    p = np.full(len(kinds), 1 / len(kinds)) if p is None else np.asarray(p, float)
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    hk, ha, hm, hc, hx = _hyps(kinds); H = len(hk)
    count = {k: (hk == k).sum() for k in kinds}
    prior = np.array([p[list(kinds).index(k)] / count[k] for k in hk])
    with np.errstate(divide="ignore"):
        logw = np.log(prior)[None].repeat(B, 0)
    x = np.repeat(hx[None], B, 0).astype(int)
    out = np.zeros((B, Tn, M)); allzero = np.ones(B, bool); st = (hk == 0)[None]
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        logw = np.where(seen[:, None] & (x != o[:, None]), -np.inf, logw)
        allzero &= u[:, t] == 0
        x = np.where(st, x, (ha[None] * x + hm[None] * u[:, t][:, None] + hc[None]) % M)
        lw = logw + np.where(st, np.where(allzero[:, None], 0.0, -np.inf), -(t + 1) * np.log(M))
        w = np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
        np.add.at(out[:, t], (np.repeat(np.arange(B), H), x.ravel()), w.ravel())
    return out


def tool5(info, grammar):
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    xg = np.arange(M)
    fams = []
    for name in grammar:
        rows = [(a, mm, c) for (mm, c) in FAMILIES[name] for a in range(1, M)]
        A = np.array([r[0] for r in rows]); Mm = np.array([r[1] for r in rows]); C = np.array([r[2] for r in rows])
        H = len(rows)
        fams.append({"A": A, "M": Mm, "C": C, "H": H, "post": np.full((B, H, M), 1.0 / (H * M)),
                     "score": np.zeros(B)})
    active = np.zeros(B, int)
    out = np.zeros((B, Tn, M)); bad = np.zeros((B, Tn), bool); act = np.zeros((B, Tn), int); ever = np.zeros(B, bool)
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        dead_active = np.zeros(B, bool)
        if seen.any():
            mask = (xg[None, :] == np.where(seen, o, 0)[:, None]).astype(float)
            for fi, f in enumerate(fams):
                mass = (f["post"] * mask[:, None, :]).sum((1, 2))
                f["score"] = f["score"] + np.where(seen, np.log(mass + 1e-3), 0.0)
                new = f["post"] * np.where(seen[:, None, None], mask[:, None, :], 1.0)
                dead = seen & (new.sum((1, 2)) <= 0)
                if fi == 0:
                    ever |= dead
                dead_active |= dead & (active == fi)
                reset = np.repeat(mask[:, None, :] / f["H"], f["H"], 1)
                new = np.where(dead[:, None, None], reset, new)
                f["post"] = new / new.sum((1, 2), keepdims=True)
            if dead_active.any():
                S = np.stack([f["score"] for f in fams], 1)
                active = np.where(dead_active, S.argmax(1), active)
        bad[:, t] = ever; act[:, t] = active
        for f in fams:
            nxt = (f["A"][None, :, None] * xg[None, None, :] + f["M"][None, :, None] * u[:, t][:, None, None]
                   + f["C"][None, :, None]) % M
            newp = np.zeros_like(f["post"])
            np.put_along_axis(newp, nxt, f["post"], axis=2)
            f["post"] = newp
        pa = np.stack([f["post"].sum(1) for f in fams], 1)
        out[:, t] = pa[np.arange(B), active]
    return out, bad, act


def record5(info, grammar):
    pred, bad, act = tool5(info, grammar)
    prev_o = info["prev_o"]; B, Tn = prev_o.shape
    ctx = np.zeros((B, Tn, 2), np.float32)
    seen = prev_o[:, 1:] < M
    o = np.where(seen, prev_o[:, 1:], 0)
    p = np.take_along_axis(pred[:, :-1], o[..., None], -1)[..., 0]
    ctx[:, 1:, 0] = np.where(seen, -np.log(p + 1e-3) / LOGK, 0.0)
    ctx[:, 1:, 1] = seen
    return tasks4.features(pred), ctx, bad.astype(np.float32), bad, act
