"""fleet17: the ARC-16 learner made general, with two additions found on real data during development.

Any number of inputs (each scaled to the box 0.5..3), a batch of systems with the same number of training points, and
terms of several columns. A term is one of
  curve     f(u), u one argument (a direction in the inputs or in their logs), optionally times one input
  family    k curves of one argument, each system with its own k coefficients (k = 2, 3)
  surface   F(u, v) on a coarse grid of two arguments
  product   f(u) * g(v), cut from a learned surface and refined
Every candidate is weighed by cross-fitted evidence (each system weighed with a shape learned without it). The tool takes
the best, or a smaller shape within a small margin of it (and itself over the threshold), if it clears its shuffled twin
by the threshold. The per-system model is the ARC-15 one: sparse library models, a smooth kernel, and one adopted term.

The two additions (module switches USAGE and MEANSTART; both off gives the ARC-16 learner in one batch):
  usage       a term's coefficient is drawn around a mean with a spread, both learned from the fleet (usage()), instead of
              around zero with a fixed spread; evidence is cross-fitted with the mean and spread learned without the system
  start       for one curve, the pooled mean curve with only a level per system is one of the starting points of the fit
              (mean_start()); evidence picks among the starting points

ARC-17 registers the shapes curve and family only. Surface and product are development code and are not used by it."""
import itertools
import math
import time

import numpy as np

TAU, TAU0 = 1.0, 3.0; TAU2 = TAU ** 2
KAP = 2.0 ** np.arange(0, 15); LW = np.log(np.array([0.5] + [0.5 / 14] * 14))
GPH = [(a, l) for a in (0.3, 1.0, 3.0) for l in (0.5, 1.0, 2.0)]
PG = np.array([0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0])
BOX = (0.5, 3.0)
SIZE = {"curve": 1.0, "family2": 2.0, "product": 2.5, "family3": 3.0, "surface": 4.0}


def lse(a, axis):
    m = a.max(axis, keepdims=True); m = np.where(np.isfinite(m), m, 0.0)
    return (m + np.log(np.exp(a - m).sum(axis, keepdims=True))).squeeze(axis)


def design(fs, X):
    return np.stack([f(X) for f in fs], -1) if len(fs) else np.zeros(X.shape[:-1] + (0,))


def mixk(q, ld, N):
    return lse(LW - 0.5 * (q[..., None] / KAP + ld[..., None] + N * np.log(KAP) + N * np.log(2 * np.pi)), -1)


def stats(C, y):
    Ci = np.linalg.inv(C); a = np.einsum("nmij,nj->nmi", Ci, y)
    return Ci, a, np.einsum("nmi,ni->nm", a, y), np.linalg.slogdet(C)[1]


def lin(Atr, pv, y, sig, Ate=None):
    N = Atr.shape[2]; C = (Atr * pv) @ Atr.transpose(0, 1, 3, 2) + sig ** 2 * np.eye(N); Ci, a, q, ld = stats(C, y)
    if Ate is None:
        return q, ld, Ci, a, None, None
    Kte = (Ate * pv) @ Atr.transpose(0, 1, 3, 2)
    return q, ld, Ci, a, np.einsum("nmtj,nmj->nmt", Kte, a), (Ate ** 2 * pv).sum(-1) + sig ** 2 - np.einsum("nmti,nmij,nmtj->nmt", Kte, Ci, Kte)


def gp(Xtr, Ftr, y, sig, d, Xte=None, Fte=None):
    n, N, _ = Xtr.shape; A = np.concatenate([np.ones((n, N, 1)), Ftr[:, :, :d]], -1); pv = np.array([TAU0 ** 2] + [TAU2] * d)
    d2 = ((Xtr[:, :, None] - Xtr[:, None]) ** 2).sum(-1); K0 = (A * pv) @ A.transpose(0, 2, 1)
    C = np.stack([K0 + a ** 2 * np.exp(-0.5 * d2 / l ** 2) for a, l in GPH], 1) + sig ** 2 * np.eye(N); Ci, al, q, ld = stats(C, y)
    if Xte is None:
        return q, ld, None, None
    M = Xte.shape[1]; B = np.concatenate([np.ones((n, M, 1)), Fte[:, :, :d]], -1); e2 = ((Xte[:, :, None] - Xtr[:, None]) ** 2).sum(-1); K1 = (B * pv) @ A.transpose(0, 2, 1)
    Kte = np.stack([K1 + a ** 2 * np.exp(-0.5 * e2 / l ** 2) for a, l in GPH], 1); kd = np.stack([(B ** 2 * pv).sum(-1) + a ** 2 for a, l in GPH], 1)
    return q, ld, np.einsum("nmtj,nmj->nmt", Kte, al), kd + sig ** 2 - np.einsum("nmti,nmij,nmtj->nmt", Kte, Ci, Kte)


