"""ARC-16: a tool that learns the shape of a law from a fleet of systems.

The tool of the previous experiment in this series (`../arc15/tool15.py`) explains each system by a sparse quadratic
model, a smooth fallback, and terms it has adopted. It adopted terms from a menu of formulas. Here it has a second way
to grow, which needs no menu:

LEARN. A hypothesis names an argument u(x) and, optionally, a multiplier: m(x) * f(u(x)). The function f is not chosen;
  it is learned as a piecewise-linear curve on knots, by EM over the systems the tool cannot yet explain. Each system
  keeps its own intercept, up to two library features (which ones is summed over) and its own coefficient on the
  learned term. Arguments: every direction with entries -1, 0, 1 in the inputs (x1, x1+x2, x1-x2+x3, ...) and in their
  logarithms (x1*x2, x1/x2, x1*x2/x3, ...): 23. Multipliers: none, x1, x2, x3. That makes 89 hypotheses.
  Every `every` systems each hypothesis gets a curve learned in a few steps on half of the recent systems and weighed on
  the other half, both ways; the best few are learned in full with every system weighed by a curve learned without it
  (cross-fitted evidence, pooled over the fleet as in tool15). A hypothesis is adopted when that evidence reaches the
  threshold of tool15 and exceeds by the threshold the same quantity for a twin whose rows are shuffled within each
  system. A curve that is held goes on learning at every later search and is dropped when its cross-fitted evidence,
  given the other terms, falls below the threshold. A curve is kept at unit spread over the training points it is
  learned from, and the term is the curve exactly as it was weighed.

NAME. At every search each held curve is compared with every formula of tool15's menu on the range of the argument the
  fleet's data cover; the dial of each family near the curve is tuned to the curve, the best are weighed on the fleet,
  and the best three have their dials tuned again on the fleet's evidence (each formula at the curve's own scale). A
  formula that the fleet supports nearly as well as the curve (within the threshold) is taken: the term is then the curve
  where the fleet has seen the argument, and the formula beyond that range. The curve itself is always kept and the choice
  is made afresh at every search. Naming changes nothing else: the shares of the mixture are not estimated again for it.

Control: LNULL, the same search with the rows of every system shuffled against its responses.

Nothing here is trained by gradient descent and nothing is read from outside this folder and `../arc15`."""
import itertools
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc15"))
import tool15 as T  # noqa: E402

TAU2 = T.TAU ** 2


def _args():
    out = []
    for d in itertools.product((1, 0, -1), repeat=3):
        nz = [j for j in range(3) if d[j]]
        if not nz or d[nz[0]] < 0:
            continue
        lin = "".join(("+" if d[j] > 0 else "-") + f"x{j + 1}" for j in nz).lstrip("+"); out.append((lin if len(nz) == 1 else f"({lin})", (lambda d: lambda x: x @ np.array(d, float))(d)))
        if len(nz) > 1:
            log = "".join(("*" if d[j] > 0 else "/") + f"x{j + 1}" for j in nz).lstrip("*"); out.append((f"({log})", (lambda d: lambda x: np.log(x) @ np.array(d, float))(d)))
    return out


ARGS = _args(); MULT = [("1", None)] + list(T.V)
HYPS = [(a, m) for a in range(len(ARGS)) for m in range(len(MULT)) if not (m and ARGS[a][0] == MULT[m][0])]


def hat(u, knots):
    """piecewise-linear basis on knots, constant outside them: (..., K)"""
    u = np.clip(u, knots[0], knots[-1]); j = np.clip(np.searchsorted(knots, u, side="right") - 1, 0, len(knots) - 2)
    w = (u - knots[j]) / (knots[j + 1] - knots[j]); out = np.zeros(u.shape + (len(knots),))
    np.put_along_axis(out, j[..., None], (1 - w)[..., None], -1); np.put_along_axis(out, (j + 1)[..., None], w[..., None], -1)
    return out


