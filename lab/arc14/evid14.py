"""ARC-14: evidence for a candidate term, pooled over unsolved sequences, with no grouping and nothing fitted.

A sequence is used from its first three consecutive revealed states (y, x, x'). For a candidate term h and each of
the 294 choices of (a1, m, b), that transition fixes c in  x' = a1 x + m u + c + b h(x, y, u). Each of those 294 laws
is then followed through the rest of the sequence; it survives if it agrees with every later revealed state. Each
law predicts one value for each of the R later revealed states, so survivors / 294 is the probability the term's
laws give to what was seen.

It is compared with two descriptions that need no term:
  patternless   every later revealed state is one of seven at random: 7^-R;
  nearly affine for each of the 49 (a1, m), with c fixed by the same first transition, each step follows
                a1 x + m u + c  with probability 1 - eps and goes to each other state with probability eps / 6;
                the probability of what was seen is averaged over the 49 laws and over eps in (0.03, 0.1, 0.3).
With Q the larger of the two,
    e(s) = (1 - p) + p * (survivors / 294) / Q
has expectation at most 1 for any fixed p whenever the later states come from either description or any mixture of
them, and so does the product over sequences. The evidence for a term is the mean of that product over a fixed
grid of p. The second description is there because a sequence that leaves an affine law at one or two steps is
matched by many unrelated sparse terms; against the first description alone each such match would count as a
7^R-to-one surprise."""
import numpy as np

M = 7
PIS = np.array([0.3, 0.1, 0.03, 0.01, 0.003])
COMBO = np.array([(a, m, b) for a in range(M) for m in range(M) for b in range(1, M)])     # 294 rows
AFF = np.array([(a, m) for a in range(M) for m in range(M)])                               # 49 rows
EPS = np.array([0.03, 0.1, 0.3])


def prep(u, po, drop_affine=True):
    """Sequences that show three consecutive states, aligned on the step after them."""
    B, Tn = u.shape; rev = po < M
    tri = rev[:, :-2] & rev[:, 1:-1] & rev[:, 2:]            # tri[s, j]: po[j], po[j+1], po[j+2] revealed
    has = tri.any(1); idx = np.where(has)[0]; t = tri[idx].argmax(1) + 1          # x = po[t], y = po[t-1], x' = po[t+1]
    n = len(idx); L = Tn - 2
    fu = np.zeros((n, L), np.int8); fo = np.full((n, L), M, np.int8)
    for i, (s, tt) in enumerate(zip(idx, t)):
        k = Tn - (tt + 1); fu[i, :k] = u[s, tt + 1:]                               # inputs after the triple
        k2 = Tn - (tt + 2); fo[i, :k2] = po[s, tt + 2:]                            # the state after each of them, if revealed
    D = {"idx": idx, "y": po[idx, t - 1].astype(np.int64), "x": po[idx, t].astype(np.int64), "u0": u[idx, t].astype(np.int64),
         "x1": po[idx, t + 1].astype(np.int64), "fu": fu, "fo": fo, "R": (fo < M).sum(1)}
    if drop_affine:                                          # a sequence that some k1 x + k2 u + k3 explains says nothing about a term
        ns, _ = survivors(np.zeros((M, M, M), np.int64), D); D = {k: v[ns == 0] for k, v in D.items()}
    D["Q"] = baseline(D)
    return D


def baseline(D):
    """For each prepared sequence, the larger of the probabilities that the two term-free descriptions give to its
    later revealed states."""
    return np.maximum(float(M) ** -D["R"].astype(float), nearly_affine(D))


def nearly_affine(D):
    """The probability the nearly-affine description gives to each prepared sequence's later revealed states."""
    n = len(D["idx"]); fu, fo = D["fu"], D["fo"]; st = np.arange(M)
    if not n:
        return np.zeros(0)
    a1, mm = AFF[:, 0][None], AFF[:, 1][None]
    c = (D["x1"][:, None] - a1 * D["x"][:, None] - mm * D["u0"][:, None]) % M                  # (n, 49)
    al = np.zeros((n, len(AFF), len(EPS), M)); al[np.arange(n), :, :, D["x1"]] = 1.0             # mass on the state after the triple
    ep = EPS[None, None, :, None]
    for j in range(fu.shape[1]):
        tgt = (a1[..., None] * st + (mm * fu[:, j].astype(np.int64)[:, None] + c)[..., None]) % M   # (n, 49, 7): where each state goes
        mv = np.zeros_like(al)
        for x in range(M):
            mv += al[..., x][..., None] * (tgt[:, :, x][:, :, None, None] == st)
        al = (1.0 - ep) * mv + (ep / (M - 1)) * (al.sum(-1, keepdims=True) - mv)
        o = fo[:, j]; rev = o < M
        if rev.any():
            keep = np.ones((n, M)); keep[rev] = 0.0; keep[rev, o[rev]] = 1.0; al = al * keep[:, None, None, :]
    return al.sum(-1).mean((1, 2))


