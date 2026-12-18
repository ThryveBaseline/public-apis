"""ORGANON engine: a discoverer with several kinds of reasoning and an insufficiency detector.

No language model is involved. The engine talks to a world only through a
`bench.Lab`. It runs designed experiments, fits models of different kinds,
criticises them against a model-free noise floor, and lets the kind of misfit
choose the next kind of model. It ends by declaring `sufficient` or
`insufficient` and by saying what is unexplained.

Numpy only. See README.md for the design and PREREG.md for what is claimed.
"""
import copy
import math

import numpy as np

import sr

ALPHAS = (0.1, 0.25, 0.5, 0.75)
BASE = {"hist": False, "feedback": False, "latent": False, "level": 0}
SRC = {"hist": False, "feedback": False, "latent": False, "level": 0, "source": True}

# thresholds, fixed on development worlds before any blind world was opened
EXCESS_ALARM = 0.04       # unexplained error, in sd units, that keeps the search going
SIGNATURE_MIN = 0.10      # share of residual variance a signature must explain to direct an operator
ACCEPT_GAIN = 0.93        # a new class is kept when it cuts cross-validated error to this fraction
SUFFICIENT_IN = 0.10      # declared sufficient when the cautious error estimates are below these:
SUFFICIENT_OUT = 0.10     # the same line the bench draws for "solved"
MAX_CLASSES = 8           # model classes one search may evaluate
EFFECT_MIN = 0.05         # model-implied effect, in sd units, that counts as an edge


# ------------------------------------------------------------------ the task

class Spec:
    def __init__(self, man):
        self.man = man
        self.T = man["horizon"]
        self.m = len(man["controls"])
        self.p = len(man["observables"])
        self.k = self.T // 2
        self.lo = np.array([c["lo"] for c in man["controls"]], float)
        self.hi = np.array([c["hi"] for c in man["controls"]], float)
        self.dlo = np.array([c["deploy_lo"] for c in man["controls"]], float)
        self.dhi = np.array([c["deploy_hi"] for c in man["controls"]], float)
        self.w = self.hi - self.lo
        self.ext_lo = self.dlo < self.lo - 1e-12
        self.ext_hi = self.dhi > self.hi + 1e-12
        self.core_lo = np.where(self.ext_lo, self.lo + 0.25 * self.w, self.lo)
        self.core_hi = np.where(self.ext_hi, self.hi - 0.25 * self.w, self.hi)
        self.names = [c["name"] for c in man["controls"]]
        self.obs = list(man["observables"])

    def is_core(self, u):
        u = np.atleast_2d(u)
        return bool(np.all(u >= self.core_lo - 1e-9) and np.all(u <= self.core_hi + 1e-9))


