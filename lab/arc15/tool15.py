"""ARC-15: a regression tool for a fleet of noisy systems that invents terms for its own language.

A system is one hidden law y = f(x1, x2, x3) observed at a few points with noise of known instrument size. The tool
predicts each system's law away from its measured points. It is a mixture of classes of models:

  language        an intercept and at most three of the nine features of a quadratic in x1, x2, x3
  nonparametric   an intercept, the three linear features and a smooth kernel: fits inside the measured window,
                  cannot extrapolate
  adopted         one class for each hypothesis adopted from the fleet (below): the adopted term with an intercept
                  and at most two library features

Every model has a noise scale of its own, unknown above the instrument's floor (a grid of scales with the coefficient
prior scaling with the noise, so one factorisation serves every scale). The share of each class, the sizes of models
and the dials used in a family are learned from the fleet as it is read.

Invention. Every `every` systems the tool looks at the last `window` systems (training points only) and scores
hypotheses about a term the language lacks:
  TERM     one member of a family for the whole fleet (its dial, if it has one, tuned by the fleet);
  FAMILY   a family whose dial is a property of each system.
The evidence of a hypothesis is pooled over the systems: log of the mean, over the share p of systems that use it, of
the product over systems of (1 - p) + p * (marginal likelihood of the system under the new class / under the present
mixture). A hypothesis is adopted when its evidence reaches the threshold log(hypotheses * tests / alpha) and also
exceeds by that threshold the evidence of every shuffled twin on the short list (the same members with their values
permuted across the rows of each system).

Comparison arms: no invention (BASE); candidates shuffled (NULL); no pooling, every system weighs every candidate by
itself (BIG); the right classes present from the start (GIVEN).

Nothing here is trained by gradient descent and nothing is read from outside this folder."""
import itertools
import math
import time

import numpy as np

TAU, TAU0 = 1.0, 3.0  # prior standard deviation of a coefficient of a scaled feature, and of the intercept
KAP = 2.0 ** np.arange(0, 15); LW = np.log(np.array([0.5] + [0.5 / 14] * 14))  # noise scales (variance multipliers) and their prior
SIZES = [list(itertools.combinations(range(9), k)) for k in range(4)]
GPH = [(a, l) for a in (0.3, 1.0, 3.0) for l in (0.5, 1.0, 2.0)]  # amplitudes and length scales of the smooth kernel
PG = np.array([0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0])  # shares of the fleet a hypothesis may serve


def lse(a, axis):
    m = a.max(axis, keepdims=True); m = np.where(np.isfinite(m), m, 0.0)
    return (m + np.log(np.exp(a - m).sum(axis, keepdims=True))).squeeze(axis)


def design(fs, X):
    return np.stack([f(X) for f in fs], -1) if len(fs) else np.zeros(X.shape[:-1] + (0,))


def mixk(q, ld, N):
    """log marginal likelihood with the noise scale mixed out"""
    return lse(LW - 0.5 * (q[..., None] / KAP + ld[..., None] + N * np.log(KAP) + N * np.log(2 * np.pi)), -1)


def stats(C, y):
    Ci = np.linalg.inv(C); a = np.einsum("nmij,nj->nmi", Ci, y)
    return Ci, a, np.einsum("nmi,ni->nm", a, y), np.linalg.slogdet(C)[1]


def lin(Atr, pv, y, sig, Ate=None):
    N = Atr.shape[2]; C = (Atr * pv) @ Atr.transpose(0, 1, 3, 2) + sig ** 2 * np.eye(N); Ci, a, q, ld = stats(C, y)
    if Ate is None:
        return q, ld, Ci, None, None
    Kte = (Ate * pv) @ Atr.transpose(0, 1, 3, 2)
    return q, ld, Ci, np.einsum("nmtj,nmj->nmt", Kte, a), (Ate ** 2 * pv).sum(-1) + sig ** 2 - np.einsum("nmti,nmij,nmtj->nmt", Kte, Ci, Kte)