def basis(h, K):
    (an, af), (mn, mf) = ARGS[h[0]], MULT[h[1]]; knots = np.unique(np.quantile(af(T.REF), np.linspace(0, 1, K)))
    def Bf(X):
        Bx = hat(af(X), knots)
        return Bx if mf is None else Bx * mf(X)[..., None]
    D = np.diff(np.eye(len(knots)), 2, axis=0)
    return {"Bf": Bf, "knots": knots, "Bref": Bf(T.REF), "unity": mf is None, "name": ("" if mf is None else mn + "*") + "f" + (an if an.startswith("(") else f"({an})"), "af": af, "Om": D.T @ D + 1e-6 * np.eye(len(knots))}


def clean(a, bs, Bx):
    """a curve is known up to scale (and, without a multiplier, up to a constant): unit spread over the training points it
    is learned from. (Not over the box: where the fleet has no data a curve is only the penalty's straight continuation,
    and that part must not set the scale the coefficients' prior is read against.)"""
    v = Bx @ a
    if bs["unity"]:
        a = a - v.mean()
    return a / max(v.std(), 1e-12)


def prep(tool, X, y):
    """every system under every sparse model of at most two library features"""
    n, N, _ = X.shape; F = T.design(tool.lib, X); ls1 = np.log(tool.size[1:] / tool.size[1:].sum()); Ci, ay, q, ld, lpm = [], [], [], [], []
    for k in range(3):
        A = T.designs(F, T.SIZES[k]); pv = np.array([T.TAU0 ** 2] + [T.TAU ** 2] * k); C = (A * pv) @ A.transpose(0, 1, 3, 2) + tool.sig ** 2 * np.eye(N)
        ci, a, q_, ld_ = T.stats(C, y); Ci.append(ci); ay.append(a); q.append(q_); ld.append(ld_); lpm.append(np.full(len(T.SIZES[k]), ls1[k] - math.log(len(T.SIZES[k]))))
    pre = {"Ci": np.concatenate(Ci, 1), "ay": np.concatenate(ay, 1), "q": np.concatenate(q, 1), "ld": np.concatenate(ld, 1), "lpm": np.concatenate(lpm), "N": N}
    lm0 = T.mixk(pre["q"], pre["ld"], N) + pre["lpm"]; rho = np.exp(lm0 - T.lse(lm0, 1)[:, None])  # the models' weights before any new term
    pre["Cb"] = np.einsum("nm,nmij->nij", rho, pre["Ci"]); pre["Yb"] = np.einsum("nm,nmi,nmj->nij", rho, pre["ay"], pre["ay"])
    return pre


def take(pre, sel):
    return {k: (v[sel] if k in ("Ci", "ay", "q", "ld", "Cb", "Yb") else v) for k, v in pre.items()}


def weigh(tool, pre, den, h):
    """for one term with values h at the training points: pooled evidence, each system's log evidence ratio, and the pieces EM needs"""
    G = np.einsum("nmij,nj->nmi", pre["Ci"], h); s = np.einsum("nmi,ni->nm", G, h); t = np.einsum("nmi,ni->nm", pre["ay"], h)
    lm = T.mixk(pre["q"] - TAU2 * t ** 2 / (1 + TAU2 * s), pre["ld"] + np.log1p(TAU2 * s), pre["N"]) + pre["lpm"]; col = T.lse(lm, 1) - den
    return float(tool.pooled(col[:, None])[0]), col, lm, s, t


def spectral(pre, om, Bx, bs, lam, k=3):
    """starting curves without iteration: the directions in which the systems' data, with their sparse models taken out,
    carry more energy than noise alone would (om: how far each system is from explained already)"""
    Ms = np.einsum("n,nik,nil->kl", om, Bx, pre["Cb"] @ Bx); My = np.einsum("n,nik,nil->kl", om, Bx, pre["Yb"] @ Bx)
    R = Ms + lam * bs["Om"] + 1e-9 * np.trace(Ms) / len(Ms) * np.eye(len(Ms)); Li = np.linalg.inv(np.linalg.cholesky(R)); w, v = np.linalg.eigh(Li @ (My - Ms) @ Li.T)
    return [Li.T @ v[:, -1 - j] for j in range(k)]