def designs(F, models, extra=None):
    n, N, _ = F.shape; cols = [np.ones((n, len(models), N, 1))]
    if len(models[0]):
        cols.append(F[:, :, np.array(models)].transpose(0, 2, 1, 3))
    if extra is not None:
        cols.append(np.broadcast_to(extra[:, None], (n, len(models), N, extra.shape[-1])))
    return np.concatenate(cols, -1)


def pooled(col):
    a = np.logaddexp(np.log1p(-PG[:-1])[:, None], np.log(PG[:-1])[:, None] + col[None]).sum(1)
    return float(lse(np.concatenate([a, [col.sum()]]), 0) - math.log(len(PG)))


class Space:
    """d inputs on the box: the library (the inputs and their products in pairs, scaled on reference points), the arguments
    a curve may be a function of, and the hypotheses (an argument and a multiplier)"""
    _cache = {}

    def __new__(cls, d):
        if d not in cls._cache:
            self = super().__new__(cls); self._init(d); cls._cache[d] = self
        return cls._cache[d]

    def _init(self, d):
        self.d = d; self.REF = np.random.default_rng(0).uniform(BOX[0], BOX[1], (6000, d))
        V = [(f"x{j + 1}", (lambda j: lambda x: x[..., j])(j)) for j in range(d)]
        raw = V + [(f"{a}*{b}", (lambda fa, fb: lambda x: fa(x) * fb(x))(fa, fb)) for (a, fa), (b, fb) in itertools.combinations_with_replacement(V, 2)]
        Lr = design([f for _, f in raw], self.REF); mu, sd = Lr.mean(0), Lr.std(0)
        self.lib = [(lambda f, m, s: lambda x: (f(x) - m) / s)(f, m, s) for (_, f), m, s in zip(raw, mu, sd)]; self.libnames = [n for n, _ in raw]; self.p = len(raw)
        self.Q = np.linalg.qr(np.concatenate([np.ones((6000, 1)), (Lr - mu) / sd], 1))[0]
        self.SIZES = [list(itertools.combinations(range(self.p), k)) for k in range(4) if k <= self.p]
        args = []
        for dr in itertools.product((1, 0, -1), repeat=d):
            nz = [j for j in range(d) if dr[j]]
            if not nz or dr[nz[0]] < 0:
                continue
            ln = "".join(("+" if dr[j] > 0 else "-") + f"x{j + 1}" for j in nz).lstrip("+"); args.append((ln if len(nz) == 1 else f"({ln})", (lambda dr: lambda x: x @ np.array(dr, float))(dr)))
            if len(nz) > 1:
                lg = "".join(("*" if dr[j] > 0 else "/") + f"x{j + 1}" for j in nz).lstrip("*"); args.append((f"({lg})", (lambda dr: lambda x: np.log(x) @ np.array(dr, float))(dr)))
        self.ARGS = args; self.MULT = [("1", None)] + V
        self.HYPS = [(a, m) for a in range(len(args)) for m in range(len(self.MULT)) if not (m and args[a][0] == self.MULT[m][0])]


def hat(u, knots):
    u = np.clip(u, knots[0], knots[-1]); j = np.clip(np.searchsorted(knots, u, side="right") - 1, 0, len(knots) - 2)
    w = (u - knots[j]) / (knots[j + 1] - knots[j]); out = np.zeros(u.shape + (len(knots),))
    np.put_along_axis(out, j[..., None], (1 - w)[..., None], -1); np.put_along_axis(out, (j + 1)[..., None], w[..., None], -1)
    return out


def _pen(K):
    D = np.diff(np.eye(K), 2, axis=0)
    return D.T @ D


def curve_basis(sp, h, K):
    (an, af), (mn, mf) = sp.ARGS[h[0]], sp.MULT[h[1]]; knots = np.unique(np.quantile(af(sp.REF), np.linspace(0, 1, K)))
    def Bf(X):
        Bx = hat(af(X), knots)
        return Bx if mf is None else Bx * mf(X)[..., None]
    return {"Bf": Bf, "knots": knots, "unity": mf is None, "name": ("" if mf is None else mn + "*") + "f" + (an if an.startswith("(") else f"({an})"), "af": af, "Om": _pen(len(knots)) + 1e-6 * np.eye(len(knots))}