def gp(Xtr, Ftr, y, sig, Xte=None, Fte=None):
    n, N, _ = Xtr.shape; A = np.concatenate([np.ones((n, N, 1)), Ftr[:, :, :3]], -1); pv = np.array([TAU0 ** 2] + [TAU ** 2] * 3)
    d2 = ((Xtr[:, :, None] - Xtr[:, None]) ** 2).sum(-1); K0 = (A * pv) @ A.transpose(0, 2, 1)
    C = np.stack([K0 + a ** 2 * np.exp(-0.5 * d2 / l ** 2) for a, l in GPH], 1) + sig ** 2 * np.eye(N); Ci, al, q, ld = stats(C, y)
    if Xte is None:
        return q, ld, None, None
    M = Xte.shape[1]; B = np.concatenate([np.ones((n, M, 1)), Fte[:, :, :3]], -1); e2 = ((Xte[:, :, None] - Xtr[:, None]) ** 2).sum(-1); K1 = (B * pv) @ A.transpose(0, 2, 1)
    Kte = np.stack([K1 + a ** 2 * np.exp(-0.5 * e2 / l ** 2) for a, l in GPH], 1); kd = np.stack([(B ** 2 * pv).sum(-1) + a ** 2 for a, l in GPH], 1)
    return q, ld, np.einsum("nmtj,nmj->nmt", Kte, al), kd + sig ** 2 - np.einsum("nmti,nmij,nmtj->nmt", Kte, Ci, Kte)


def designs(F, models, extra=None):
    n, N, _ = F.shape; cols = [np.ones((n, len(models), N, 1))]
    if len(models[0]):
        cols.append(F[:, :, np.array(models)].transpose(0, 2, 1, 3))
    if extra is not None:
        cols.append(np.broadcast_to(extra[:, None, :, None], (n, len(models), N, 1)))
    return np.concatenate(cols, -1)


BOX = (0.5, 3.0); WIDTH = 1.5
REF = np.random.default_rng(0).uniform(BOX[0], BOX[1], (6000, 3)); INLAB = np.all(REF <= BOX[0] + WIDTH, 1)
V = [("x1", lambda x: x[..., 0]), ("x2", lambda x: x[..., 1]), ("x3", lambda x: x[..., 2])]
LIBRAW = V + [(f"{a}*{b}", (lambda fa, fb: lambda x: fa(x) * fb(x))(fa, fb)) for (a, fa), (b, fb) in itertools.combinations_with_replacement(V, 2)]
ARGS = list(V)
for (a, fa), (b, fb) in itertools.combinations(V, 2):
    ARGS += [(f"({a}+{b})", (lambda fa, fb: lambda x: fa(x) + fb(x))(fa, fb)), (f"({a}-{b})", (lambda fa, fb: lambda x: fa(x) - fb(x))(fa, fb)),
             (f"({a}*{b})", (lambda fa, fb: lambda x: fa(x) * fb(x))(fa, fb)), (f"({a}/{b})", (lambda fa, fb: lambda x: fa(x) / fb(x))(fa, fb)),
             (f"({b}/{a})", (lambda fa, fb: lambda x: fb(x) / fa(x))(fa, fb))]
G2 = [2.0 ** e for e in np.arange(-2, 2, 0.5)]
DIAL = [("{v}^{t}", lambda v, t: v ** t, [-2, -1.5, -1, -0.5, 0.5, 1.5, 2.5, 3], False), ("exp(-{t}*{v})", lambda v, t: np.exp(-t * v), G2, True), ("{v}/({t}+{v})", lambda v, t: v / (t + v), G2, True),
        ("sin({t}*{v})", lambda v, t: np.sin(t * v), [2 * g for g in G2], True), ("cos({t}*{v})", lambda v, t: np.cos(t * v), [2 * g for g in G2], True)]