def survivors(h3, D, want_laws=False):
    """For each prepared sequence, the number of the 294 laws that survive (and optionally which, with their c)."""
    n = len(D["idx"]); A1, Mm, Bb = COMBO[:, 0], COMBO[:, 1], COMBO[:, 2]
    h0 = h3[D["x"], D["y"], D["u0"]]
    c = (D["x1"][:, None] - A1[None] * D["x"][:, None] - Mm[None] * D["u0"][:, None] - Bb[None] * h0[:, None]) % M      # (n, 294)
    seq = np.repeat(np.arange(n), len(COMBO)); cmb = np.tile(np.arange(len(COMBO)), n); c = c.ravel()
    xc = np.repeat(D["x1"], len(COMBO)); yc = np.repeat(D["x"], len(COMBO)); fu, fo = D["fu"], D["fo"]; steps = 0
    a1, mm, bb = A1[cmb], Mm[cmb], Bb[cmb]
    for j in range(fu.shape[1]):
        if not len(seq):
            break
        uu = fu[seq, j].astype(np.int64); steps += len(seq)
        xn = (a1 * xc + mm * uu + c + bb * h3[xc, yc, uu]) % M; yc = xc; xc = xn
        o = fo[seq, j]; keep = (o == M) | (o == xc)
        if not keep.all():
            seq, cmb, c, xc, yc, a1, mm, bb = seq[keep], cmb[keep], c[keep], xc[keep], yc[keep], a1[keep], mm[keep], bb[keep]
    ns = np.bincount(seq, minlength=n)
    return (ns, steps, (seq, cmb, c)) if want_laws else (ns, steps)


def log_e(ns, Q, use=None):
    """log of the mean over the grid of the product of e(s)."""
    lr = ns / (len(COMBO) * Q)
    if use is not None:
        lr = lr[use]
    le = np.log1p(PIS[:, None] * (lr[None] - 1.0)).sum(1)
    return float(np.logaddexp.reduce(le) - np.log(len(PIS)))


def _chunk(args):
    H, Ds = args; sc = np.zeros(len(H)); steps = 0
    for k in range(len(H)):
        ns, st = survivors(H[k].reshape(M, M, M).astype(np.int64), Ds); steps += st; sc[k] = log_e(ns, Ds["Q"])
    return sc, steps


def search(H, D, shortlist=200, screen_n=150, rng=None, min_R=4, workers=1):
    """Screen every candidate on the most informative sequences, then score the shortlist on all of them.
    Returns the shortlist's indices, their evidence, their survivor counts, and the trajectory-steps spent."""
    rng = np.random.default_rng(0) if rng is None else rng; n = len(D["idx"]); steps = 0
    good = np.where(D["R"] >= min_R)[0]; pick = good if len(good) <= screen_n else np.sort(rng.choice(good, screen_n, replace=False))
    Ds = {k: v[pick] for k, v in D.items()}
    if workers > 1 and len(H) > 2000:
        import multiprocessing as mp
        parts = np.array_split(np.arange(len(H)), workers * 4)
        with mp.get_context("fork").Pool(workers) as pool:
            got = pool.map(_chunk, [(H[p], Ds) for p in parts])
        sc = np.concatenate([g[0] for g in got]); steps += sum(g[1] for g in got)
    else:
        sc, st = _chunk((H, Ds)); steps += st
    top = np.argsort(-sc)[:shortlist]; ev = np.zeros(len(top)); NS = np.zeros((len(top), n), int)
    for i, k in enumerate(top):
        NS[i], st = survivors(H[k].reshape(M, M, M).astype(np.int64), D); steps += st; ev[i] = log_e(NS[i], D["Q"])
    return top, ev, NS, steps, sc