def surf_basis(sp, au, av, ks):
    (un, afu), (vn, afv) = sp.ARGS[au], sp.ARGS[av]; ku = np.unique(np.quantile(afu(sp.REF), np.linspace(0, 1, ks))); kv = np.unique(np.quantile(afv(sp.REF), np.linspace(0, 1, ks)))
    def Bf(X):
        Hu, Hv = hat(afu(X), ku), hat(afv(X), kv)
        return (Hu[..., :, None] * Hv[..., None, :]).reshape(X.shape[:-1] + (-1,))
    Om = np.kron(_pen(len(ku)), np.eye(len(kv))) + np.kron(np.eye(len(ku)), _pen(len(kv))) + 1e-6 * np.eye(len(ku) * len(kv))
    return {"Bf": Bf, "unity": True, "Om": Om, "ku": ku, "kv": kv, "shape": (len(ku), len(kv)), "name": f"F({un.strip('()')}, {vn.strip('()')})"}


def clean(A, bs, Bx):
    """columns known up to an invertible mix (and, on a basis that sums to one, up to constants): centred, of unit spread and
    uncorrelated over the training points"""
    A = A.reshape(len(A), -1); H = (Bx @ A).reshape(-1, A.shape[1])
    if bs["unity"]:
        A = A - H.mean(0); H = H - H.mean(0)
    C = H.T @ H / len(H); w, v = np.linalg.eigh(C)
    return A @ (v / np.sqrt(np.maximum(w, 1e-24)))


def prep(fl):
    sp, y = fl.sp, fl.y; n, N = y.shape; ls1 = np.log(fl.size[1:] / fl.size[1:].sum()); Ci, ay, q, ld, lpm = [], [], [], [], []
    for k, sz in enumerate(sp.SIZES[:3]):
        A = designs(fl.F, sz); pv = np.array([TAU0 ** 2] + [TAU2] * k); q_, ld_, ci, a, _, _ = lin(A, pv, y, fl.sig)
        Ci.append(ci); ay.append(a); q.append(q_); ld.append(ld_); lpm.append(np.full(len(sz), ls1[k] - math.log(len(sz))))
    pre = {"Ci": np.concatenate(Ci, 1), "ay": np.concatenate(ay, 1), "q": np.concatenate(q, 1), "ld": np.concatenate(ld, 1), "lpm": np.concatenate(lpm), "N": N}
    lm0 = mixk(pre["q"], pre["ld"], N) + pre["lpm"]; rho = np.exp(lm0 - lse(lm0, 1)[:, None])
    pre["Cb"] = np.einsum("nm,nmij->nij", rho, pre["Ci"]); pre["Yb"] = np.einsum("nm,nmi,nmj->nij", rho, pre["ay"], pre["ay"]); pre["y"] = y
    return pre


def take(pre, sel):
    return {k: (v[sel] if k in ("Ci", "ay", "q", "ld", "Cb", "Yb", "y") else v) for k, v in pre.items()}


MEANSTART = False; USTEPS = 4; UNU = 0.2; UM2 = False
USAGE = False  # learn from the fleet how its systems use a term (the mean and spread of the coefficient), not only the term


def moments(pre, H):
    if H.ndim == 2:
        H = H[..., None]
    G = np.einsum("nmij,njk->nmik", pre["Ci"], H)
    return np.einsum("nmik,nil->nmkl", G, H), np.einsum("nmi,nik->nmk", pre["ay"], H)