ONE = [("{v}", lambda v: v), ("log({v})", lambda v: np.log(v)), ("tanh({v})", lambda v: np.tanh(v)), ("exp(-{v}^2)", lambda v: np.exp(-v ** 2)), ("abs({v})", lambda v: np.abs(v)),
       ("{v}*log({v})", lambda v: v * np.log(v)), ("1/(1+{v}^2)", lambda v: 1 / (1 + v ** 2)), ("exp({v})", lambda v: np.exp(v))]
_L = design([f for _, f in LIBRAW], REF); _MU, _SD = _L.mean(0), _L.std(0)
LIB = [(n, (lambda f, m, s: lambda x: (f(x) - m) / s)(f, m, s)) for (n, f), m, s in zip(LIBRAW, _MU, _SD)]
_Q = np.linalg.qr(np.concatenate([np.ones((6000, 1)), (_L - _MU) / _SD], 1))[0]; _QL = np.linalg.qr(np.concatenate([np.ones((int(INLAB.sum()), 1)), ((_L - _MU) / _SD)[INLAB]], 1))[0]


def vet(f, zmax=12.0):
    """a raw term -> (scaled term, its unit remainder on the box once the library is taken out), or None"""
    with np.errstate(all="ignore"):
        v = f(REF)
    if not np.all(np.isfinite(v)):
        return None
    m, s = v.mean(), v.std()
    if not s > 1e-9:
        return None
    z = (v - m) / s
    if np.abs(z).max() > zmax:
        return None
    r = z - _Q @ (_Q.T @ z)
    if np.linalg.norm(r) / np.linalg.norm(z) < 1e-3:
        return None
    return (lambda x: (f(x) - m) / s), r / np.linalg.norm(r)


def raw_families():
    out = []
    for an, af in ARGS:
        for mult in [None] + V:
            pre = "" if mult is None else mult[0] + "*"; mf = (lambda x: 1.0) if mult is None else mult[1]
            for nm, fn, grid, logg in DIAL:
                out.append({"name": pre + nm.replace("{v}", an).replace("{t}", "t"), "fmt": pre + nm.replace("{v}", an), "grid": list(grid), "log": logg,
                            "make": (lambda af, fn, mf: lambda t: (lambda x: mf(x) * fn(af(x), t)))(af, fn, mf)})
            for nm, fn in ONE:
                out.append({"name": pre + nm.replace("{v}", an), "fmt": pre + nm.replace("{v}", an), "grid": [None], "log": False, "make": (lambda af, fn, mf: lambda t: (lambda x: mf(x) * fn(af(x))))(af, fn, mf)})
    return out


def build():
    ok = []; raw = raw_families(); nraw = 0
    for fi, fam in enumerate(raw):
        for t in fam["grid"]:
            nraw += 1; r = vet(fam["make"](t))
            if r is not None:
                ok.append((fi, fam["fmt"].replace("{t}", f"{t:g}") if t is not None else fam["name"], r[0], r[1], t))
    R = np.array([o[3] for o in ok]); G = np.abs(R @ R.T); keep = []
    for i in range(len(ok)):
        if not keep or G[i, keep].max() <= 0.9999:
            keep.append(i)
    fams = {}
    for i in keep:
        fams.setdefault(ok[i][0], []).append((ok[i][1], ok[i][2], ok[i][4]))
    return [dict(raw[fi], members=mem) for fi, mem in fams.items()], nraw


def fine_all(fam, between=3):
    """the members of a dial family on a finer grid of the dial: (dial, name, scaled term)"""
    g = fam["grid"]
    if len(g) < 2:
        return [(m[2], m[0], m[1]) for m in fam["members"]]
    ts = []
    for a, b in zip(g[:-1], g[1:]):
        ts += list(np.exp(np.linspace(math.log(a), math.log(b), between + 2)[:-1]) if fam["log"] else np.linspace(a, b, between + 2)[:-1])
    out = []
    for t in ts + [g[-1]]:
        r = vet(fam["make"](float(t)))
        if r is not None:
            out.append((float(t), fam["fmt"].replace("{t}", f"{t:.3g}"), r[0]))
    return out


