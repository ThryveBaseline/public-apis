"""ARC-12: a tool that grows its hypothesis space by a general operator, and the worlds to test it on.

A law is  x' = a1 x + m u + c + sum_k b_k term_k(x, y, u)  (mod 7), where y is the state before x and the terms
come from a library. Rungs of the ladder:
  0  the grammar (ARC-05's four families with ARC-08's prior)
  1  AFF: a1 in 1..6, m in 1..6, c in 0..6, no library term (252 laws)
  r  (r >= 2) every law with exactly r - 1 library terms (coefficients 1..6), a1 in 0..6, m in 1..6, c in 0..6
The growth operator is "add one term from the library". A rung is computed for a sequence only once every law of
the rung below has been contradicted there. It is computed over the whole history (replay) and publishes from that
position on. The top rung restarts from the revealed state when contradicted, as ARC-08's AFF did; the tool then
says it is spent. ladder(top=1) is ARC-08's LAZY tool.

flat(): the same laws as one space from the first position, each rung with equal prior mass.

Every law is deterministic, so a hypothesis is a trajectory (law, start state). The filter follows the trajectories
that agree with everything revealed so far; their weights never change. This is the exact Bayes filter."""
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("arc08", "arc06", "arc05", "arc04", "arc04b", "arc01"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
import tasks8  # noqa: E402
import tasks6  # noqa: E402
import tasks5  # noqa: E402
import tasks   # noqa: E402

M = 7
TERMS = {"y": (True, lambda x, y, u: y), "x2": (False, lambda x, y, u: x * x),
         "xy": (True, lambda x, y, u: x * y), "ux": (False, lambda x, y, u: u * x)}      # name: (uses y, function)
LIB = ("y", "x2", "xy", "ux")
TOP = 3


def rung_laws(r, lib=LIB):
    """Rows (a1, m, c, b_1 .. b_len(lib))."""
    z = (0,) * len(lib)
    if r == 0:
        return np.array([(a, m, c) + z for n in tasks6.GRAMMAR for (a, m, c) in tasks8._rows(n)])
    if r == 1:
        return np.array([(a, m, c) + z for (a, m, c) in tasks8._rows("AFF")])
    rows = []
    for sub in itertools.combinations(range(len(lib)), r - 1):
        for coef in itertools.product(range(1, M), repeat=r - 1):
            b = [0] * len(lib)
            for i, v in zip(sub, coef):
                b[i] = v
            rows += [(a, m, c) + tuple(b) for a in range(M) for m in range(1, M) for c in range(M)]
    return np.array(rows)


def rung_prior(r, lib=LIB):
    """Rung 0: ARC-08's prior (the four families equally likely, laws uniform within a family). Others: uniform."""
    if r == 0:
        return np.concatenate([np.full(len(tasks8._rows(n)), 1.0 / (len(tasks6.GRAMMAR) * len(tasks8._rows(n))))
                               for n in tasks6.GRAMMAR])
    n = len(rung_laws(r, lib)); return np.full(n, 1.0 / n)


def tables(L, lib=LIB):
    """NS[v][h, s]: the state after state s under law h with input v. A state is x, or x * 7 + y when any law
    uses y. Also the number of states and the x of each state."""
    second = any(TERMS[n][0] and (L[:, 3 + i] != 0).any() for i, n in enumerate(lib))
    S = M * M if second else M
    xs_, ys_ = np.divmod(np.arange(S), M) if second else (np.arange(M), np.zeros(M, int))
    NS = np.zeros((M, len(L), S), np.int16)
    for v in range(M):
        nx = L[:, [0]] * xs_[None] + L[:, [1]] * v + L[:, [2]]
        for i, n in enumerate(lib):
            if (L[:, 3 + i] != 0).any():
                nx = nx + L[:, [3 + i]] * TERMS[n][1](xs_, ys_, v)[None]
        nx = nx % M
        NS[v] = nx * M + xs_[None] if second else nx
    return NS, S, xs_.astype(np.int16)


def filt(L, u, prev_o, restart=False, prior=None, lib=LIB):
    """Exact filter over the laws L for each sequence. Returns the predictive (B,T,7); alive (B,T), False from the
    first position at which every law has been contradicted; and the number of trajectory-steps followed.
    Without restart the predictive is zero from that position on. With restart the filter starts again from the
    revealed state with the prior over laws."""
    B, Tn = u.shape; H = len(L)
    NS, S, xs_ = tables(L, lib); second = S > M
    pr = np.full(H, 1.0 / H) if prior is None else np.asarray(prior, float)
    law0 = np.repeat(np.arange(H, dtype=np.int32), S); wt0 = np.repeat(pr, S) / S
    out = np.zeros((B, Tn, M)); AL = np.zeros((B, Tn), bool); steps = 0
    for b in range(B):
        law, wt, st = law0, wt0, None; alive = True; full = True
        for t in range(Tn):
            o = prev_o[b, t]
            if o < M and st is not None:
                keep = xs_[st] == o
                if keep.any():
                    law, st, wt = law[keep], st[keep], wt[keep]; full = False
                else:
                    alive = False
                    if not restart:
                        break
                    s_ok = np.where(xs_ == o)[0].astype(np.int16)
                    law = np.repeat(np.arange(H, dtype=np.int32), len(s_ok)); st = np.tile(s_ok, H)
                    wt = np.repeat(pr, len(s_ok)); full = False
            v = u[b, t]
            if st is None:
                st = NS[v].ravel()
            elif full:
                st = np.take_along_axis(NS[v], st.reshape(H, S), 1).ravel()
            else:
                st = NS[v][law, st]
            steps += len(st)
            h = np.bincount((st // M) if second else st, weights=wt, minlength=M)
            out[b, t] = h / h.sum(); AL[b, t] = alive
    return out, AL, steps


def ladder(u, prev_o, top=TOP, lib=LIB):
    """pred (B,T,7); rung (B,T), the rung that publishes at t; spent (B,T), the top rung has been contradicted;
    cost: for each rung the sequences it was computed for, its nominal hypothesis-steps (laws x states x
    positions x those sequences) and the trajectory-steps actually followed."""
    B, Tn = u.shape
    pred, alive, steps = filt(rung_laws(0, lib), u, prev_o, prior=rung_prior(0, lib), lib=lib)
    rung = np.zeros((B, Tn), int); spent = np.zeros((B, Tn), bool)
    cost = {0: {"sequences": B, "nominal": float(len(rung_laws(0, lib)) * M * Tn * B), "followed": float(steps)}}
    need = ~alive
    for r in range(1, top + 1):
        g = need.any(1)
        if not g.any():
            break
        L = rung_laws(r, lib)
        pr, al, steps = filt(L, u[g], prev_o[g], restart=(r == top), lib=lib)
        cost[r] = {"sequences": int(g.sum()), "nominal": float(len(L) * tables(L, lib)[1] * Tn * g.sum()),
                   "followed": float(steps)}
        use = need[g]
        pred[g] = np.where(use[..., None], pr, pred[g]); rung[g] = np.where(use, r, rung[g])
        nxt = np.zeros((B, Tn), bool); nxt[g] = use & ~al
        if r == top:
            spent = nxt
        need = nxt
    return pred, rung, spent, cost


def flat(u, prev_o, top=TOP, lib=LIB):
    """The ladder's laws as one space from the first position: each rung has prior mass 1 / (top + 1)."""
    L = np.concatenate([rung_laws(r, lib) for r in range(top + 1)])
    prior = np.concatenate([rung_prior(r, lib) for r in range(top + 1)]) / (top + 1)
    pred, alive, steps = filt(L, u, prev_o, restart=True, prior=prior, lib=lib)
    B, Tn = u.shape
    return pred, ~alive, {"sequences": B, "nominal": float(len(L) * tables(L, lib)[1] * Tn * B), "followed": float(steps)}


# ------------------------------------------------------------------ worlds
# Kinds 0-9 as in ARC-08. From 8 on a kind is a rule f(x, y, u, a, c) for the next state (a, c in 1..6 per sequence).
RULES = {8: ("sqr", lambda x, y, u, a, c: a * x * x + u),                # ARC-08; one term away (x2)
         9: ("fib", lambda x, y, u, a, c: x + a * y + u),                # ARC-08; one term away (y)
         10: ("lag", lambda x, y, u, a, c: a * y + u + c),               # one term away (y)
         11: ("sql", lambda x, y, u, a, c: x + a * x * x + u + c),       # one term away (x2)
         12: ("mix", lambda x, y, u, a, c: x * x + a * y + u),           # two terms away (y, x2)
         13: ("cube", lambda x, y, u, a, c: a * x ** 3 + u),             # outside the library
         14: ("prod", lambda x, y, u, a, c: a * x * y + u + c),          # one term away (xy)
         15: ("ysq", lambda x, y, u, a, c: x + a * y * y + u + c)}       # outside the library
NAMES = {**tasks8.NAMES, **{k: v[0] for k, v in RULES.items()}}


def register(kind, name, fn):
    assert kind >= 20 and kind not in RULES
    RULES[kind] = (name, fn); NAMES[kind] = name


def mix12(B, Tn, p_obs, rng, kinds, p=None):
    """As tasks8.mix8 (the same draws in the same order), for any registered kind."""
    p = np.full(len(kinds), 1 / len(kinds)) if p is None else np.asarray(p, float)
    tok, xs, info = tasks.haw(B, Tn, p_obs, rng, m=M)
    kind = np.asarray(kinds)[rng.choice(len(kinds), size=B, p=p)]
    c = rng.integers(1, M, B); x0 = rng.integers(0, M, B); y0 = rng.integers(0, M, B)
    a = info["a"]; u = info["u"]; obs = info["obs"]
    for i in np.where(kind != 1)[0]:
        k = int(kind[i])
        if k == 0:
            u[i] = 0; xs[i] = x0[i]; continue
        x, y = int(x0[i]), int(y0[i])
        for t in range(Tn):
            if k >= 8:
                x, y = int(RULES[k][1](x, y, int(u[i, t]), int(a[i]), int(c[i]))) % M, x
            else:
                mm, cc = tasks5.KIND_MC[k]; cc = c[i] if cc == "c" else cc
                x = (a[i] * x + mm * u[i, t] + cc) % M
            xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=kind, c=c)
    return u * (M + 1) + prev_o, xs, info


def oracle12(info, kinds, p=None):
    """The exact predictive for the generating mixture, by enumeration. Kinds from 8 on are enumerated over every
    (a, c, x, y), which is how mix12 draws them."""
    p = np.full(len(kinds), 1 / len(kinds)) if p is None else np.asarray(p, float)
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    hk, ha, hc, hx, hy = [], [], [], [], []
    for k in kinds:
        if k == 0:
            grid = [(1, 0, x, 0) for x in range(M)]
        elif k == 1:
            grid = [(a, 0, x, 0) for a in range(1, M) for x in range(M)]
        elif k >= 8:
            grid = [(a, c, x, y) for a in range(1, M) for c in range(1, M) for x in range(M) for y in range(M)]
        else:
            mm, cc = tasks5.KIND_MC[k]
            grid = [(a, c, x, 0) for a in range(1, M) for c in (range(1, M) if cc == "c" else [cc]) for x in range(M)]
        for a, c, x, y in grid:
            hk.append(k); ha.append(a); hc.append(c); hx.append(x); hy.append(y)
    hk, ha, hc = np.array(hk), np.array(ha), np.array(hc); H = len(hk)
    logw0 = np.log(np.array([p[list(kinds).index(k)] / (hk == k).sum() for k in hk]))
    st = hk == 0; out = np.zeros((B, Tn, M))
    for i0 in range(0, B, 250):
        sl = slice(i0, min(B, i0 + 250)); b = sl.stop - sl.start
        logw = np.repeat(logw0[None], b, 0); x = np.repeat(np.array(hx)[None], b, 0); y = np.repeat(np.array(hy)[None], b, 0)
        allzero = np.ones(b, bool)
        for t in range(Tn):
            o = prev_o[sl, t]; seen = o < M
            logw = np.where(seen[:, None] & (x != o[:, None]), -np.inf, logw)
            allzero &= u[sl, t] == 0
            ut = u[sl, t][:, None]; nx = np.zeros_like(x)
            for k in kinds:
                sel = hk == k
                if k == 0:
                    nx[:, sel] = x[:, sel]
                elif k == 1:
                    nx[:, sel] = (ha[sel][None] * x[:, sel] + ut) % M
                elif k >= 8:
                    nx[:, sel] = RULES[k][1](x[:, sel], y[:, sel], ut, ha[sel][None], hc[sel][None]) % M
                else:
                    nx[:, sel] = (ha[sel][None] * x[:, sel] + tasks5.KIND_MC[k][0] * ut + hc[sel][None]) % M
            y = np.where(st[None], y, x); x = nx
            lw = logw + np.where(st[None], np.where(allzero[:, None], 0.0, -np.inf), -(t + 1) * np.log(M))
            w = np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
            for j in range(M):
                out[sl, t, j] = (w * (x == j)).sum(1)
    return out