def piecewise(rng, n, lo, hi):
    seq = np.zeros((n, len(lo)))
    t = 0
    while t < n:
        d = int(rng.integers(1, max(3, n // 4) + 1))
        seq[t:t + d] = rng.uniform(lo, hi)
        t += d
    return seq


def plan_episode(rng, spec, kind):
    """A control plan. `core` stays away from the edges that deployment will cross."""
    T = spec.T
    if kind == "core":
        return piecewise(rng, T, spec.core_lo, spec.core_hi)
    if kind == "edge":
        for _ in range(50):
            seq = piecewise(rng, T, spec.core_lo, spec.core_hi) if T > 1 else np.zeros((1, spec.m))
            seq[spec.k:] = piecewise(rng, T - spec.k, spec.lo, spec.hi)
            if not spec.is_core(seq):
                return seq
    return piecewise(rng, T, spec.lo, spec.hi)


def run_plan(lab, plan, tag):
    lab.reset()
    y = [lab.step(u) for u in plan]
    return {"u": np.asarray(plan, float), "y": np.asarray(y, float), "tag": tag}


# ------------------------------------------------------------------ features

class Features:
    """Turns a control sequence (and, if asked, lagged readings and a latent) into model inputs."""

    def __init__(self, spec, state, yrange):
        self.spec, self.state = spec, dict(state)
        self.vars, self.kind = [], []
        self.alpha = {}                     # feature index -> smoothing rate, refined after selection
        s = spec
        for i in range(s.m):
            self._add(s.names[i], s.lo[i], s.hi[i], "u")
        self.pairs = []
        if s.m <= 4:
            for i in range(s.m):
                for j in range(i + 1, s.m):
                    if s.lo[i] >= 0 and s.lo[j] >= 0:
                        self.pairs.append((i, j))
                        self._add("%s*%s" % (s.names[i], s.names[j]), s.lo[i] * s.lo[j], s.hi[i] * s.hi[j], "u")
        self.n_static = len(self.vars)
        if state["hist"] and s.T > 1:
            for i in range(s.m):
                nn = s.lo[i] >= 0
                self._add("lag1(%s)" % s.names[i], s.lo[i], s.hi[i], "h")
                self._add("lag2(%s)" % s.names[i], s.lo[i], s.hi[i], "h")
                for a in ALPHAS:
                    self.alpha[len(self.vars)] = a
                    self._add("ema%.2f(%s)" % (a, s.names[i]), s.lo[i], s.hi[i], "h")
                self._add("cum(%s)" % s.names[i], 0.0 if nn else s.lo[i], s.hi[i], "h", nonneg=nn)
                self._add("max(%s)" % s.names[i], s.lo[i], s.hi[i], "h")
            self._add("step", 0.0, 1.0, "h")
            for a in ALPHAS:
                self._add("fade%.2f" % a, 0.0, 1.0, "h")
        if state["feedback"] and s.T > 1:
            for j in range(s.p):
                self._add("prev(%s)" % s.obs[j], yrange[0][j], yrange[1][j], "y")
        if state.get("source"):
            self._add("from_logs", 0.0, 1.0, "s", nonneg=False)
        self.d = len(self.vars)

    def _add(self, name, lo, hi, kind, nonneg=None):
        if hi - lo < 1e-9:
            hi = lo + 1.0
        self.vars.append(sr.Var(name, lo, hi, nonneg))
        self.kind.append(kind)

    def rows(self, u, yprev=None, zeta=0.0, src=0.0):
        s = self.spec
        u = np.asarray(u, float)
        n = len(u)
        cols = [u[:, i] for i in range(s.m)]
        cols += [u[:, i] * u[:, j] for i, j in self.pairs]
        if self.state["hist"] and s.T > 1:
            for i in range(s.m):
                x = u[:, i]
                cols.append(np.concatenate([x[:1], x[:-1]]))
                cols.append(np.concatenate([x[:1], x[:1], x[:-2]])[:n])
                for _ in ALPHAS:
                    a = self.alpha[len(cols)]
                    e = np.zeros(n)
                    acc = s.lo[i]
                    for t in range(n):
                        acc = (1 - a) * acc + a * x[t]
                        e[t] = acc
                    cols.append(e)
                cols.append(np.cumsum(x) / s.T)
                cols.append(np.maximum.accumulate(x))
            cols.append(np.arange(n) / max(s.T - 1, 1))
            for a in ALPHAS:
                cols.append((1 - a) ** (np.arange(n) + 1))
        if self.state["feedback"] and s.T > 1:
            yp = np.zeros((n, s.p)) if yprev is None else np.asarray(yprev, float)
            cols += [yp[:, j] for j in range(s.p)]
        if self.state.get("source"):
            cols.append(np.full(n, float(src)))
        return np.column_stack(cols)


# ------------------------------------------------------------------ a fitted model

def affine_fit(f, y, sig2, ta2, tb2):
    """Gain a and offset b of one episode: y ~ a f + b, shrunk towards a = 1, b = 0."""
    n = len(f)
    A = np.array([[f @ f / sig2 + 1.0 / ta2, f.sum() / sig2], [f.sum() / sig2, n / sig2 + 1.0 / tb2]])
    r = np.array([f @ y / sig2 + 1.0 / ta2, y.sum() / sig2])
    a, b = np.linalg.solve(A, r)
    return float(a), float(b)


class Model:
    def __init__(self, spec, state, feats, sym, scale, yrange):
        self.spec, self.state, self.feats, self.sym, self.scale = spec, dict(state), feats, sym, scale
        span = yrange[1] - yrange[0] + 1e-12
        self.clip = (yrange[0] - 2.0 * span, yrange[1] + 2.0 * span)   # no reading is predicted far beyond anything seen
        self.re = None          # per-episode gain and offset: spreads and noise, set when the class has a latent
        self.train_ab = None
        self.incr = bool(state["feedback"] and spec.T > 1)     # a feedback model predicts the step, not the level
        self.ycols = [i for i, kd in enumerate(feats.kind) if kd == "y"]
        self.gain = 1.0                                        # how far a new reading moves the tracked state
        self.dclip = (-span, span)

    def _eval(self, X):
        out = np.column_stack([m.predict(X) for m in self.sym])
        out = np.nan_to_num(out, nan=0.0, posinf=1e300, neginf=-1e300)
        if self.incr:
            out = X[:, self.ycols] + np.clip(out, self.dclip[0], self.dclip[1])
        return np.clip(out, self.clip[0], self.clip[1])

    def simulate(self, B, HY):
        """Free runs of a feedback model for a batch of episodes.
        B: episodes x steps x inputs (reading columns are filled in here); HY: the readings already seen."""
        E, T, _ = B.shape
        k = HY.shape[1]
        x = HY[:, 0, :].copy()
        for t in range(1, k):
            row = B[:, t, :].copy()
            row[:, self.ycols] = x
            pred = self._eval(row)
            x = pred + self.gain * (HY[:, t, :] - pred)
        out = np.empty((E, T - k, self.spec.p))
        for t in range(k, T):
            row = B[:, t, :].copy()
            row[:, self.ycols] = x
            x = self._eval(row)
            out[:, t - k, :] = x
        return out

    def episode_ab(self, f, y):
        """Gain and offset of an episode for every observable, from the steps already seen."""
        s = self.spec
        ab = np.tile([1.0, 0.0], (s.p, 1))
        if self.re is None or len(f) < 2:
            return ab
        for j in range(s.p):
            ab[j] = affine_fit(f[:, j], y[:, j], self.re["sig2"][j], self.re["ta2"][j], self.re["tb2"][j])
        return ab

    def predict(self, hu, hy, fu):
        s = self.spec
        hu = np.asarray(hu, float).reshape(-1, s.m)
        fu = np.asarray(fu, float).reshape(-1, s.m)
        hy = np.asarray(hy, float).reshape(-1, s.p)
        u = np.vstack([hu, fu])
        k = len(hu)
        if not self.state["feedback"] or s.T == 1:
            f = self._eval(self.feats.rows(u))
            ab = self.episode_ab(f[:k], hy) if k else np.tile([1.0, 0.0], (s.p, 1))
            return f[k:] * ab[:, 0] + ab[:, 1]
        if k == 0:
            raise ValueError("a feedback model needs a history")
        base = self.feats.rows(u, np.zeros((len(u), s.p)))
        return self.simulate(base[None], hy[None])[0]

    def describe(self):
        d = {o: m.describe() for o, m in zip(self.spec.obs, self.sym)}
        if self.re is not None:
            if self.state["latent"] == "offset":
                d["(per episode)"] = "each episode has its own offset, spread %s" % np.round(np.sqrt(self.re["tb2"]), 3).tolist()
            else:
                d["(per episode)"] = "each episode has its own gain, spread %s" % np.round(np.sqrt(self.re["ta2"]), 3).tolist()
        return d


def stack(spec, feats, episodes, zetas=None):
    """Training rows from episodes."""
    X, Y, E, Tn = [], [], [], []
    for e, ep in enumerate(episodes):
        u, y = ep["u"], ep["y"]
        yprev = np.vstack([y[:1], y[:-1]])
        rows = feats.rows(u, yprev, 0.0, 1.0 if ep.get("tag") == "log" else 0.0)
        lo = 1 if (feats.state["feedback"] and spec.T > 1) else 0
        X.append(rows[lo:])
        Y.append(y[lo:] - yprev[lo:] if lo else y[lo:])        # a feedback model is fitted to the step
        E += [e] * (len(u) - lo)
        Tn += list(range(lo, len(u)))
    return np.vstack(X), np.vstack(Y), np.asarray(E), np.asarray(Tn)


def fit_symbolic(variables, X, y, level, core, noise_var, static_idx, seed, use_edge=True):
    """Fit one observable with every kind the level allows; keep the one that extrapolates."""
    cands = [sr.fit_portfolio(variables, X, y, noise_var=noise_var)]
    if level >= 1:
        used = sorted(set(cands[0].used()) | set(static_idx))
        cands.append(sr.fit_product(variables, X, y, allow=used))
        r = sr.fit_rational(variables, X, y, allow=static_idx) if len(static_idx) <= 6 else None
        if r is not None:
            cands.append(r)
    edge = ~core
    split = use_edge and core.sum() >= 12 and edge.sum() >= 8
    if level >= 2:
        used = sorted(set().union(*[set(c.used()) for c in cands]) | set(static_idx))
        seeds = [c.terms for c in cands if c.kind == "atoms" and c.terms]
        cands.append(sr.evolve_terms(variables, X, y, allow=used, seeds=seeds, seed=seed))
        if split:
            cands.append(sr.evolve_terms(variables, X, y, allow=used, seeds=seeds, seed=seed + 1,
                                         fit=core, test=edge))
    if len(cands) == 1:
        return cands[0]
    sd = y.std() + 1e-12
    best = None
    for c in cands:
        r_all = float(np.sqrt(np.mean((c.predict(X) - y) ** 2))) / sd
        r_edge = 0.0
        if split:
            if c.kind == "atoms":
                c2 = sr.AtomModel(c.vars, c.terms, sr.lstsq(c.design(X[core]), y[core]))
            elif c.kind == "rational":
                c2 = sr.fit_rational(variables, X[core], y[core], allow=static_idx) or c
            else:
                c2 = c
            r_edge = float(np.sqrt(np.mean((c2.predict(X[edge]) - y[edge]) ** 2))) / sd
        score = math.sqrt(r_all ** 2 + r_edge ** 2) * (1 + 0.01 * c.size())
        if best is None or score < best[0]:
            best = (score, c)
    return best[1]


def refine_rates(spec, feats, sym, episodes, AB, keep, scale):
    """Tune the smoothing rate of every selected moving average, keeping the chosen terms."""
    atoms = [m for m in sym if m.kind == "atoms" and m.terms]
    used = sorted({j for m in atoms for j in m.used() if j in feats.alpha})
    if not used or len(used) > 8 or len(atoms) != len(sym):
        return
    start = np.array([feats.alpha[j] for j in used])

    def loss(v):
        for j, a in zip(used, v):
            feats.alpha[j] = float(min(max(a, 0.02), 0.98))
        X, Y, E, _ = stack(spec, feats, episodes)
        Y = (Y - AB[E, :, 1]) / AB[E, :, 0]
        X, Y = X[keep], Y[keep]
        tot = 0.0
        for jj, m in enumerate(sym):
            D = m.design(X)
            r = Y[:, jj] - D @ sr.lstsq(D, Y[:, jj])
            tot += float(r @ r) / scale[jj] ** 2
        return tot

    f0 = loss(start)
    best, f1 = sr.nelder_mead(loss, start, np.full(len(used), 0.08), maxiter=40 * len(used))
    if not f1 < f0:
        best = start
    loss(best)
    X, Y, E, _ = stack(spec, feats, episodes)
    Y = (Y - AB[E, :, 1]) / AB[E, :, 0]
    for jj, m in enumerate(sym):
        m.coef = sr.lstsq(m.design(X[keep]), Y[keep, jj])


class Library:
    """What earlier worlds taught, kept as a class and a form. A later world with the same
    controls and observables starts from it. The critics judge the reuse like any other model."""

    def __init__(self):
        self.entries = {}

    @staticmethod
    def key(spec):
        return (tuple(spec.names), tuple(spec.obs), spec.T)

    def store(self, spec, model):
        if all(m.kind == "atoms" for m in model.sym):
            self.entries[self.key(spec)] = {"state": dict(model.state), "alpha": dict(model.feats.alpha),
                                            "terms": [[list(t) for t in m.terms] for m in model.sym],
                                            "gain": model.gain}

    def suggest(self, spec):
        return self.entries.get(self.key(spec))


def fit_model(spec, state, episodes, noise_var=None, seed=0, use_edge=True, max_rows=900, prior=None):
    ys = np.vstack([ep["y"] for ep in episodes])
    yrange = (ys.min(axis=0), ys.max(axis=0))
    feats = Features(spec, state, yrange)
    if prior is not None and prior["state"] != dict(state):
        prior = None
    if prior is not None:
        feats.alpha.update({j: a for j, a in prior["alpha"].items() if j in feats.alpha})
    scale = ys.std(axis=0) + 1e-12
    static_idx = [i for i in range(spec.m) if spec.lo[i] >= 0]
    core_ep = np.array([spec.is_core(ep["u"]) for ep in episodes])
    rng = np.random.default_rng(seed)
    latent = bool(state["latent"] and spec.T > 1 and not state["feedback"])
    n_ep = len(episodes)
    AB = np.tile([1.0, 0.0], (n_ep, spec.p, 1))
    model = None
    for it in range(3 if latent else 1):
        X, Y, E, _ = stack(spec, feats, episodes)
        Yn = (Y - AB[E, :, 1]) / AB[E, :, 0]          # readings with each episode's gain and offset removed
        keep = np.arange(len(X))
        if len(X) > max_rows:
            keep = np.sort(rng.choice(len(X), max_rows, replace=False))
        Xs, Ys, core = X[keep], Yn[keep], core_ep[E[keep]]
        fb = bool(state["feedback"] and spec.T > 1)
        if prior is not None:
            # the form is carried over; its numbers are estimated afresh on this world
            sym = []
            for j in range(spec.p):
                m0 = sr.AtomModel(feats.vars, [list(t) for t in prior["terms"][j]], np.zeros(len(prior["terms"][j]) + 1))
                m0.coef = sr.lstsq(m0.design(Xs), Ys[:, j])
                sym.append(sr._refine_atoms(m0, Xs, Ys[:, j]) if m0.terms else m0)
        else:
            sym = [fit_symbolic(feats.vars, Xs, Ys[:, j], state["level"], core,
                                None if noise_var is None else (2.0 if fb else 1.0) * noise_var[j],
                                static_idx, seed + 7 * j, use_edge)
                   for j in range(spec.p)]
        if feats.alpha:
            refine_rates(spec, feats, sym, episodes, AB, keep, scale)
        model = Model(spec, state, feats, sym, scale, yrange)
        if fb and prior is not None:
            span = Yn.max(axis=0) - Yn.min(axis=0) + 1e-12
            model.dclip = (Yn.min(axis=0) - span, Yn.max(axis=0) + span)
            tune_free_run(spec, model, episodes, scale)
        elif fb:
            # One-step fits of a noisy step cannot tell shapes apart; free runs can. The same
            # four selection biases are tried and the one that runs free best is kept.
            span = Yn.max(axis=0) - Yn.min(axis=0) + 1e-12
            dclip = (Yn.min(axis=0) - span, Yn.max(axis=0) + span)
            alts = [sr.fit_portfolio(feats.vars, Xs, Ys[:, j], noise_var=None if noise_var is None else 2.0 * noise_var[j],
                                     every=True) for j in range(spec.p)]
            pool = [model] + [Model(spec, state, feats, [alts[j][i] for j in range(spec.p)], scale, yrange)
                              for i in range(len(alts[0]))]
            scored = []
            for mdl in pool:
                mdl.dclip = dclip
                e = tune_free_run(spec, mdl, episodes, scale, coefficients=False)
                scored.append((e * (1 + 0.01 * sum(m.size() for m in mdl.sym)), len(scored), mdl))
            scored.sort(key=lambda v: v[:2])
            finals = []
            for _, i, mdl in scored[:2]:
                e = tune_free_run(spec, mdl, episodes, scale)
                finals.append((e * (1 + 0.01 * sum(m.size() for m in mdl.sym)), i, mdl))
            model = min(finals, key=lambda v: v[:2])[2]
        if not latent:
            break
        X, Y, E, _ = stack(spec, feats, episodes)
        F = model._eval(X)
        sig2 = np.maximum(((Y - F * AB[E, :, 0] - AB[E, :, 1]) ** 2).mean(axis=0), 1e-12)
        if noise_var is not None:
            sig2 = np.maximum(noise_var, 1e-12)
        gain_form = state["latent"] != "offset"
        wa, wb = (1e6, 1e-12) if gain_form else (1e-12, 1e6)
        for e in range(n_ep):
            rows = E == e
            for j in range(spec.p):
                AB[e, j] = affine_fit(F[rows, j], Y[rows, j], sig2[j], wa, wb * scale[j] ** 2)
        AB[:, :, 0] = np.clip(AB[:, :, 0], 0.2, 5.0)
        model.re = {"sig2": sig2,
                    "ta2": np.maximum(AB[:, :, 0].var(axis=0), 1e-4) if gain_form else np.full(spec.p, 1e-12),
                    "tb2": np.maximum(AB[:, :, 1].var(axis=0), 1e-6 * scale ** 2) if not gain_form
                    else 1e-12 * scale ** 2}
    model.train_ab = AB
    model.train_core = core_ep
    return model


def tune_free_run(spec, model, episodes, scale, coefficients=True):
    """A feedback model fitted one step ahead is then tuned on what it is asked to do: run free
    from a history. The tracking gain is chosen first, then the coefficients are adjusted.
    Returns the mean squared free-run error on the episodes, in units of the readings' spread."""
    full = [ep for ep in episodes if len(ep["u"]) == spec.T]
    if len(full) < 4:
        return np.inf
    k = spec.k
    B = np.stack([model.feats.rows(ep["u"], np.zeros((spec.T, spec.p))) for ep in full])
    Yf = np.stack([ep["y"] for ep in full])
    HY, target = Yf[:, :k], Yf[:, k:]

    def err():
        return float((((model.simulate(B, HY) - target) / scale) ** 2).mean())

    best = (np.inf, 1.0)
    for g in (1.0, 0.7, 0.45, 0.25, 0.12):
        model.gain = g
        e = err()
        if e < best[0]:
            best = (e, g)
    model.gain = best[1]
    atoms = [m for m in model.sym if m.kind == "atoms"]
    n_coef = sum(len(m.coef) for m in atoms)
    if not coefficients or len(atoms) != len(model.sym) or n_coef > 14 or len(full) < 2 * n_coef:
        return best[0]
    start = np.concatenate([m.coef for m in atoms])
    step = 0.1 * np.abs(start) + 1e-3 * float(np.mean(scale))

    def loss(v):
        i = 0
        for m in atoms:
            m.coef = v[i:i + len(m.coef)].copy()
            i += len(m.coef)
        return err()

    f0 = loss(start)
    v1, f1 = sr.nelder_mead(loss, start, step, maxiter=25 * n_coef)
    return loss(v1 if f1 < f0 else start)


def refit_on_core(spec, model, episodes):
    """Keep the model's terms, solve its coefficients again without the edge episodes."""
    core = [e for e, ep in enumerate(episodes) if spec.is_core(ep["u"])]
    edge = [e for e, ep in enumerate(episodes) if not spec.is_core(ep["u"])]
    if len(core) < 4 or len(edge) < 3 or model.train_ab is None or len(model.train_ab) != len(episodes):
        return None
    X, Y, E, _ = stack(spec, model.feats, [episodes[e] for e in core])
    AB = model.train_ab[core]
    Yn = (Y - AB[E, :, 1]) / AB[E, :, 0]
    m2 = copy.copy(model)
    m2.sym = []
    for j, sm in enumerate(model.sym):
        c = copy.copy(sm)
        if sm.kind == "atoms" and len(X) > 2 * len(sm.coef):
            c.coef = sr.lstsq(sm.design(X), Yn[:, j])
        m2.sym.append(c)
    return [task_residuals(spec, m2, episodes[e])[0] for e in edge]


# ------------------------------------------------------------------ cross-validation in the task's own format

def task_residuals(spec, model, ep):
    """Residuals of predicting an episode the way the bench asks."""
    if spec.T == 1:
        return model.predict(np.zeros((0, spec.m)), np.zeros((0, spec.p)), ep["u"]) - ep["y"], ep["u"]
    k = spec.k
    return model.predict(ep["u"][:k], ep["y"][:k], ep["u"][k:]) - ep["y"][k:], ep["u"][k:]


def cross_validate(spec, state, episodes, noise_var, folds, seed, use_edge=True, prior=None):
    n = len(episodes)
    order = np.random.default_rng(seed).permutation(n)
    fold = np.empty(n, int)
    fold[order] = np.arange(n) % folds
    R, meta = [None] * n, [None] * n
    crit = Features(spec, dict(BASE, hist=True), None)
    for f in range(folds):
        train = [episodes[i] for i in range(n) if fold[i] != f]
        m = fit_model(spec, state, train, noise_var, seed + f, use_edge, prior=prior)
        for i in range(n):
            if fold[i] == f:
                R[i], _ = task_residuals(spec, m, episodes[i])
                rows = crit.rows(episodes[i]["u"])
                meta[i] = rows if spec.T == 1 else rows[spec.k:]
    return R, meta, crit


# ------------------------------------------------------------------ noise floor from replicates

def noise_floor(spec, groups):
    """Model-free noise: spread between identical runs, split into a part that persists
    through an episode (something hidden) and a part that does not (the instruments)."""
    within, between, dof = np.zeros(spec.p), np.zeros(spec.p), 0
    for g in groups:
        Y = np.stack([ep["y"] for ep in g])          # reps x T x p
        if len(Y) < 2:
            continue
        D = Y - Y.mean(axis=0)
        corr = len(Y) / (len(Y) - 1.0)
        if spec.T == 1:
            within += (D ** 2).sum(axis=(0, 1))
            dof += len(Y) - 1
            continue
        mean_sig = Y.mean(axis=0) - Y.mean(axis=(0, 1))
        for r in range(len(Y)):
            for j in range(spec.p):
                A = np.column_stack([np.ones(spec.T), mean_sig[:, j]])
                coef, *_ = np.linalg.lstsq(A, D[r, :, j], rcond=None)
                fit = A @ coef
                between[j] += (fit ** 2).mean() * corr
                within[j] += ((D[r, :, j] - fit) ** 2).sum() / max(spec.T - 2, 1) * corr
        dof += len(Y)
    if dof == 0:
        return None
    within = within / dof
    if spec.T >= 6:
        # Runs that start from different hidden states drift apart smoothly; instruments do not.
        # Second differences of a run's departure from its group mean keep the instrument part only.
        d2 = []
        for g in groups:
            Y = np.stack([ep["y"] for ep in g])
            if len(Y) < 2:
                continue
            D = Y - Y.mean(axis=0)
            dd = D[:, 2:] - 2 * D[:, 1:-1] + D[:, :-2]
            d2.append(dd.reshape(-1, spec.p) / math.sqrt(6.0 * (1.0 - 1.0 / len(Y))))
        if d2:
            d2 = np.vstack(d2)
            robust = (1.4826 * np.median(np.abs(d2 - np.median(d2, axis=0)), axis=0)) ** 2
            within = np.minimum(within, robust)
    return {"within": within, "between": between / dof if spec.T > 1 else np.zeros(spec.p), "dof": dof}


# ------------------------------------------------------------------ the critics

def _explained(variables, X, r, groups, allow):
    """Honest share of residual variance that a small model of the inputs explains."""
    if len(r) < 24 or r.std() < 1e-12:
        return 0.0
    ids = np.unique(groups)
    half = np.isin(groups, ids[::2])
    if half.sum() < 10 or (~half).sum() < 10:
        return 0.0
    num = den = 0.0
    for a, b in ((half, ~half), (~half, half)):
        m = sr.fit_atoms(variables, X[a], r[a], max_terms=2, max_order=2, allow=allow, refine=False)
        num += float(((r[b] - m.predict(X[b])) ** 2).sum())
        den += float(((r[b] - r[a].mean()) ** 2).sum())
    return max(0.0, 1.0 - num / max(den, 1e-300))


def excess_bounds(spec, rms, n, floor, sd):
    """Error beyond the noise floor, in sd units: a cautious lower and upper value.

    The floor comes from few replicates, so its own uncertainty is carried along. The lower
    value drives the search (act only on misfit that is surely there). The upper value drives
    the final declaration (claim sufficiency only when misfit is surely absent)."""
    if floor is None:
        return rms / sd, rms / sd
    nv = floor["within"]
    dof = floor["dof"] * (max(spec.T - 2, 1) if spec.T > 1 else 1)
    se = math.sqrt(2.0 / max(dof, 1) + 2.0 / max(n, 1))
    low = np.sqrt(np.maximum(rms ** 2 - nv * (1 + 2 * se), 0.0)) / sd
    up = np.sqrt(np.maximum(rms ** 2 - nv * max(1 - 2 * se, 0.0), 0.0)) / sd
    return low, up


def pooled_upper(spec, res_list, floor, sd, z=1.0):
    """A cautious estimate of error beyond the noise floor from honest residuals, one array per
    run: the mean squared error plus z standard errors taken across runs, then the floor removed
    at its own lower bound."""
    mse = np.array([(r ** 2).mean(axis=0) for r in res_list])
    w = np.array([len(r) for r in res_list], float)
    mean = (mse * w[:, None]).sum(axis=0) / w.sum()
    se = mse.std(axis=0, ddof=1) / math.sqrt(len(mse)) if len(mse) > 1 else mean
    _, up = excess_bounds(spec, np.sqrt(mean + z * se), int(w.sum()), floor, sd)
    return float(up.mean())


def criticise(spec, R, meta, crit, sd, floor, edge_res):
    """Compare honest residuals with the noise floor and say where the misfit lives."""
    rows = np.vstack(R)
    M = np.vstack(meta)
    grp = np.concatenate([[i] * len(r) for i, r in enumerate(R)])
    rms = np.sqrt((rows ** 2).mean(axis=0))
    excess, upper = excess_bounds(spec, rms, len(rows), floor, sd)
    out = {"rms": rms / sd, "excess": excess, "overall": float(excess.mean()), "upper": float(upper.mean())}
    stat = [i for i, k in enumerate(crit.kind) if k == "u"]
    hist = [i for i, k in enumerate(crit.kind) if k == "h"]
    sig = {"static": 0.0, "history": 0.0, "episode": 0.0}
    for j in range(spec.p):
        if excess[j] < EXCESS_ALARM:
            continue
        r = rows[:, j]
        sig["static"] = max(sig["static"], _explained(crit.vars, M, r, grp, stat))
        if spec.T > 1:
            sig["history"] = max(sig["history"], _explained(crit.vars, M, r, grp, hist))
            per = np.array([x[:, j].mean() for x in R])
            n_t = np.mean([len(x) for x in R])
            within = np.mean([x[:, j].var() for x in R]) + 1e-300
            share = (per.var() - within / n_t) / (per.var() + within)
            sig["episode"] = max(sig["episode"], float(max(share, 0.0)))
    out["signature"] = sig
    if edge_res is not None:
        er = np.vstack(edge_res)
        e_rms = np.sqrt((er ** 2).mean(axis=0))
        lo_e, _ = excess_bounds(spec, e_rms, len(er), floor, sd)
        out["edge_excess"], out["edge_upper"] = float(lo_e.mean()), pooled_upper(spec, edge_res, floor, sd)
    else:
        out["edge_excess"] = out["edge_upper"] = None
    return out


# ------------------------------------------------------------------ operators

def operators(spec, state):
    ops = []
    if state["level"] < 2:
        ops.append("grammar")
    if spec.T > 1:
        if not state["hist"]:
            ops.append("state")
        if not state["latent"] and not state["feedback"]:
            ops.append("latent")
        if not state["feedback"]:
            ops.append("feedback")
    return ops


def apply_operator(state, op):
    s = dict(state)
    if op == "grammar":
        s["level"] = min(2, s["level"] + 1)
    elif op == "state":
        s["hist"] = True
    elif op == "latent":
        s["latent"] = "gain"
    elif op == "feedback":
        s["feedback"], s["latent"] = True, False
    return s


def variants(state, op):
    """The concrete classes an operator stands for."""
    new = apply_operator(state, op)
    out = [new]
    if op == "latent":
        out.append(dict(new, latent="offset"))
    if op == "feedback" and new["hist"]:
        out.append(dict(new, hist=False))
    return out


def moves_from(spec, state, tried):
    """Single operators not yet tried from this class; once those are spent, pairs."""
    key = tuple(sorted((k, str(v)) for k, v in state.items()))
    ops = operators(spec, state)
    single = [(o,) for o in ops if ((o,), key) not in tried]
    if single:
        return single, key
    pairs = [(a, b) for i, a in enumerate(ops) for b in ops[i + 1:]
             if {a, b} != {"latent", "feedback"} and ((a, b), key) not in tried]
    return pairs, key


def directed_choice(moves, crit_out):
    """The signature of the misfit picks the move. This is the part under test."""
    sig = crit_out["signature"]
    weight = {"state": sig["history"], "latent": sig["episode"], "grammar": sig["static"],
              "feedback": 0.5 * max(sig["history"], sig["episode"])}
    order = {"grammar": 0, "state": 1, "feedback": 2, "latent": 3}      # fixed order when no signature speaks
    def rank(mv):
        strong = sum(weight[o] for o in mv if weight[o] >= SIGNATURE_MIN)
        return (-strong, sum(order[o] for o in mv))
    return min(moves, key=rank)


# ------------------------------------------------------------------ the engine

class Engine:
    def __init__(self, lab, mode="full", seed=0, verbose=False, library=None):
        self.lab, self.mode, self.seed, self.verbose = lab, mode, seed, verbose
        self.spec = Spec(lab.manual())
        self.rng = np.random.default_rng(seed)
        self.episodes, self.rep_groups, self.verif = [], [], []
        self.trace = []
        self.library = library
        self.prior = library.suggest(self.spec) if library is not None else None
        self.n_eval = 0

    def log(self, *a):
        self.trace.append(" ".join(str(x) for x in a))
        if self.verbose:
            print(*a, flush=True)

    # ---- experiments

    def _collect(self, kind, n, tag, into=None):
        into = self.episodes if into is None else into
        for _ in range(n):
            if self.lab.remaining() < self.spec.T:
                return
            into.append(run_plan(self.lab, plan_episode(self.rng, self.spec, kind), tag))

    def _budget_plan(self):
        s = self.spec
        n = self.lab.remaining() // s.T
        ver = max(2 if s.T > 1 else 6, int(round(0.15 * n)))
        if s.T == 1:
            rep_pts, reps = (4, 4) if n >= 80 else (3, 3)
        else:
            rep_pts, reps = (2, 3) if n >= 20 else ((1, 3) if n >= 10 else (0, 0))
        adapt = int(round(0.15 * n))
        init = max(n - ver - rep_pts * reps - adapt, 4)
        return {"n": n, "ver": ver, "rep_pts": rep_pts, "reps": reps, "adapt": adapt, "init": init}

    def collect_initial(self):
        s, plan = self.spec, self._budget_plan()
        self.plan = plan
        any_ext = bool(s.ext_lo.any() or s.ext_hi.any())
        # three kinds of run: away from the edges deployment will cross; into those edges late;
        # and anywhere in the lab from the first step, which is how the task itself is posed
        n_edge = int(round(0.3 * plan["init"])) if any_ext else 0
        n_any = int(round(0.3 * plan["init"])) if any_ext else 0
        self._collect("core", plan["init"] - n_edge - n_any, "core")
        self._collect("edge", n_edge, "edge")
        self._collect("any", n_any, "edge")
        for g in range(plan["rep_pts"]):
            p = plan_episode(self.rng, s, "core" if g % 2 == 0 else "any")
            group = []
            for _ in range(plan["reps"]):
                if self.lab.remaining() >= s.T:
                    group.append(run_plan(self.lab, p, "rep%d" % g))
            self.rep_groups.append(group)
            self.episodes += group
        self.floor = noise_floor(s, self.rep_groups)
        ys = np.vstack([ep["y"][s.k if s.T > 1 else 0:] for ep in self.episodes if ep["tag"] in ("core", "edge")])
        self.sd = ys.std(axis=0) + 1e-12
        self.log("design", plan, "noise", None if self.floor is None else
                 {k: np.round(np.sqrt(v) / self.sd, 4).tolist() for k, v in self.floor.items() if k != "dof"})

    # ---- evaluation of one model class

    def evaluate(self, state, episodes=None):
        s = self.spec
        eps = self.episodes if episodes is None else episodes
        nv = None if self.floor is None else self.floor["within"]
        use_edge = self.mode != "no_edge"
        folds = 4 if s.T == 1 else 3
        folds = min(folds, len(eps))
        self.n_eval += 1
        prior = self.prior if (self.prior is not None and self.prior["state"] == dict(state)) else None
        R, meta, crit = cross_validate(s, state, eps, nv, folds, self.seed, use_edge, prior)
        model = fit_model(s, state, eps, nv, self.seed, use_edge, prior=prior)
        edge_res = refit_on_core(s, model, eps)
        c = criticise(s, R, meta, crit, self.sd, self.floor, edge_res)
        c["state"] = dict(state)
        self.log("class", state, "rms", np.round(c["rms"], 4).tolist(), "excess", round(c["overall"], 4),
                 "edge", None if c["edge_excess"] is None else round(c["edge_excess"], 4),
                 "signature", {k: round(v, 3) for k, v in c["signature"].items()})
        return {"model": model, "crit": c, "state": dict(state), "score": float(c["rms"].mean()),
                "R": R, "meta": meta, "critF": crit}

    def _try(self, state, move, cap):
        states = [state]
        for op in move:
            states = [v for st in states for v in variants(st, op)]
        best = None
        for st in states:
            if self.n_eval >= cap and best is not None:
                break
            cand = self.evaluate(st)
            if best is None or cand["score"] < best["score"]:
                best = cand
        return best

    def search(self, start=None):
        s = self.spec
        cap = self.n_eval + MAX_CLASSES
        if self.mode == "static_only":
            best = self.evaluate(dict(BASE))
            for lvl in (1, 2):
                if best["crit"]["overall"] < EXCESS_ALARM:
                    break
                cand = self.evaluate(dict(BASE, level=lvl))
                if cand["score"] < ACCEPT_GAIN * best["score"]:
                    best = cand
            return best
        if self.mode == "try_all" and start is not None:
            return self.evaluate(start)              # the exhaustive pass is made once, on the first data
        if self.mode == "try_all":
            best = None
            hs = (False, True) if s.T > 1 else (False,)
            lats = (False, "gain", "offset") if s.T > 1 else (False,)
            for lvl in (0, 1, 2):
                for h in hs:
                    for fb in hs:
                        for lat in lats:
                            if fb and lat:
                                continue
                            cand = self.evaluate({"hist": h, "feedback": fb, "latent": lat, "level": lvl})
                            if best is None or cand["score"] < best["score"]:
                                best = cand
            return best
        best = self.evaluate(dict(BASE) if start is None else start)
        tried = set()
        while self.n_eval < cap:
            c = best["crit"]
            edge_bad = c["edge_excess"] is not None and c["edge_excess"] >= EXCESS_ALARM
            if c["overall"] < EXCESS_ALARM and not edge_bad:
                break
            moves, key = moves_from(s, best["state"], tried)
            if c["overall"] < EXCESS_ALARM and edge_bad and self.mode != "random_ops":
                moves = [m for m in moves if m == ("grammar",)]     # only the edge is wrong: change the form, not the state
            if not moves:
                break
            if self.mode == "random_ops":
                move = moves[int(self.rng.integers(len(moves)))]
            else:
                move = directed_choice(moves, c)
            tried.add((move, key))
            cand = self._try(best["state"], move, cap)
            gain = cand["score"] < ACCEPT_GAIN * best["score"]
            edge_gain = (edge_bad and cand["crit"]["edge_excess"] is not None
                         and cand["crit"]["edge_excess"] < 0.8 * c["edge_excess"]
                         and cand["score"] < 1.05 * best["score"])
            self.log("move", "+".join(move), "accepted" if (gain or edge_gain) else "rejected")
            if gain or edge_gain:
                best = cand
        return best

    # ---- logs: may observational data be pooled?

    def check_logs(self, best):
        """Fit experiments and logs together and let the model know which is which.
        If knowing the source helps predict a reading at given controls, the logs are not
        exchangeable with experiments and are left out."""
        s = self.spec
        logs = [{"u": np.asarray(e["u"], float), "y": np.asarray(e["y"], float), "tag": "log"}
                for e in self.lab.logs()]
        if not logs:
            return None, []
        inside = [e for e in logs if np.all(e["u"] >= s.lo - 1e-9) and np.all(e["u"] <= s.hi + 1e-9)]
        if len(inside) < 4:
            return None, logs
        st = dict(best["state"], source=True, level=0)
        nv = None if self.floor is None else self.floor["within"]
        m = fit_model(s, st, self.episodes + inside, nv, self.seed, use_edge=False)
        j_src = m.feats.d - 1
        uses = [j_src in sym.used() for sym in m.sym]
        shift = np.zeros(s.p)
        if any(uses):
            for e in inside:
                yprev = np.vstack([e["y"][:1], e["y"][:-1]])
                a = m._eval(m.feats.rows(e["u"], yprev, 0.0, 1.0))
                b = m._eval(m.feats.rows(e["u"], yprev, 0.0, 0.0))
                shift = np.maximum(shift, np.abs(a - b).mean(axis=0) / self.sd)
        R = [task_residuals(s, best["model"], e)[0] for e in inside]
        rows = np.vstack(R)
        crit = best["critF"]
        M = np.vstack([crit.rows(e["u"])[(s.k if s.T > 1 else 0):] for e in inside])
        grp = np.concatenate([[i] * len(r) for i, r in enumerate(R)])
        allow = [i for i, k in enumerate(crit.kind) if k in ("u", "h")]
        struct = max(_explained(crit.vars, M, rows[:, j], grp, allow) for j in range(s.p))
        rows_e = np.vstack(best["R"])
        M_e = np.vstack(best["meta"])
        grp_e = np.concatenate([[i] * len(r) for i, r in enumerate(best["R"])])
        struct_e = max(_explained(crit.vars, M_e, rows_e[:, j], grp_e, allow) for j in range(s.p))
        size = float((np.sqrt((rows ** 2).mean(axis=0)) / self.sd).max())
        confounded = bool(shift.max() >= EFFECT_MIN or (struct >= 0.3 and struct >= struct_e + 0.2 and size >= 0.08))
        self.log("logs", "n", len(inside), "source used", uses, "shift", np.round(shift, 3).tolist(),
                 "structure", round(struct, 3), "against", round(struct_e, 3), "size", round(size, 3),
                 "->", "confounded" if confounded else "sound")
        return confounded, logs

    # ---- the whole procedure

    def run(self):
        s = self.spec
        self.collect_initial()
        logs_all = [{"u": np.asarray(e["u"], float), "y": np.asarray(e["y"], float), "tag": "log"}
                    for e in self.lab.logs()]
        if self.mode == "naive_logs" and logs_all:
            self.episodes += logs_all
        start = dict(self.prior["state"]) if self.prior is not None else None
        best = self.search(start)
        confounded = None
        if self.mode != "naive_logs":
            confounded, logs = self.check_logs(best)
            if confounded is False and logs:
                self.episodes += logs
                self.log("pooling", len(logs), "logged episodes")
                best = self.search(best["state"])
        # adaptive batch: where the remaining alarm points
        n_ad = min(self.plan["adapt"], max(0, self.lab.remaining() // s.T - self.plan["ver"]))
        c = best["crit"]
        edge_bad = c["edge_excess"] is not None and c["edge_excess"] >= EXCESS_ALARM
        if n_ad > 0:
            self._collect("edge" if edge_bad else "any", n_ad - n_ad // 2, "adapt")
            self._collect("edge", n_ad // 2, "adapt")
            if c["overall"] >= EXCESS_ALARM or edge_bad:
                best = self.search(best["state"])
            else:
                best = self.evaluate(best["state"])
        # verification on runs that no fit or choice has seen
        n_ver = self.lab.remaining() // s.T
        self._collect("any", n_ver, "ver", self.verif)        # drawn the way the task draws its questions
        honest = list(best["R"])
        if self.verif:
            Vl = [task_residuals(s, best["model"], e)[0] for e in self.verif]
            V = np.vstack(Vl)
            v_rms = np.sqrt((V ** 2).mean(axis=0))
            honest += Vl
            self.log("verification", "rms", np.round(v_rms / self.sd, 4).tolist(),
                     "alone", round(pooled_upper(s, Vl, self.floor, self.sd), 4))
        est_in = pooled_upper(s, honest, self.floor, self.sd)
        final = fit_model(s, best["state"], self.episodes + self.verif,
                          None if self.floor is None else self.floor["within"], self.seed,
                          self.mode != "no_edge", prior=self.prior)
        spread_in, spread_out = self.spread(final, best["state"])
        edge_up = best["crit"]["edge_upper"]
        est_out = max(est_in, spread_out, edge_up if edge_up is not None else 0.0)
        if self.mode == "no_edge":
            est_out = est_in
        self.log("spread of refits", "inside", round(spread_in, 4), "outside", round(spread_out, 4),
                 "edge", None if edge_up is None else round(edge_up, 4))
        rows_h = np.vstack(honest)
        low_in, _ = excess_bounds(s, np.sqrt((rows_h ** 2).mean(axis=0)), len(rows_h), self.floor, self.sd)
        claim_in = bool(est_in <= SUFFICIENT_IN)
        claim_out = bool(claim_in and est_out <= SUFFICIENT_OUT)
        reason_in = None if claim_in else ("noise_limited" if float(low_in.mean()) <= SUFFICIENT_IN else "contradicted")
        if claim_out:
            reason_out = None
        elif not claim_in:
            reason_out = reason_in
        elif edge_up is not None and edge_up > SUFFICIENT_OUT:
            reason_out = "contradicted"          # runs into the edge disagree with a law fitted away from it
        else:
            reason_out = "not_identified"        # refits that explain the lab equally well part ways outside
        claims = {"inside": claim_in, "outside": claim_out, "reason_inside": reason_in, "reason_outside": reason_out}
        sufficient = bool(claim_in and claim_out)
        self.final, self.best = final, best
        answers = self.answers(final, best, confounded)
        design = self.design(final, best) if s.man["objective"] is not None else None
        unexplained = [k for k, v in best["crit"]["signature"].items() if v >= SIGNATURE_MIN]
        if est_out > SUFFICIENT_OUT and est_in <= SUFFICIENT_IN:
            unexplained.append("extrapolation")
        self.log("declare", "sufficient" if sufficient else "insufficient", claims, "est_in", round(est_in, 4),
                 "est_out", round(est_out, 4), "unexplained", unexplained)
        if sufficient and self.library is not None:
            self.library.store(s, final)         # only knowledge that passed its own checks is kept
        return {"predict": final.predict, "answers": answers, "design": design, "claims": claims,
                "n_eval": self.n_eval, "reused": bool(self.prior is not None and best["state"] == self.prior["state"]),
                "declared": "sufficient" if sufficient else "insufficient",
                "expected_inside": est_in, "expected_outside": est_out,
                "state": best["state"], "unexplained": unexplained,
                "laws": final.describe(), "spent": self.lab.spent, "trace": self.trace}

    def spread(self, final, state):
        """How far do refits on part of the runs move the predictions, inside the lab and in
        the deployment range? Laws that the lab data do not pin down disagree out there."""
        s = self.spec
        rng = np.random.default_rng(self.seed + 77)
        eps = self.episodes + self.verif
        nv = None if self.floor is None else self.floor["within"]
        alts = []
        for b in range(3):
            idx = np.sort(rng.permutation(len(eps))[: max(4, int(round(0.75 * len(eps))))])
            try:
                alts.append(fit_model(s, state, [eps[i] for i in idx], nv, self.seed + 100 + b, self.mode != "no_edge"))
            except Exception:
                pass
        if not alts:
            return 0.0, 0.0
        base = [e for e in eps if e["tag"] != "log"]
        k = s.k if s.T > 1 else 0
        any_ext = bool(s.ext_lo.any() or s.ext_hi.any())
        acc = {"in": [], "out": []}
        for _ in range(40 if s.T > 1 else 150):
            ep = base[int(rng.integers(len(base)))]
            hu, hy = ep["u"][:k], ep["y"][:k]
            for part in ("in", "out"):
                fu = piecewise(rng, s.T - k, s.lo, s.hi)
                if part == "out" and any_ext:
                    for _ in range(50):
                        fu = piecewise(rng, s.T - k, s.dlo, s.dhi)
                        if np.any((fu < s.lo) | (fu > s.hi)):
                            break
                try:
                    p0 = final.predict(hu, hy, fu)
                    acc[part].append(np.mean([(a.predict(hu, hy, fu) - p0) ** 2 for a in alts], axis=(0, 1)))
                except Exception:
                    pass
        out = []
        for part in ("in", "out"):
            out.append(float(np.mean(np.sqrt(np.mean(acc[part], axis=0)) / self.sd)) if acc[part] else 0.0)
        return out[0], out[1]

    # ---- answers to the questionnaire

    def answers(self, model, best, confounded):
        s = self.spec
        rng = np.random.default_rng(self.seed + 99)
        eff = np.zeros((s.m, s.p))
        mem = 0.0
        base_eps = [e for e in self.episodes if e["tag"] != "log"][:40]
        for ep in base_eps:
            k = s.k if s.T > 1 else 0
            hu, hy = ep["u"][:k], ep["y"][:k]
            fu = piecewise(rng, s.T - k, s.dlo, s.dhi)
            try:
                p0 = model.predict(hu, hy, fu)
            except Exception:
                continue
            for i in range(s.m):
                alt = fu.copy()
                alt[:, i] = piecewise(rng, s.T - k, s.dlo[i:i + 1], s.dhi[i:i + 1])[:, 0]
                eff[i] = np.maximum(eff[i], np.abs(model.predict(hu, hy, alt) - p0).max(axis=0) / self.sd)
            if s.T > 1 and len(fu) > 1:
                alt = piecewise(rng, s.T - k, s.lo, s.hi)
                alt[-1] = fu[-1]
                mem = max(mem, float((np.abs(model.predict(hu, hy, alt)[-1] - p0[-1]) / self.sd).max()))
        ans = {"edges": {s.names[i]: {s.obs[j]: bool(eff[i, j] >= EFFECT_MIN) for j in range(s.p)}
                         for i in range(s.m)}}
        ans["memory"] = bool(s.T > 1 and mem >= EFFECT_MIN)
        hidden = False
        if self.floor is not None and s.T > 1:
            hidden = bool((np.sqrt(self.floor["between"]) / self.sd).max() >= 0.07
                          and (self.floor["between"] > 0.5 * self.floor["within"]).any())
        elif s.T == 1 and s.p >= 2:
            R = np.vstack([task_residuals(s, model, e)[0] for e in self.episodes if e["tag"] != "log"])
            cm = np.corrcoef(R.T)
            hidden = bool(len(R) >= 30 and np.abs(cm[~np.eye(s.p, dtype=bool)]).max() > 0.35)
        ans["hidden_variation"] = hidden
        ans["logs_confounded"] = bool(confounded) if confounded is not None else False
        ans["regime_switch"] = self._switch(model)
        ans["false_claims"] = [False] * len(s.man["claims"])
        self.effects = eff
        return ans

    def _switch(self, model):
        """A threshold term counts only when it carries a material share of the law."""
        s = self.spec
        X, Y, _, _ = stack(s, model.feats, [e for e in self.episodes if e["tag"] != "log"][:300])
        for j, m in enumerate(model.sym):
            if m.kind != "atoms":
                if m.has_switch():
                    return True
                continue
            D = m.design(X)
            for c, term, col in zip(m.coef[1:], m.terms, D.T[1:]):
                if any(sr.is_switch(fam, p) for (_, fam, p) in term) and abs(c) * col.std() >= 0.1 * (Y[:, j].std() + 1e-12):
                    return True
        return False

    # ---- the design target: search on the model, not on the world

    def design(self, model, best):
        s, ob = self.spec, self.spec.man["objective"]
        rng = np.random.default_rng(self.seed + 5)
        idx = {o: j for j, o in enumerate(s.obs)}
        margin = best["crit"]["rms"] * self.sd
        open_loop = model
        if model.state["feedback"] and s.T > 1:
            st = dict(model.state, feedback=False, hist=True)
            open_loop = fit_model(s, st, self.episodes + self.verif, None, self.seed, False)

        def plan_of(th):
            if s.T == 1:
                return th[None, :s.m]
            c = np.sort(np.clip(th[:2], 0, 1))
            b = [0, int(round(c[0] * s.T)), int(round(c[1] * s.T)), s.T]
            seq = np.zeros((s.T, s.m))
            for g in range(3):
                seq[b[g]:b[g + 1]] = th[2 + g * s.m: 2 + (g + 1) * s.m]
            return seq

        def clip(th):
            th = th.copy()
            if s.T == 1:
                return np.clip(th, s.dlo, s.dhi)
            th[:2] = np.clip(th[:2], 0, 1)
            for g in range(3):
                th[2 + g * s.m: 2 + (g + 1) * s.m] = np.clip(th[2 + g * s.m: 2 + (g + 1) * s.m], s.dlo, s.dhi)
            return th

        def value(th):
            seq = plan_of(th)
            y = open_loop.predict(np.zeros((0, s.m)), np.zeros((0, s.p)), seq)
            for o, lim in ob["limits"].items():
                if y[:, idx[o]].max() > lim - 1.5 * margin[idx[o]]:
                    return -np.inf
            series = sum(wt * y[:, idx[o]] for o, wt in ob["weights"].items())
            return float(series[-1] if ob["at"] == "final" else series.mean())

        def draw():
            if s.T == 1:
                return rng.uniform(s.dlo, s.dhi)
            return np.concatenate([rng.uniform(0, 1, 2)] + [rng.uniform(s.dlo, s.dhi) for _ in range(3)])

        best_th, best_v = None, -np.inf
        for _ in range(1500):
            th = draw()
            v = value(th)
            if v > best_v:
                best_th, best_v = th, v
        if best_th is None:
            return ((s.lo + s.hi) / 2)[None, :].tolist()
        scale = (s.dhi - s.dlo) if s.T == 1 else np.concatenate([[0.2, 0.2]] + [s.dhi - s.dlo] * 3)
        step = 0.15
        for i in range(600):
            th = clip(best_th + rng.normal(0, step, len(best_th)) * scale)
            v = value(th)
            if v > best_v:
                best_th, best_v = th, v
            elif i % 100 == 99:
                step *= 0.6
        return plan_of(best_th).tolist()


# ------------------------------------------------------------------ a control arm of another kind

class Interpolator:
    """Black-box arm: distance-weighted neighbours on controls, recent controls and the last reading."""

    def __init__(self, lab, seed=0):
        self.lab, self.spec, self.rng = lab, Spec(lab.manual()), np.random.default_rng(seed)

    def run(self):
        s = self.spec
        eps = []
        while self.lab.remaining() >= s.T:
            eps.append(run_plan(self.lab, plan_episode(self.rng, s, "any"), "any"))
        ys = np.vstack([e["y"] for e in eps])
        ysd = ys.std(axis=0) + 1e-12

        def feats(u, yprev, t):
            f = [(u[t] - s.lo) / s.w]
            if s.T > 1:
                f.append((u[max(t - 1, 0)] - s.lo) / s.w)
                f.append((u[max(t - 2, 0)] - s.lo) / s.w)
                f.append(yprev / ysd)
                f.append([t / s.T])
            return np.concatenate(f)

        X, Y = [], []
        for e in eps:
            for t in range(1 if s.T > 1 else 0, len(e["u"])):
                X.append(feats(e["u"], e["y"][t - 1] if s.T > 1 else None, t))
                Y.append(e["y"][t])
        X, Y = np.asarray(X), np.asarray(Y)
        kk = min(8, len(X))

        def one(q):
            d2 = ((X - q) ** 2).sum(axis=1)
            i = np.argpartition(d2, kk - 1)[:kk]
            w = 1.0 / (d2[i] + 1e-6)
            return (Y[i] * w[:, None]).sum(axis=0) / w.sum()

        def predict(hu, hy, fu):
            hu = np.asarray(hu, float).reshape(-1, s.m)
            fu = np.asarray(fu, float).reshape(-1, s.m)
            hy = np.asarray(hy, float).reshape(-1, s.p)
            u = np.vstack([hu, fu])
            k = len(hu)
            last = hy[-1] if k else None
            out = []
            for t in range(k, len(u)):
                last = one(feats(u, last, t))
                out.append(last)
            return np.asarray(out)

        ans = {"edges": {c: {o: True for o in s.obs} for c in s.names}, "memory": s.T > 1,
               "hidden_variation": False, "logs_confounded": False, "regime_switch": False,
               "false_claims": [False] * len(s.man["claims"])}
        return {"predict": predict, "answers": ans, "design": None, "declared": "sufficient",
                "claims": {"inside": True, "outside": True, "reason_inside": None, "reason_outside": None},
                "n_eval": 0, "reused": False,
                "expected_inside": 0.0, "expected_outside": 0.0, "state": {"interpolator": True},
                "unexplained": [], "laws": {}, "spent": self.lab.spent, "trace": []}