def fine(fam):
    return [(n, g) for _, n, g in fine_all(fam)]


def fine_thetas(fam):
    return [t for t, _, _ in fine_all(fam)]


class Tool:
    def __init__(self, fams, sig, invent=True, null=False, dials=True, tune=True, given=None, big=0, seed=0, every=100, window=400, maxterms=8, B=8, short=12, alpha=0.01, tests=24, keep=8):
        self.lib = [f for _, f in LIB]; self.fams = fams; self.tune = tune
        self.cols = [m[1] for f in self.fams for m in f["members"]]; self.fid = np.concatenate([np.full(len(f["members"]), i) for i, f in enumerate(self.fams)])
        self.sig, self.invent, self.null = sig, invent, null; self.rng = np.random.default_rng(seed)
        self.every, self.window, self.maxterms, self.B, self.short, self.keep = every, window, maxterms, B, short, keep
        self.dials = dials; self.T = math.log((len(self.fams) + sum(len(f['members']) >= 2 for f in self.fams)) * tests / alpha); self.nsearch = 0
        self.terms = [{'fam': -1, 'kind': k, 'name': nm, 'members': list(mem), 'prior': np.ones(len(mem))} for k, nm, mem in (given or [])]; self.big = big
        if big:
            self.terms = [{'fam': -1, 'kind': 'big', 'name': 'own best candidates', 'members': [None] * big, 'prior': np.ones(big)}]
        self.cls = np.ones(2 + len(self.terms)); self.size = np.ones(4); self.seen = 0; self.mem = []; self.log = []

    def classes(self, Xtr, y, Xte=None):
        n, N, _ = Xtr.shape; sig = self.sig; F = design(self.lib, Xtr); Fe = design(self.lib, Xte) if Xte is not None else None; comps = []
        for k in range(4):
            A = designs(F, SIZES[k]); Ae = designs(Fe, SIZES[k]) if Fe is not None else None; pv = np.array([TAU0 ** 2] + [TAU ** 2] * k); m = len(SIZES[k])
            q, ld, _, mu, v = lin(A, pv, y, sig, Ae); comps.append((np.full(m, 0), np.full(m, -1), np.full(m, k), np.full(m, m), q, ld, mu, v))
        q, ld, mu, v = gp(Xtr, F, y, sig, Xte, Fe); m = len(GPH); comps.append((np.full(m, 1), np.full(m, -1), np.full(m, -1), np.full(m, m), q, ld, mu, v))
        for j, t in enumerate(self.terms):
            for a, mg in enumerate(t["members"]):
                h, he = self._virt[a] if t["kind"] == "big" else (mg[1](Xtr), mg[1](Xte) if Xte is not None else None)
                for k in range(3):
                    A = designs(F, SIZES[k], h); Ae = designs(Fe, SIZES[k], he) if Fe is not None else None; pv = np.array([TAU0 ** 2] + [TAU ** 2] * (k + 1)); m = len(SIZES[k])
                    q, ld, _, mu, v = lin(A, pv, y, sig, Ae); comps.append((np.full(m, 2 + j), np.full(m, a), np.full(m, k + 1), np.full(m, m), q, ld, mu, v))
        cid, mid, sz, cnt = (np.concatenate([c[i] for c in comps]) for i in range(4)); q = np.concatenate([c[4] for c in comps], 1); ld = np.concatenate([c[5] for c in comps], 1)
        o = {"cid": cid, "mid": mid, "sz": sz, "cnt": cnt, "lmk": LW - 0.5 * (q[..., None] / KAP + ld[..., None] + N * np.log(KAP) + N * np.log(2 * np.pi))}
        if self.big:
            o["lmk"][:, cid == 2] += self._off[:, None, None]
        o["lm"] = lse(o["lmk"], -1)
        if Xte is not None:
            o["mu"] = np.concatenate([c[6] for c in comps], 1); o["v"] = np.concatenate([c[7] for c in comps], 1)
        return o

    def lprior(self, o):
        cid, mid, sz = o["cid"], o["mid"], o["sz"]; lp = np.log(self.cls / self.cls.sum())[cid] - np.log(o["cnt"]); lsz = np.log(self.size / self.size.sum()); ls1 = np.log(self.size[1:] / self.size[1:].sum())
        lp = lp + np.where(cid == 0, lsz[np.maximum(sz, 0)], 0.0) + np.where(cid >= 2, ls1[np.maximum(sz - 1, 0)], 0.0)
        for j, t in enumerate(self.terms):
            sel = cid == 2 + j; lp[sel] += np.log(t["prior"] / t["prior"].sum())[mid[sel]]
        return lp

    def counts(self, o, wm):
        return (np.array([wm[:, o["cid"] == c].sum() for c in range(2 + len(self.terms))]), np.array([wm[:, o["sz"] == k].sum() for k in range(4)]),
                [np.array([wm[:, (o["cid"] == 2 + j) & (o["mid"] == a)].sum() for a in range(len(t["prior"]))]) for j, t in enumerate(self.terms)])

    def predict(self, Xtr, y, Xte, yte):
        n = len(Xtr)
        if self.big:  # every candidate weighed by this system alone; the class is carried by its own best few
            with np.errstate(all="ignore"):
                H = design(self.cols, Xtr)
            cm = lse(self.numer(Xtr, y, H) + np.log(self.size[1:] / self.size[1:].sum())[:, None, None], 0); idx = np.argsort(-cm, 1)[:, :self.big]
            self._off = lse(cm, 1) - math.log(cm.shape[1]) - lse(np.take_along_axis(cm, idx, 1), 1) + math.log(self.big)
            self._virt = [(np.stack([H[i, :, idx[i, r]] for i in range(n)]), np.stack([self.cols[idx[i, r]](Xte[i]) for i in range(n)])) for r in range(self.big)]
        o = self.classes(Xtr, y, Xte); lw = self.lprior(o)[None, :, None] + o["lmk"]; tot = lse(lse(lw, -1), -1); w = np.exp(lw - tot[:, None, None])
        wm = w.sum(-1); mean = np.einsum("nm,nmt->nt", wm, o["mu"]); wk = np.einsum("nmk,k->nm", w, KAP)
        var = np.einsum("nm,nmt->nt", wk, o["v"]) + np.einsum("nm,nmt->nt", wm, o["mu"] ** 2) - mean ** 2; lp = np.full(yte.shape, -np.inf)
        with np.errstate(divide="ignore"):
            lgw = np.log(w)
        for kk in range(len(KAP)):
            vk = o["v"] * KAP[kk]; lp = np.logaddexp(lp, lse(lgw[:, :, kk, None] - 0.5 * np.log(2 * np.pi * vk) - 0.5 * (yte[:, None] - o["mu"]) ** 2 / vk, 1))
        c, s, mp = self.counts(o, wm); self.cls += c; self.size += s; self.seen += n; self.mem.append((Xtr, y))
        for t, a in zip(self.terms, mp):
            t["prior"] = t["prior"] + a if t["kind"] != "big" else t["prior"]
        return mean, np.sqrt(var), lp, np.stack([wm[:, o["cid"] == cc].sum(1) for cc in range(2 + len(self.terms))], 1)

    def refit(self, o, iters=50):
        scale = self.seen / o["lm"].shape[0]
        for it in range(iters + 1):
            lw = self.lprior(o)[None] + o["lm"]; tot = lse(lw, 1)
            if it < iters:
                c, s, mp = self.counts(o, np.exp(lw - tot[:, None])); self.cls, self.size = 1 + c * scale, 1 + s * scale
                for t, a in zip(self.terms, mp):
                    t["prior"] = 1.0 / len(a) + a * scale
        return tot

    def numer(self, X, y, H):
        n, N, K = H.shape; F = design(self.lib, X); num = np.full((3, n, K), -np.inf)
        for k in range(3):
            A = designs(F, SIZES[k]); pv = np.array([TAU0 ** 2] + [TAU ** 2] * k); q, ld, Ci, _, _ = lin(A, pv, y, self.sig)
            for b in range(len(SIZES[k])):
                G = np.einsum("nij,njk->nik", Ci[:, b], H); s = (H * G).sum(1); t = np.einsum("ni,nik->nk", y, G)
                num[k] = np.logaddexp(num[k], -math.log(len(SIZES[k])) + mixk(q[:, b, None] - TAU ** 2 * t ** 2 / (1 + TAU ** 2 * s), ld[:, b, None] + np.log1p(TAU ** 2 * s), N))
        return num

    @staticmethod
    def pooled(lbf):
        a = np.logaddexp(np.log1p(-PG[:-1])[:, None, None], np.log(PG[:-1])[:, None, None] + lbf[None]).sum(1)
        return lse(np.concatenate([a, lbf.sum(0)[None]], 0), 0) - math.log(len(PG))

    def shuffled(self, H):
        return np.take_along_axis(H, np.argsort(self.rng.random(H.shape[:2]), 1)[:, :, None], 1)

    def colev(self, num, den):
        ls1 = np.log(self.size[1:] / self.size[1:].sum()); col = lse(num + ls1[:, None, None], 0) - den[:, None]
        return self.pooled(col), col

    def polish(self, fam, ts, best, X, y, den, iters=12):
        """golden section for the dial between the neighbours of the best local value"""
        f = (lambda u: math.log(u)) if fam["log"] else (lambda u: u); fi = (lambda v: math.exp(v)) if fam["log"] else (lambda v: v)
        lo, hi = f(ts[max(best - 1, 0)]), f(ts[min(best + 1, len(ts) - 1)]); gr = (math.sqrt(5) - 1) / 2
        def ev(v):
            r = vet(fam["make"](fi(v)))
            return -np.inf if r is None else float(self.colev(self.numer(X, y, r[0](X)[:, :, None]), den)[0][0])
        c, d = hi - gr * (hi - lo), lo + gr * (hi - lo); ec, ed = ev(c), ev(d)
        for _ in range(iters):
            if ec > ed:
                hi, d, ed = d, c, ec; c = hi - gr * (hi - lo); ec = ev(c)
            else:
                lo, c, ec = c, d, ed; d = lo + gr * (hi - lo); ed = ev(d)
        return fi(c if ec > ed else d), max(ec, ed)

    def search(self):
        if not self.invent or len(self.terms) >= self.maxterms:
            return
        self.nsearch += 1; X = np.concatenate([m[0] for m in self.mem])[-self.window:]; y = np.concatenate([m[1] for m in self.mem])[-self.window:]; t0 = time.time()
        with np.errstate(all="ignore"):
            H = design(self.cols, X)
        if self.null:
            H = self.rng.permuted(H, axis=1)
        num = self.numer(X, y, H); o = self.classes(X, y); den = lse(self.lprior(o)[None] + o["lm"], 1); rec = {"at": self.seen, "adopted": [], "best": None}; cache = {}
        nmem = np.array([len(f["members"]) for f in self.fams]); F = len(self.fams)
        def both(n_):  # the two hypotheses on one set of members: one member for the whole fleet (averaged over the members), or a member for each system
            p_, c_ = self.colev(n_, den); term = float(lse(p_, 0) - math.log(len(p_)))
            each = float(self.pooled((lse(c_, 1) - math.log(c_.shape[1]))[:, None])[0]) if (len(p_) >= 2 and self.dials) else -np.inf
            return (term, "term", int(np.argmax(p_))) if term >= each else (each, "family", -1)
        for _ in range(4):
            pc, col = self.colev(num, den); score = np.array([pc[self.fid == f].max() for f in range(F)])
            if self.dials:
                dial = np.where(nmem >= 2)[0]; score[dial] = np.maximum(score[dial], self.pooled(np.stack([lse(col[:, self.fid == f], 1) - math.log(nmem[f]) for f in dial], 1)))
            score[[t["fam"] for t in self.terms if t["kind"] == "family"]] = -np.inf; top = [int(f) for f in np.argsort(-score)[:self.short]]; ef = {}; et = -np.inf
            for f in top:
                if f not in cache:
                    fam = self.fams[f]; mem = fine(fam) if (self.tune and len(fam["grid"]) > 1) else [(m[0], m[1]) for m in fam["members"]]
                    ths = fine_thetas(fam) if (self.tune and len(fam["grid"]) > 1) else None
                    with np.errstate(all="ignore"):
                        Hf = design([g for _, g in mem], X)
                    if self.null:
                        Hf = self.shuffled(Hf)
                    cache[f] = (mem, ths, self.numer(X, y, Hf), [self.numer(X, y, self.shuffled(Hf)) for _ in range(self.B)])
                mem, ths, nf, tw = cache[f]; ef[f] = both(nf); et = max(et, max(both(t_)[0] for t_ in tw))
            best = max(top, key=lambda f: ef[f][0]); ev, kind, b = ef[best]; fam = self.fams[best]; mem, ths, nf, tw = cache[best]
            if rec["best"] is None:
                rec["best"] = (kind, fam["name"], round(ev, 1), round(et, 1))
            if not (ev >= self.T and ev - et >= self.T):
                break
            if kind == "term":
                members = [mem[b]]
                if ths is not None and len(ths) > 1 and not self.null:
                    u, e1 = self.polish(fam, ths, b, X, y, den); r = vet(fam["make"](u))
                    if r is not None and e1 >= float(self.colev(nf, den)[0][b]):
                        members = [(fam["fmt"].replace("{t}", f"{u:.4g}"), r[0])]
            else:
                members = list(mem)
            self.terms.append({"fam": best, "kind": kind, "name": fam["name"], "members": members, "prior": np.ones(len(members))}); self.cls = np.append(self.cls, 1.0)
            t = self.terms[-1]; o = self.classes(X, y); den = self.refit(o)
            if len(t["members"]) > self.keep:
                top_m = np.sort(np.argsort(-t["prior"])[:self.keep]); t["members"] = [t["members"][a] for a in top_m]; t["prior"] = np.ones(self.keep); o = self.classes(X, y); den = self.refit(o)
            mp = t["prior"] / t["prior"].sum()
            rec["adopted"].append((kind, t["name"], round(ev, 1), round(et, 1), "share %.3f" % (self.cls[-1] / self.cls.sum()), {t["members"][a][0]: round(float(mp[a]), 2) for a in np.argsort(-mp)[:3]}))
            if len(self.terms) >= self.maxterms:
                break
        rec["sec"] = round(time.time() - t0, 1); self.log.append(rec)