def em(tool, pre, den, Bx, bs, a0, iters, lam, raw=False):
    """returns the knot values of the learned curve and the pooled evidence after the last step"""
    a = a0 if raw else clean(a0, bs, Bx); lpg = np.log(T.PG)
    with np.errstate(divide="ignore"):
        l1pg = np.log1p(-T.PG)
    for it in range(iters):
        ev, col, lm, s, t = weigh(tool, pre, den, Bx @ a)
        j = int(np.argmax(np.logaddexp(l1pg[:, None], lpg[:, None] + col[None]).sum(1))); r = np.exp(lpg[j] + col - np.logaddexp(l1pg[j], lpg[j] + col))
        c = TAU2 * t / (1 + TAU2 * s); v = TAU2 / (1 + TAU2 * s); rho = np.exp(lm - T.lse(lm, 1)[:, None]); w = r[:, None] * rho
        Cbar = np.einsum("nm,nmij->nij", w * (c ** 2 + v), pre["Ci"]); Mx = np.einsum("nik,nil->kl", Bx, Cbar @ Bx) + lam * bs["Om"]
        gv = np.einsum("nik,ni->k", Bx, np.einsum("nm,nmi->ni", w * c, pre["ay"])); a = clean(np.linalg.solve(Mx, gv), bs, Bx)
    return a, weigh(tool, pre, den, Bx @ a)[0]


def fit(tool, pre, den, om, Bx, bs, lam, quick, iters, nstart=3, extra=()):  # extra: curves to start from as they are
    """the best of a few starts after a few steps, taken to the end"""
    first = [em(tool, pre, den, Bx, bs, a0, quick, lam) for a0 in spectral(pre, om, Bx, bs, lam, nstart)] + [em(tool, pre, den, Bx, bs, a0, quick, lam, raw=True) for a0 in extra]
    a, ev = max(first, key=lambda r: r[1])
    return em(tool, pre, den, Bx, bs, a, iters - quick, lam, raw=True) if iters > quick else (a, ev)


def crossfit(tool, pre, den, om, Bx, bs, lam, quick, iters, folds, nstart=3, extra=()):
    """every system weighed with a curve learned without it; one pooled evidence over all of them"""
    n = len(den); col = np.zeros(n)
    for k in range(folds):
        te = np.arange(n) % folds == k; tr = ~te; a, _ = fit(tool, take(pre, tr), den[tr], om[tr], Bx[tr], bs, lam, quick, iters, nstart, extra)
        col[te] = weigh(tool, take(pre, te), den[te], Bx[te] @ a)[1]
    return float(tool.pooled(col[:, None])[0])