def weigh(pre, den, H, pr=None, mom=None):
    """a term with values H (n, N, k) at the training points: pooled evidence, each system's log evidence ratio, and what EM needs.
    pr = (m, V): the coefficient is drawn around m with covariance V (default: around zero with variance TAU2)"""
    if H.ndim == 2:
        H = H[..., None]
    k = H.shape[-1]; S, t = moments(pre, H) if mom is None else mom
    if k == 1:  # one column: the same formulas without matrix calls
        m, V = (0.0, TAU2) if pr is None else (float(pr[0][0]), float(pr[1][0, 0])); S1 = S[..., 0, 0]; t1 = t[..., 0]; u = t1 - S1 * m; R = 1.0 + S1 * V
        lm = mixk(pre["q"] - 2 * t1 * m + S1 * m * m - V * u * u / R, pre["ld"] + np.log(R), pre["N"]) + pre["lpm"]; col = lse(lm, 1) - den
        return pooled(col), col, lm, (m + V * u / R)[..., None], (V / R)[..., None, None]
    if pr is None:
        R = np.eye(k) + TAU2 * S; sol = np.linalg.solve(R, t[..., None])[..., 0]; quad = pre["q"] - TAU2 * (t * sol).sum(-1); c = TAU2 * sol; P = TAU2 * np.linalg.inv(R)
    else:
        m, V = pr; u = t - S @ m; R = np.eye(k) + S @ V; sol = np.linalg.solve(R, u[..., None])[..., 0]; Vs = sol @ V
        quad = pre["q"] - 2 * t @ m + np.einsum("nmkl,k,l->nm", S, m, m) - (u * Vs).sum(-1); c = m + Vs; P = V @ np.linalg.inv(R)
    lm = mixk(quad, pre["ld"] + np.linalg.slogdet(R)[1], pre["N"]) + pre["lpm"]; col = lse(lm, 1) - den
    return pooled(col), col, lm, c, P


def usage(pre, den, H, steps=USTEPS, nu=None, mom=None, init=None):
    """how the fleet uses a term: mean and covariance of its coefficient over the systems that use it, with one imagined system
    at the default (zero, TAU2) so that a term few systems use keeps the default"""
    if not USAGE:
        return None
    if H.ndim == 2:
        H = H[..., None]
    k = H.shape[-1]; pr = init; lpg = np.log(PG); mom = moments(pre, H) if mom is None else mom; nu = UNU if nu is None else nu
    with np.errstate(divide="ignore"):
        l1pg = np.log1p(-PG)
    for s in range(steps):
        _, col, lm, c, P = weigh(pre, den, H, pr, mom)
        j = int(np.argmax(np.logaddexp(l1pg[:, None], lpg[:, None] + col[None]).sum(1))); r = np.exp(lpg[j] + col - np.logaddexp(l1pg[j], lpg[j] + col))
        w = r[:, None] * np.exp(lm - lse(lm, 1)[:, None]); W = w.sum(); m = np.einsum("nm,nmk->k", w, c) / (W + nu); d = c - m
        V = (np.einsum("nm,nmk,nml->kl", w, d, d) + np.einsum("nm,nmkl->kl", w, P) + nu * (TAU2 * np.eye(k) + (np.outer(m, m) if UM2 else 0.0))) / (W + nu); pr = (m, (V + V.T) / 2 + 1e-8 * np.eye(k))
    return pr


def spectral(pre, om, Bx, bs, lam, k):
    Ms = np.einsum("n,nik,nil->kl", om, Bx, pre["Cb"] @ Bx); My = np.einsum("n,nik,nil->kl", om, Bx, pre["Yb"] @ Bx)
    R = Ms + lam * bs["Om"] + 1e-9 * np.trace(Ms) / len(Ms) * np.eye(len(Ms)); Li = np.linalg.inv(np.linalg.cholesky(R)); w, v = np.linalg.eigh(Li @ (My - Ms) @ Li.T)
    return [Li.T @ v[:, -1 - j] for j in range(k)]


def em(pre, den, Bx, bs, A0, iters, lam, raw=False):
    """A (K, k): the knot values of the k columns; returns them and the pooled evidence after the last step"""
    A = A0.reshape(len(A0), -1) if raw else clean(A0, bs, Bx); K, k = A.shape; lpg = np.log(PG); Omk = np.kron(bs["Om"], np.eye(k))
    with np.errstate(divide="ignore"):
        l1pg = np.log1p(-PG)
    pr = None
    for it in range(iters):
        H = Bx @ A; mom = moments(pre, H); pr = usage(pre, den, H, mom=mom) if (pr is None or k > 1) else usage(pre, den, H, 1, mom=mom, init=pr); ev, col, lm, c, V = weigh(pre, den, H, pr, mom)
        j = int(np.argmax(np.logaddexp(l1pg[:, None], lpg[:, None] + col[None]).sum(1))); r = np.exp(lpg[j] + col - np.logaddexp(l1pg[j], lpg[j] + col))
        rho = np.exp(lm - lse(lm, 1)[:, None]); w = r[:, None] * rho
        Ecc = c[..., :, None] * c[..., None, :] + V; Cbar = np.einsum("nm,nmab,nmij->nabij", w, Ecc, pre["Ci"])
        Mx = np.einsum("nik,nabil->kalb", Bx, Cbar @ Bx[:, None, None], optimize=True).reshape(K * k, K * k) + lam * Omk
        gv = np.einsum("nik,nai->ka", Bx, np.einsum("nm,nma,nmi->nai", w, c, pre["ay"])).reshape(K * k)
        A = clean(np.linalg.solve(Mx, gv).reshape(K, k), bs, Bx)
    H = Bx @ A; mom = moments(pre, H)
    return A, weigh(pre, den, H, usage(pre, den, H, mom=mom) if (pr is None or k > 1) else usage(pre, den, H, 2, mom=mom, init=pr), mom)[0]