def scaled(f):
    v = f(REF); m, s = v.mean(), v.std()
    return lambda x: (f(x) - m) / s


def make_stream(kinds, n, N, M, sig, rng, mode):
    """kinds: (name, maker or None, sizes); maker(rng) -> raw term of one system. mode: 'shared' (every system measured in the same window) or 'spread'."""
    libf = [f for _, f in LIB]; kind = rng.integers(0, len(kinds), n); lo = np.full((n, 1, 3), BOX[0]) if mode == "shared" else rng.uniform(BOX[0], BOX[1] - WIDTH, (n, 1, 3))
    Xtr = lo + WIDTH * rng.random((n, N, 3)); Xin = lo + WIDTH * rng.random((n, M, 3)); u = BOX[0] + (BOX[1] - BOX[0] - WIDTH) * rng.random((n, M, 3)); Xout = np.where(u < lo, u, u + WIDTH)
    ytr = np.zeros((n, N)); yin = np.zeros((n, M)); yout = np.zeros((n, M)); feats = []
    for i in range(n):
        nm, maker, sizes = kinds[kind[i]]; k = int(rng.choice(sizes)); js = rng.choice(9, k, replace=False); c0 = rng.uniform(-1, 1); cs = rng.uniform(0.5, 2, k + 1) * rng.choice([-1, 1], k + 1)
        raw = maker(rng) if maker is not None else None; term = scaled(raw) if raw is not None else None
        def f(X):
            v = c0 + sum(cs[a] * libf[j](X) for a, j in enumerate(js))
            return v + cs[-1] * term(X) if term is not None else v
        ytr[i], yin[i], yout[i] = f(Xtr[i]), f(Xin[i]), f(Xout[i]); feats.append((tuple(js), term, raw))
    return {"kind": kind, "Xtr": Xtr, "ytr": ytr + sig * rng.standard_normal((n, N)), "Xin": Xin, "yin": yin, "Xout": Xout, "yout": yout, "feats": feats,
            "nin": yin + sig * rng.standard_normal((n, M)), "nout": yout + sig * rng.standard_normal((n, M)), "names": [k[0] for k in kinds]}