class Tool16(T.Tool):
    """tool15's tool with a second way to grow: a term whose shape is learned. learn: on or off; recognise: name the curves;
    lnull: the control (each system's rows shuffled against its responses)"""

    def __init__(self, fams, sig, learn=True, lnull=False, recognise=False, K=24, lam=3.0, folds=4, lshort=8, quick=6, iters=30, lrounds=4, rshort=12, **kw):
        super().__init__(fams, sig, **kw); self.learn, self.lnull, self.K, self.lam, self.folds, self.lshort, self.quick, self.iters, self.lrounds = learn, lnull, K, lam, folds, lshort, quick, iters, lrounds
        self.bases = {}; self.llog = []; self.recognise, self.rshort = recognise, rshort; self._refH = None

    def recognise_curve(self, raw, bs, X, y, pre, den):
        """name the learned curve. Every member of every family of the menu, on the finer grid of its dial, is compared with the curve
        where the fleet's data determined it (no noise in that comparison); the dial of each of the best families is then tuned to the
        curve, those formulas are weighed by the fleet's evidence, and the dial of the best is tuned once more on that evidence."""
        R = T.REF[:1500]
        if self._refH is None:
            self._fine = [T.fine_all(fam) if len(fam["grid"]) > 1 else [(None, fam["members"][0][0], fam["members"][0][1])] for fam in self.fams]
            self._ffid = np.concatenate([np.full(len(m), i) for i, m in enumerate(self._fine)]); self._fpos = np.concatenate([np.arange(len(m)) for m in self._fine])
            with np.errstate(all="ignore"):
                H = T.design([fn for m in self._fine for _, _, fn in m], R).astype(np.float32)
            self._refH = np.where(np.isfinite(H), H, 0.0); self._refL = np.concatenate([np.ones((len(R), 1)), T.design(self.lib, R)], 1)
        u = bs["af"](X).ravel(); lo, hi = np.quantile(u, [0.005, 0.995]); ur = bs["af"](R); cov = (ur >= lo) & (ur <= hi)
        if cov.sum() < 150:
            return None
        Q = np.linalg.qr(self._refL[cov])[0]
        def out(v):
            v = v - Q @ (Q.T @ v); nv = np.linalg.norm(v, axis=0); return v / np.where(nv > 1e-6, nv, np.inf)
        g = out(raw(R[cov])); agr = (out(self._refH[cov].astype(float)).T @ g) ** 2; Rc = R[cov]; tuned, cands = [], []
        def score(fn):
            with np.errstate(all="ignore"):
                v = fn(Rc)
            return float((out(v) @ g) ** 2) if np.all(np.isfinite(v)) and v.std() > 1e-9 else -1.0
        floor = max(0.8, float(np.sort(agr)[-min(len(agr), 1500)]))
        for f in np.unique(self._ffid[agr >= floor]):  # every family with a member near the curve: its dial tuned to the curve before families are compared
            fam = self.fams[int(f)]; fine = self._fine[int(f)]; af_ = agr[self._ffid == f]
            if len(fine) < 2:
                tuned.append((float(af_[0]), int(f), None)); continue
            ts = [t for t, _, _ in fine]; fwd = (lambda t: math.log(t)) if fam["log"] else (lambda t: t); inv = (lambda v: math.exp(v)) if fam["log"] else (lambda v: v); starts = []
            for b in np.argsort(-af_):  # up to three separate peaks of the dial
                if af_[b] >= floor and all(abs(int(b) - b0) > 2 for b0 in starts):
                    starts.append(int(b))
                if len(starts) >= 3:
                    break
            best = (-1.0, None)
            for b in starts:
                v, e = gmax(lambda v: score(fam["make"](inv(v))), fwd(ts[max(b - 1, 0)]), fwd(ts[min(b + 1, len(ts) - 1)]), 12)
                if af_[b] > e:
                    v, e = fwd(ts[b]), float(af_[b])
                if e > best[0]:
                    best = (e, (fwd, inv, v, abs(fwd(ts[min(b + 1, len(ts) - 1)]) - fwd(ts[max(b - 1, 0)])) / 4))  # last entry: half a step of the finer grid
            tuned.append((best[0], int(f), best[1]))
        for e, f, dial in sorted(tuned, key=lambda r: -r[0])[:self.rshort]:
            fam = self.fams[f]
            if dial is None:
                cands.append((e, self._fine[f][0][1], self._fine[f][0][2], f, None)); continue
            r = T.vet(fam["make"](dial[1](dial[2])))
            if r is not None:
                cands.append((e, fam["fmt"].replace("{t}", f"{dial[1](dial[2]):.4g}"), r[0], f, dial))
        if not cands:
            return None
        def col(fn):  # a formula at the scale the curve is weighed at: unit spread over the training points
            v = fn(X); return v / max(float(v.std()), 1e-12)
        evs = [weigh(self, pre, den, col(fn))[0] for _, _, fn, _, _ in cands]
        for j in np.argsort(-np.array(evs))[:3]:  # the dials of the three best once more, now on the fleet's evidence and over a wide range (what the curve
            e0, name, fn, f, dial = cands[j]      # leaves open, the fleet's data may settle: a term carries its library part with it)
            if dial is None:
                continue
            fwd, inv, v0, step = dial; fam = self.fams[f]
            def at(v):
                r = T.vet(fam["make"](inv(v))); return -np.inf if r is None else weigh(self, pre, den, col(r[0]))[0]
            grid = v0 + step * np.arange(-9, 10); ge = [at(v) for v in grid]; b = int(np.argmax(ge)); v, e = gmax(at, grid[max(b - 1, 0)], grid[min(b + 1, len(grid) - 1)], 12)
            if ge[b] > e:
                v, e = grid[b], ge[b]
            if e > evs[j]:
                r = T.vet(fam["make"](inv(v))); cands[j] = (score(fam["make"](inv(v))), fam["fmt"].replace("{t}", f"{inv(v):.4g}"), r[0], f, dial); evs[j] = e
        j = int(np.argmax(evs)); agr_j, name, fn, f, dial = cands[j]; ev = evs[j]
        return {"agreement": round(agr_j, 4), "name": name, "fn": fn, "fam": f, "ev": ev, "covered": [float(lo), float(hi)],
                "top": sorted([(c[1], round(c[0], 4), round(e, 1)) for c, e in zip(cands, evs)], key=lambda r: -r[2])[:4]}

    def search(self):
        super().search()
        if self.learn:  # also when the tool holds as many terms as it may: held curves are still refined, dropped and named
            self.learn_search()

    def unexplained(self, o, j=None):
        """each system's weight on what is not an adopted term (leaving term j out of the count)"""
        lw = self.lprior(o)[None] + o["lm"]; w = np.exp(lw - T.lse(lw, 1)[:, None])
        return 1.0 - w[:, (o["cid"] >= 2) & (o["cid"] != (-1 if j is None else 2 + j))].sum(1)

    def without(self, o, j):
        """the mixture's marginal likelihood of each system with term j taken out"""
        lw = self.lprior(o)[None] + o["lm"]
        return T.lse(lw[:, o["cid"] != 2 + j], 1) - math.log(1 - self.cls[2 + j] / self.cls.sum())

    def set_curve(self, t, bs, a):
        raw = (lambda Bf, a: lambda x: Bf(x) @ a)(bs["Bf"], a); v = raw(T.REF)
        if not (np.all(np.isfinite(v)) and v.std() > 1e-9):
            return False
        z = v - v.mean(); r = z - T._Q @ (T._Q.T @ z)
        if np.linalg.norm(r) / np.linalg.norm(z) < 1e-3:  # nothing but the library
            return False
        t["learned"].update({"a": a, "raw": raw, "fn": raw})  # the term is the curve exactly as it was weighed
        if not t["learned"]["named"]:
            t["members"] = [(t["learned"]["curve"], raw)]; t["name"] = t["learned"]["curve"]
        return True

    def learn_search(self):
        X = np.concatenate([m[0] for m in self.mem])[-self.window:]; y = np.concatenate([m[1] for m in self.mem])[-self.window:]; t0 = time.time(); n = len(X)
        for h in HYPS:
            if h not in self.bases:
                self.bases[h] = basis(h, self.K)
        pre = prep(self, X, y); rec = {"at": self.seen, "adopted": [], "rounds": [], "refined": [], "dropped": [], "named": []}; self.nlearn = getattr(self, "nlearn", 0) + 1
        perm = np.argsort(self.rng.random(X.shape[:2]), 1); own = np.argsort(self.rng.random(X.shape[:2]), 1) if self.lnull else None
        def bx(h, twin=False):
            Bx = self.bases[h]["Bf"](X)
            if own is not None:
                Bx = np.take_along_axis(Bx, own[:, :, None], 1)
            return np.take_along_axis(Bx, perm[:, :, None], 1) if twin else Bx
        arg = (self.lam, self.quick, self.iters)
        # curves already held go on learning from the present window; one the fleet no longer supports is dropped
        for j in reversed(range(len(self.terms))):
            t = self.terms[j]
            if "learned" not in t:
                continue
            o = self.classes(X, y); dwo = self.without(o, j); omj = self.unexplained(o, j); bs = self.bases[t["learned"]["hyp"]]; Bx = bx(t["learned"]["hyp"]); e0 = weigh(self, pre, dwo, Bx @ t["learned"]["a"])[0]
            a1, e1 = fit(self, pre, dwo, omj, Bx, bs, *arg, extra=[t["learned"]["a"]])
            if e1 > e0 and self.set_curve(t, bs, a1):
                rec["refined"].append((t["learned"]["curve"], round(e0, 1), round(e1, 1)))
            cfj = crossfit(self, pre, dwo, omj, Bx, bs, *arg, self.folds); t["learned"]["cf"] = cfj  # the bar for staying is the bar for entering: every system weighed with a curve learned without it
            if cfj < self.T:
                rec["dropped"].append((t["name"], round(cfj, 1))); del self.terms[j]; self.cls = np.delete(self.cls, 2 + j)
        o = self.classes(X, y)
        if rec["refined"] or rec["dropped"]:
            den = self.refit(o); pre = prep(self, X, y)  # the shares have moved: the sparse models' weights are taken afresh on both sides of every ratio
        else:
            den = T.lse(self.lprior(o)[None] + o["lm"], 1)
        for rnd in range(self.lrounds):
            if len(self.terms) >= self.maxterms:
                break
            om = self.unexplained(o); q1 = {}
            for h in HYPS:  # every hypothesis: a curve learned in a few steps on half of the systems and weighed on the other half, both ways
                q1[h] = crossfit(self, pre, den, om, bx(h), self.bases[h], self.lam, self.quick, self.quick, 2, nstart=1)
            order = sorted(HYPS, key=lambda h: -q1[h]); short = order[:self.lshort]; r = {"screen": [(self.bases[h]["name"], round(q1[h], 1)) for h in order[:10]]}
            cf = {h: crossfit(self, pre, den, om, bx(h), self.bases[h], *arg, self.folds) for h in short}; best = max(short, key=lambda h: cf[h])
            tw = max(crossfit(self, pre, den, om, bx(h, True), self.bases[h], *arg, self.folds) for h in sorted(short, key=lambda h: -cf[h])[:3]) if cf[best] >= self.T else float("nan")
            r.update({"crossfitted": [(self.bases[h]["name"], round(cf[h], 1)) for h in sorted(short, key=lambda h: -cf[h])], "twin": None if tw != tw else round(tw, 1), "sec": round(time.time() - t0, 1)}); rec["rounds"].append(r)
            if not (cf[best] >= self.T and cf[best] - tw >= self.T):
                break
            bs = self.bases[best]; a, ev = fit(self, pre, den, om, bx(best), bs, *arg); self.ncurve = getattr(self, "ncurve", 0) + 1
            t = {"fam": -1, "kind": "term", "prior": np.ones(1), "learned": {"hyp": best, "curve": bs["name"].replace("f(", f"f{self.ncurve}("), "named": False, "at": self.seen}}
            if not self.set_curve(t, bs, a):
                break
            self.terms.append(t); self.cls = np.append(self.cls, 1.0); o = self.classes(X, y); den = self.refit(o); pre = prep(self, X, y)
            rec["adopted"].append((t["name"], round(cf[best], 1), round(tw, 1), round(ev, 1), "share %.3f" % (self.cls[-1] / self.cls.sum())))
        if self.recognise and own is None:  # name the curves: at every search each curve is compared afresh with the menu; a formula the fleet supports as well as the curve stands in for it (and says something outside the range the curve was learned on)
            moved = bool(rec["refined"] or rec["dropped"] or rec["adopted"])
            for j, t in enumerate(self.terms):
                if "learned" not in t:
                    continue
                o = self.classes(X, y); dwo = self.without(o, j); h = t["learned"]["hyp"]; bs = self.bases[h]
                cfj = t["learned"]["cf"] if (not moved and "cf" in t["learned"]) else crossfit(self, pre, dwo, self.unexplained(o, j), bx(h), bs, *arg, self.folds)
                t["learned"]["cf"] = cfj; nm = self.recognise_curve(t["learned"]["raw"], bs, X, y, pre, dwo)
                take_formula = nm is not None and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T  # the curve must beat the formula by the same margin a new term needs
                if nm is not None:
                    rec["named"].append({"curve": t["learned"]["curve"], "crossfitted": round(cfj, 1), "formula": nm["name"], "formula evidence": round(nm["ev"], 1), "agreement": nm["agreement"], "covered": [round(c, 3) for c in nm["covered"]], "top": nm["top"], "taken": bool(take_formula)})
                if take_formula:  # the curve where the fleet has seen the argument; beyond that range, the formula (fitted to the curve, with the library, on the range seen)
                    Rr = T.REF[:1500]; ur = bs["af"](Rr); cv = (ur >= nm["covered"][0]) & (ur <= nm["covered"][1]); cfn, ffn, af_, (lo_, hi_) = t["learned"]["fn"], nm["fn"], bs["af"], nm["covered"]
                    A = np.concatenate([np.ones((int(cv.sum()), 1)), T.design(self.lib, Rr[cv]), ffn(Rr[cv])[:, None]], 1); coef = np.linalg.lstsq(A, cfn(Rr[cv]), rcond=None)[0]; lib = self.lib
                    def hyb(x, cfn=cfn, ffn=ffn, af_=af_, lo_=lo_, hi_=hi_, coef=coef, lib=lib):
                        u = af_(x); beyond = coef[0] + T.design(lib, x) @ coef[1:-1] + coef[-1] * ffn(x)
                        return np.where((u >= lo_) & (u <= hi_), cfn(x), beyond)
                    t["members"] = [(t["learned"]["curve"] + " ~ " + nm["name"], hyb)]; t["name"] = t["members"][0][0]; t["learned"]["named"] = True; t["learned"]["formula"] = nm["name"]
                else:
                    t["members"] = [(t["learned"]["curve"], t["learned"]["fn"])]; t["name"] = t["learned"]["curve"]; t["learned"]["named"] = False
                t["prior"] = np.ones(1)
        rec["sec"] = round(time.time() - t0, 1); self.llog.append(rec)


def gmax(f, lo, hi, iters=14):
    """golden-section search for the largest value of f on [lo, hi]: (argument, value)"""
    gr = (math.sqrt(5) - 1) / 2; c, d = hi - gr * (hi - lo), lo + gr * (hi - lo); fc, fd = f(c), f(d)
    for _ in range(iters):
        if fc > fd:
            hi, d, fd = d, c, fc; c = hi - gr * (hi - lo); fc = f(c)
        else:
            lo, c, fc = c, d, fd; d = lo + gr * (hi - lo); fd = f(d)
    return (c, fc) if fc > fd else (d, fd)


def agreement(raw, true_raw):
    """squared correlation of two functions on the box; and once the library is taken out of both"""
    a, b = raw(T.REF), true_raw(T.REF); r2 = float(np.corrcoef(a, b)[0, 1] ** 2)
    ra, rb = a - T._Q @ (T._Q.T @ a), b - T._Q @ (T._Q.T @ b)
    return r2, float((ra @ rb) ** 2 / ((ra @ ra) * (rb @ rb)))