def mean_start(pre, Bx, bs, lam):
    """the classical start: one curve for the fleet with only a level of its own for each system"""
    Bc = Bx - Bx.mean(1, keepdims=True); yc = pre["y"] - pre["y"].mean(1, keepdims=True); K = Bx.shape[-1]; M = np.einsum("nik,nil->kl", Bc, Bc)
    return np.linalg.solve(M + lam * bs["Om"] + 1e-6 * np.trace(M) / K * np.eye(K), np.einsum("nik,ni->k", Bc, yc))[:, None]


def fit(pre, den, om, Bx, bs, lam, quick, iters, k=1, nstart=3, extra=()):
    if USAGE and k == 1 and MEANSTART:
        extra = tuple(extra) + (mean_start(pre, Bx, bs, lam),)
    sp = spectral(pre, om, Bx, bs, lam, max(nstart, k) if k == 1 else k)
    starts = [s[:, None] for s in sp[:nstart]] if k == 1 else [np.stack(sp[:k], 1)]
    first = [em(pre, den, Bx, bs, a0, quick, lam) for a0 in starts] + [em(pre, den, Bx, bs, a0, quick, lam, raw=True) for a0 in extra]
    A, ev = max(first, key=lambda r: r[1])
    return em(pre, den, Bx, bs, A, iters - quick, lam, raw=True) if iters > quick else (A, ev)


def crossfit(pre, den, om, Bx, bs, lam, quick, iters, folds, k=1, nstart=3):
    n = len(den); col = np.zeros(n)
    for f in range(folds):
        te = np.arange(n) % folds == f; tr = ~te; A, _ = fit(take(pre, tr), den[tr], om[tr], Bx[tr], bs, lam, quick, iters, k, nstart)
        col[te] = weigh(take(pre, te), den[te], Bx[te] @ A, usage(take(pre, tr), den[tr], Bx[tr] @ A))[1]
    return pooled(col)


def cut(aS, bsS, bu, bv):
    """a surface's grid values as one product of two curves on the curves' own knots. The constant is free (every system has
    an intercept): the one that leaves the most of the grid in a single product is taken out first."""
    Sg = aS.reshape(bsS["shape"]); best = None
    for c in np.linspace(-3, 3, 41) * Sg.std():
        U, sv, Vt = np.linalg.svd(Sg + c); share = sv[0] ** 2 / (sv ** 2).sum()
        if best is None or share > best[0]:
            best = (share, U[:, 0] * math.sqrt(sv[0]), Vt[0] * math.sqrt(sv[0]))
    return np.interp(bu["knots"], bsS["ku"], best[1]), np.interp(bv["knots"], bsS["kv"], best[2]), float(best[0])


def fit_product(pre, den, Bu, bu, Bv, bv, lam, a, b, sweeps=6, inner=4):
    nu = dict(bu, unity=False); nv = dict(bv, unity=False); ev = -np.inf
    for s in range(sweeps):
        a = em(pre, den, Bu * (Bv @ b)[..., None], nu, a, inner, lam)[0][:, 0]
        b, ev = em(pre, den, Bv * (Bu @ a)[..., None], nv, b, inner, lam); b = b[:, 0]
    return a, b, ev