def oracle(st, sig):
    libf = [f for _, f in LIB]; n, M = st["yin"].shape; mu = np.zeros((n, 2 * M))
    for i in range(n):
        js, term, _ = st["feats"][i]; fs = [libf[j] for j in js] + ([term] if term is not None else [])
        A = np.concatenate([np.ones((1, 1, st["Xtr"].shape[1], 1))] + [f(st["Xtr"][i])[None, None, :, None] for f in fs], -1); Xe = np.concatenate([st["Xin"][i], st["Xout"][i]])
        Ae = np.concatenate([np.ones((1, 1, 2 * M, 1))] + [f(Xe)[None, None, :, None] for f in fs], -1); pv = np.array([TAU0 ** 2] + [TAU ** 2] * len(fs))
        mu[i] = lin(A, pv, st["ytr"][i][None], sig, Ae)[3][0, 0]
    return mu


def run(tool, st, block=20):
    """read a stream in order: predict each block of systems at its test points, learn from its training points, search when due.
    Returns the predictive mean and log density at the test points (inside the window first, then outside), the weight on adopted classes
    and the class with the most weight, for every system."""
    n, M = st["yin"].shape; mu = np.zeros((n, 2 * M)); lp = np.zeros((n, 2 * M)); wad = np.zeros(n); top = np.zeros(n, int)
    for a in range(0, n, block):
        s = slice(a, a + block); mu[s], _, lp[s], resp = tool.predict(st["Xtr"][s], st["ytr"][s], np.concatenate([st["Xin"][s], st["Xout"][s]], 1), np.concatenate([st["nin"][s], st["nout"][s]], 1))
        wad[s] = resp[:, 2:].sum(1); top[s] = np.argmax(resp, 1)
        if tool.seen % tool.every == 0:
            tool.search()
    return mu, lp, wad, top


def rightness(tool, raw):
    """how much of a true term (once the library is taken out) the best adopted member explains: on the whole box, and on the shared window alone"""
    def rem(v, Q, sel):
        z = v[sel]; z = (z - z.mean()) / z.std(); r = z - Q @ (Q.T @ z); return r / np.linalg.norm(r)
    v = raw(REF); a, b = rem(v, _Q, slice(None)), rem(v, _QL, INLAB); best = (0.0, 0.0, "-")
    for t in (tool.terms if hasattr(tool, "terms") else tool):
        for nm, g in t["members"]:
            w = g(REF); c = (float(a @ rem(w, _Q, slice(None))) ** 2, float(b @ rem(w, _QL, INLAB)) ** 2, nm); best = max(best, c)
    return best