class Fleet:
    def __init__(self, X, y, sig, Xte=None, seed=0, K=24, ks=8, lam=3.0, folds=4, quick=6, iters=30, T=14.7, lshort=8, sshort=4, margin=3.0, null=False, verbose=None):
        n, N, d = X.shape; self.X, self.y, self.sig, self.Xte = X, y, sig, Xte; self.sp = Space(d); self.F = design(self.sp.lib, X); self.Fe = design(self.sp.lib, Xte) if Xte is not None else None
        self.K, self.ks, self.lam, self.folds, self.quick, self.iters, self.T, self.lshort, self.sshort, self.margin = K, ks, lam, folds, quick, iters, T, lshort, sshort, margin
        self.rng = np.random.default_rng(seed); self.terms = []; self.cls = np.ones(2); self.size = np.ones(4); self.bases = {}; self.log = []; self.say = verbose or (lambda *a: None)
        self.own = np.argsort(self.rng.random((n, N)), 1) if null else None; self.perm = np.argsort(self.rng.random((n, N)), 1)
        self.refit(self.classes())

    # ---- the per-system model
    def classes(self, test=False):
        sp, F, y, sig = self.sp, self.F, self.y, self.sig; Fe = self.Fe if test else None; n, N = y.shape; comps = []
        for k, sz in enumerate(sp.SIZES):
            m = len(sz); q, ld, _, _, mu, v = lin(designs(F, sz), np.array([TAU0 ** 2] + [TAU2] * k), y, sig, designs(Fe, sz) if test else None); comps.append((np.full(m, 0), np.full(m, k), np.full(m, m), q, ld, mu, v))
        q, ld, mu, v = gp(self.X, F, y, sig, sp.d, self.Xte if test else None, Fe); m = len(GPH); comps.append((np.full(m, 1), np.full(m, -1), np.full(m, m), q, ld, mu, v))
        for j, t in enumerate(self.terms):
            kb = t["H"].shape[-1]
            for k, sz in enumerate(sp.SIZES[:3]):
                m = len(sz); q, ld, _, _, mu, v = lin(designs(F, sz, t["H"]), np.array([TAU0 ** 2] + [TAU2] * (k + kb)), y - t["off"] if "off" in t else y, sig, designs(Fe, sz, t["He"]) if test else None)
                comps.append((np.full(m, 2 + j), np.full(m, k + 1), np.full(m, m), q, ld, mu + t["offe"][:, None] if test and "off" in t else mu, v))
        cid, sz, cnt = (np.concatenate([c[i] for c in comps]) for i in range(3)); q = np.concatenate([c[3] for c in comps], 1); ld = np.concatenate([c[4] for c in comps], 1)
        o = {"cid": cid, "sz": sz, "cnt": cnt, "lm": mixk(q, ld, N)}
        if test:
            o["mu"] = np.concatenate([c[5] for c in comps], 1)
        return o

    def lprior(self, o):
        cid, sz = o["cid"], o["sz"]; lp = np.log(self.cls / self.cls.sum())[cid] - np.log(o["cnt"]); lsz = np.log(self.size / self.size.sum()); ls1 = np.log(self.size[1:] / self.size[1:].sum())
        return lp + np.where(cid == 0, lsz[np.maximum(sz, 0)], 0.0) + np.where(cid >= 2, ls1[np.maximum(sz - 1, 0)], 0.0)

    def refit(self, o, iters=50):
        for it in range(iters + 1):
            lw = self.lprior(o)[None] + o["lm"]; tot = lse(lw, 1)
            if it < iters:
                wm = np.exp(lw - tot[:, None]); self.cls = 1 + np.array([wm[:, o["cid"] == c].sum() for c in range(2 + len(self.terms))]); self.size = 1 + np.array([wm[:, o["sz"] == k].sum() for k in range(4)])
        return tot

    def predict(self):
        o = self.classes(test=True); lw = self.lprior(o)[None] + o["lm"]; w = np.exp(lw - lse(lw, 1)[:, None])
        return np.einsum("nm,nmt->nt", w, o["mu"]), np.stack([w[:, o["cid"] == c].sum(1) for c in range(2 + len(self.terms))], 1)

    def unexplained(self, o, j=None):
        lw = self.lprior(o)[None] + o["lm"]; w = np.exp(lw - lse(lw, 1)[:, None])
        return 1.0 - w[:, (o["cid"] >= 2) & (o["cid"] != (-1 if j is None else 2 + j))].sum(1)

    # ---- candidates
    def bx(self, bs, twin=False):
        Bx = bs["Bf"](self.X)
        if self.own is not None:
            Bx = np.take_along_axis(Bx, self.own[:, :, None], 1)
        return np.take_along_axis(Bx, self.perm[:, :, None], 1) if twin else Bx

    def cbasis(self, h):
        if h not in self.bases:
            self.bases[h] = curve_basis(self.sp, h, self.K)
        return self.bases[h]

    def sbasis(self, pair):
        if ("surface",) + tuple(pair) not in self.bases:  # its own key: a pair of arguments must not be read as (argument, multiplier)
            self.bases[("surface",) + tuple(pair)] = surf_basis(self.sp, pair[0], pair[1], self.ks)
        return self.bases[("surface",) + tuple(pair)]

    def cf_product(self, pre, den, om, pair, twin=False, final=False):
        """cross-fitted evidence of the product cut from the surface of this pair (or, final, the product fitted on every system)"""
        bS = self.sbasis(pair); bu, bv = self.cbasis((pair[0], 0)), self.cbasis((pair[1], 0)); BS, Bu, Bv = self.bx(bS, twin), self.bx(bu, twin), self.bx(bv, twin); n = len(den)
        def one(tr):
            aS, _ = fit(take(pre, tr), den[tr], om[tr], BS[tr], bS, self.lam, self.quick, self.iters); a0, b0, share = cut(aS[:, 0], bS, bu, bv)
            return fit_product(take(pre, tr), den[tr], Bu[tr], bu, Bv[tr], bv, self.lam, a0, b0) + (share,)
        if final:
            return one(np.ones(n, bool))
        col = np.zeros(n)
        for f in range(self.folds):
            te = np.arange(n) % self.folds == f; a, b, _, _ = one(~te); col[te] = weigh(take(pre, te), den[te], (Bu[te] @ a) * (Bv[te] @ b), usage(take(pre, ~te), den[~te], (Bu[~te] @ a) * (Bv[~te] @ b)))[1]
        return pooled(col)

    def grow(self, shapes=("curve", "family", "surface", "product"), rounds=4, maxterms=8):
        sp = self.sp; arg = (self.lam, self.quick, self.iters); t0 = time.time()
        for rnd in range(rounds):
            if len(self.terms) >= maxterms:
                break
            o = self.classes(); den = self.refit(o); pre = prep(self); o = self.classes(); om = self.unexplained(o); cand = {}; rec = {"round": rnd}
            # curves: every hypothesis screened on halves, the short list cross-fitted in full
            q1 = {h: crossfit(pre, den, om, self.bx(self.cbasis(h)), self.cbasis(h), self.lam, self.quick, self.quick, 2, nstart=1) for h in sp.HYPS}
            order = sorted(sp.HYPS, key=lambda h: -q1[h]); short = order[:self.lshort]; rec["screen"] = [(self.cbasis(h)["name"], round(q1[h], 1)) for h in order[:6]]
            for h in short:
                cand[("curve", h)] = crossfit(pre, den, om, self.bx(self.cbasis(h)), self.cbasis(h), *arg, self.folds)
            if "family" in shapes:  # k curves of one argument, for the arguments of the best plain curves
                plain = [h for h in order if h[1] == 0][:3]
                for h in plain:
                    for k in (2, 3):
                        cand[(f"family{k}", h)] = crossfit(pre, den, om, self.bx(self.cbasis(h)), self.cbasis(h), *arg, self.folds, k=k)
            if ("surface" in shapes or "product" in shapes) and len(sp.ARGS) > 1:
                pairs = list(itertools.combinations(range(len(sp.ARGS)), 2))
                q2 = {p: crossfit(pre, den, om, self.bx(self.sbasis(p)), self.sbasis(p), self.lam, self.quick, self.quick, 2, nstart=1) for p in pairs}
                po = sorted(pairs, key=lambda p: -q2[p])[:self.sshort]; rec["surface screen"] = [(self.sbasis(p)["name"], round(q2[p], 1)) for p in po]
                for p in po:
                    if "surface" in shapes:
                        cand[("surface", p)] = crossfit(pre, den, om, self.bx(self.sbasis(p)), self.sbasis(p), *arg, self.folds)
                    if "product" in shapes:
                        cand[("product", p)] = self.cf_product(pre, den, om, p)
            best = max(cand, key=lambda c: cand[c]); rec["candidates"] = sorted(((c[0], self.name(c), round(v, 1)) for c, v in cand.items()), key=lambda r: -r[2])[:10]
            if cand[best] < self.T:
                rec["stop"] = "best under threshold"; self.log.append(rec); self.say(rec); break
            ok = [c for c in cand if cand[c] >= max(self.T, cand[best] - self.margin)]; pick = min(ok, key=lambda c: (SIZE[c[0]], -cand[c])); tw = self.twin(pre, den, om, pick)
            rec.update({"best": (best[0], self.name(best), round(cand[best], 1)), "pick": (pick[0], self.name(pick), round(cand[pick], 1)), "twin": round(tw, 1)})
            if cand[pick] - tw < self.T:
                rec["stop"] = "twin too close"; self.log.append(rec); self.say(rec); break
            t = self.make_term(pre, den, om, pick)
            if t is None:
                rec["stop"] = "term not usable"; self.log.append(rec); self.say(rec); break
            self.terms.append(t); self.cls = np.append(self.cls, 1.0); self.refit(self.classes()); rec["adopted"] = t["name"]; rec["share"] = round(float(self.cls[-1] / self.cls.sum()), 3); rec["sec"] = round(time.time() - t0, 1)
            self.log.append(rec); self.say(rec)
        return self

    def name(self, c):
        kind, key = c
        if kind == "curve":
            return self.cbasis(key)["name"]
        if kind.startswith("family"):
            return f"{kind[-1]} curves " + self.cbasis(key)["name"]
        an, bn = self.sp.ARGS[key[0]][0], self.sp.ARGS[key[1]][0]
        return self.sbasis(key)["name"] if kind == "surface" else f"f({an.strip('()')})*g({bn.strip('()')})"

    def twin(self, pre, den, om, c):
        kind, key = c; arg = (self.lam, self.quick, self.iters)
        if kind == "product":
            return self.cf_product(pre, den, om, key, twin=True)
        bs = self.sbasis(key) if kind == "surface" else self.cbasis(key)
        return crossfit(pre, den, om, self.bx(bs, True), bs, *arg, self.folds, k=int(kind[-1]) if kind.startswith("family") else 1)

    def make_term(self, pre, den, om, c):
        kind, key = c; arg = (self.lam, self.quick, self.iters); sp = self.sp
        if kind == "product":
            bu, bv = self.cbasis((key[0], 0)), self.cbasis((key[1], 0)); a, b, ev, share = self.cf_product(pre, den, om, key, final=True)
            fn = (lambda bu, bv, a, b: lambda x: ((bu["Bf"](x) @ a) * (bv["Bf"](x) @ b))[..., None])(bu, bv, a, b); spec = {"a": a, "b": b, "rank1": share}
        else:
            bs = self.sbasis(key) if kind == "surface" else self.cbasis(key); A, ev = fit(pre, den, om, self.bx(bs), bs, *arg, k=int(kind[-1]) if kind.startswith("family") else 1)
            fn = (lambda bs, A: lambda x: bs["Bf"](x) @ A)(bs, A); spec = {"A": A}
        v = fn(sp.REF)
        if not (np.all(np.isfinite(v)) and v.std(0).min() > 1e-9):
            return None
        z = v - v.mean(0); r = z - sp.Q @ (sp.Q.T @ z)
        if (np.linalg.norm(r, axis=0) / np.linalg.norm(z, axis=0)).max() < 1e-3:
            return None
        H = fn(self.X)
        if self.own is not None:
            H = np.take_along_axis(H, self.own[:, :, None], 1)
        pr = usage(pre, den, H); He = fn(self.Xte) if self.Xte is not None else None; t = {"name": self.name(c), "kind": kind, "key": key, "fn": fn, "H": H, "He": He, "spec": spec, "ev": ev, "use": pr}
        if pr is not None:  # the same model written with a coefficient around zero of variance TAU2: shift the response, rescale the columns
            L = np.linalg.cholesky(pr[1]) / TAU; t.update({"off": H @ pr[0], "offe": He @ pr[0] if He is not None else None, "H": H @ L, "He": He @ L if He is not None else None})
        return t


def agreement(sp, fn, true_raw):
    """the share of a true term (library taken out, on the box) that a term's columns hold"""
    def rem(v):
        z = v - v.mean(0); return z - sp.Q @ (sp.Q.T @ z)
    t = rem(true_raw(sp.REF)); H = rem(fn(sp.REF)); H = H.reshape(len(H), -1); coef = np.linalg.lstsq(H, t, rcond=None)[0]
    return float(1 - ((t - H @ coef) ** 2).sum() / (t ** 2).sum())
