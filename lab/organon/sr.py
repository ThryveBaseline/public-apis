"""ORGANON symbolic kinds: sparse atom pursuit, rational laws, evolved expressions.

Every fitter takes a list of `Var` (one per input, each with a lab range) and a
matrix of raw inputs, and returns a model with `.predict(X)` and `.describe()`.
Numpy only.
"""
import math

import numpy as np


# ------------------------------------------------------------------ helpers

def nelder_mead(f, x0, step, maxiter=300, tol=1e-10):
    x0 = np.asarray(x0, float)
    n = len(x0)
    if n == 0:
        return x0, f(x0)
    sim = np.vstack([x0] + [x0 + np.eye(n)[i] * step[i] for i in range(n)])
    fs = np.array([f(p) for p in sim])
    for _ in range(maxiter):
        order = np.argsort(fs)
        sim, fs = sim[order], fs[order]
        if abs(fs[-1] - fs[0]) <= tol * (abs(fs[0]) + tol):
            break
        c = sim[:-1].mean(axis=0)
        xr = c + (c - sim[-1])
        fr = f(xr)
        if fr < fs[0]:
            xe = c + 2 * (c - sim[-1])
            fe = f(xe)
            sim[-1], fs[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < fs[-2]:
            sim[-1], fs[-1] = xr, fr
        else:
            xc = c + 0.5 * (sim[-1] - c)
            fc = f(xc)
            if fc < fs[-1]:
                sim[-1], fs[-1] = xc, fc
            else:
                sim[1:] = sim[0] + 0.5 * (sim[1:] - sim[0])
                fs[1:] = [f(p) for p in sim[1:]]
    i = int(np.argmin(fs))
    return sim[i], fs[i]


def lstsq(A, y):
    scale = np.sqrt((A ** 2).mean(axis=0)) + 1e-12
    coef, *_ = np.linalg.lstsq(A / scale, y, rcond=1e-10)
    return coef / scale


class Var:
    """One input with the range experiments covered. `z` is 0..1 on that range.

    `s` keeps the physical origin when the quantity cannot be negative, so that
    power laws and saturation curves have the right zero.
    """

    def __init__(self, name, lo, hi, nonneg=None):
        self.name, self.lo, self.hi = name, float(lo), float(hi)
        self.w = max(self.hi - self.lo, 1e-12)
        self.nonneg = (self.lo >= 0.0) if nonneg is None else nonneg
        self.ref = max(abs(self.hi), 1e-12)

    def z(self, x):
        return (x - self.lo) / self.w

    def s(self, x):
        return x / self.ref if self.nonneg else (x - self.lo) / self.w


def _pos(v):
    return np.maximum(v, 1e-6)


# family: (function of (view, *params), parameter grid, view, bounds per parameter)
FAMILIES = {
    "lin":   (lambda v: v, [()], "z", []),
    "pow":   (lambda v, a: _pos(v) ** a, [(-1.0,), (-0.5,), (0.5,), (1.5,), (2.0,), (3.0,)], "s", [(-3, 4)]),
    "log":   (lambda v, c: np.log(_pos(v) + c), [(0.02,), (0.2,), (1.0,)], "s", [(0.01, 5)]),
    "sat":   (lambda v, k: _pos(v) / (_pos(v) + k), [(0.05,), (0.15,), (0.4,), (1.0,), (2.5,)], "s", [(0.01, 20)]),
    "hill":  (lambda v, k, n: _pos(v) ** n / (_pos(v) ** n + k ** n),
              [(0.2, 2.0), (0.5, 2.0), (0.9, 2.0), (0.2, 4.0), (0.5, 4.0), (0.9, 4.0)], "s", [(0.02, 5), (1.2, 8)]),
    "decay": (lambda v, t: np.exp(-np.clip(v / t, -30, 30)), [(0.1,), (0.25,), (0.6,), (1.5,)], "s", [(0.03, 10)]),
    "grow":  (lambda v, t: np.exp(np.clip(v / t, -30, 30)), [(0.3,), (0.7,)], "s", [(0.1, 10)]),
    "inv":   (lambda v, k: 1.0 / (_pos(v) + k), [(0.05,), (0.2,), (0.6,), (2.0,)], "s", [(0.03, 20)]),
    "arrh":  (lambda v, k: np.exp(-np.clip(k / _pos(v), 0, 60)), [(0.3,), (1.0,), (3.0,)], "s", [(0.02, 30)]),
    "peak":  (lambda v, t: _pos(v) * np.exp(-np.clip(v / t, -30, 30)), [(0.15,), (0.35,), (0.8,)], "s", [(0.03, 10)]),
    "sig":   (lambda v, c, w: 1.0 / (1.0 + np.exp(-np.clip((v - c) / w, -30, 30))),
              [(0.3, 0.05), (0.5, 0.05), (0.7, 0.05), (0.3, 0.15), (0.5, 0.15), (0.7, 0.15)], "z", [(-0.2, 1.2), (0.01, 1)]),
    "above": (lambda v, c: np.maximum(v - c, 0.0), [(0.15,), (0.3,), (0.45,), (0.6,), (0.75,)], "z", [(-0.2, 1.2)]),
    "below": (lambda v, c: np.maximum(c - v, 0.0), [(0.25,), (0.4,), (0.55,), (0.7,), (0.85,)], "z", [(-0.2, 1.2)]),
    "step":  (lambda v, c: (v > c).astype(float), [(0.2,), (0.35,), (0.5,), (0.65,), (0.8,)], "z", [(0.02, 0.98)]),
    "bump":  (lambda v, c, w: np.exp(-((v - c) / w) ** 2),
              [(0.2, 0.2), (0.5, 0.2), (0.8, 0.2), (0.35, 0.4), (0.65, 0.4)], "z", [(-0.3, 1.3), (0.05, 2)]),
}
SWITCH_FAMILIES = ("above", "below", "step", "sig")


def atom_column(var, x, fam, params):
    fn, _, view, bounds = FAMILIES[fam]
    p = [min(max(v, b[0]), b[1]) for v, b in zip(params, bounds)]
    return fn(var.z(x) if view == "z" else var.s(x), *p)


def is_switch(fam, p):
    """An atom with an abrupt change at a threshold inside the range."""
    return (fam in ("above", "below", "step") or (fam == "sig" and p[1] < 0.06)) and 0.05 < p[0] < 0.95


class AtomModel:
    """y = c0 + sum_k c_k * prod(atoms of term k)."""

    kind = "atoms"

    def __init__(self, variables, terms, coef):
        self.vars, self.terms, self.coef = variables, terms, np.asarray(coef, float)

    def design(self, X):
        cols = [np.ones(len(X))]
        for term in self.terms:
            c = np.ones(len(X))
            for (j, fam, params) in term:
                c = c * atom_column(self.vars[j], X[:, j], fam, params)
            cols.append(c)
        return np.column_stack(cols)

    def predict(self, X):
        X = np.atleast_2d(np.asarray(X, float))
        return self.design(X) @ self.coef

    def used(self):
        return sorted({j for term in self.terms for (j, _, _) in term})

    def has_switch(self):
        return any(is_switch(fam, p) for term in self.terms for (_, fam, p) in term)

    def size(self):
        return 1 + sum(len(t) + sum(len(p) for (_, _, p) in t) for t in self.terms)

    def describe(self):
        parts = ["%.4g" % self.coef[0]]
        for c, term in zip(self.coef[1:], self.terms):
            fs = "*".join("%s(%s%s)" % (fam, self.vars[j].name,
                                         "".join(";%.3g" % v for v in p)) for (j, fam, p) in term)
            parts.append("%+.4g*%s" % (c, fs))
        return " ".join(parts)


def _ebic(rss, n, k, n_cand, gamma):
    return n * math.log(max(rss / n, 1e-300)) + k * math.log(n) + 2.0 * gamma * k * math.log(max(n_cand, 2))


def full_bic(model, X, y, noise_var=None):
    """BIC that also charges for the parameters inside atoms; never rewards fitting below the noise."""
    r = y - model.predict(X)
    n = len(y)
    k = len(model.coef) + sum(len(p) for term in model.terms for (_, _, p) in term)
    return n * math.log(max(float(r @ r) / n, noise_var or 0.0, 1e-300)) + k * math.log(n)


SMOOTH = ("lin", "pow")
SHARP = ("lin", "above", "below", "step", "sig")


def fit_portfolio(variables, X, y, noise_var=None, allow=None, max_terms=8, every=False):
    """Greedy selection is brittle, so it is run under four different biases and the result
    with the best full BIC is kept: any shape; any shape with atoms charged for their own
    parameters; smooth shapes only; thresholds and lines only."""
    cands = [fit_atoms(variables, X, y, noise_var=noise_var, allow=allow, max_terms=max_terms),
             fit_atoms(variables, X, y, noise_var=noise_var, allow=allow, max_terms=max_terms, charge=True),
             fit_atoms(variables, X, y, noise_var=noise_var, allow=allow, max_terms=max_terms, charge=True,
                       families=SMOOTH),
             fit_atoms(variables, X, y, noise_var=noise_var, allow=allow, max_terms=max_terms, charge=True,
                       families=SHARP)]
    if every:
        return cands
    return min(cands, key=lambda m: full_bic(m, X, y, noise_var))


def _drop_duplicates(model, X, y):
    """Refinement can drive two terms onto the same curve; keep one of them."""
    D = model.design(X)
    keep, Q = [], np.ones((len(X), 1)) / math.sqrt(len(X))
    for i in range(1, D.shape[1]):
        c = D[:, i]
        r = c - Q @ (Q.T @ c)
        if r @ r > 1e-7 * (c @ c + 1e-300):
            keep.append(i - 1)
            Q = np.column_stack([Q, r / (np.linalg.norm(r) + 1e-300)])
    if len(keep) == len(model.terms):
        return model
    m = AtomModel(model.vars, [model.terms[i] for i in keep], np.zeros(len(keep) + 1))
    m.coef = lstsq(m.design(X), y)
    return m


def fit_atoms(variables, X, y, max_terms=8, max_order=3, gamma=1.0, allow=None, refine=True, families=None,
              noise_var=None, charge=False):
    """Forward selection of product terms over parametrised atoms, scored by extended BIC."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n, d = X.shape
    allow = list(range(d)) if allow is None else list(allow)
    fams = list(FAMILIES) if families is None else list(families)
    atoms, cols = [], []
    for j in allow:
        for fam in fams:
            for params in FAMILIES[fam][1]:
                c = atom_column(variables[j], X[:, j], fam, params)
                if np.all(np.isfinite(c)) and c.std() > 1e-9 * (abs(c).mean() + 1e-12):
                    atoms.append((j, fam, params))
                    cols.append(c)
    if not atoms:
        return AtomModel(variables, [], [y.mean()])
    A = np.column_stack(cols)
    avar = np.array([a[0] for a in atoms])
    apar = np.array([len(a[2]) if charge else 0 for a in atoms], float)   # an atom's own parameters are paid for
    terms, tcols = [], []
    Q = np.ones((n, 1)) / math.sqrt(n)
    resid = y - y.mean()
    rss = float(resid @ resid)
    n_cand = A.shape[1]
    path = [(_ebic(rss, n, 1, n_cand, gamma), 0)]
    max_terms = max(1, min(max_terms, n // 10))
    for _ in range(max_terms):
        if noise_var is not None and rss / n <= noise_var:
            break
        best = (-np.inf, None, None)
        blocks = [(None, A, np.ones(A.shape[1], bool))]
        for ti, term in enumerate(terms):
            if len(term) < max_order:
                mask = ~np.isin(avar, [a[0] for a in term])
                if mask.any():
                    blocks.append((ti, tcols[ti][:, None] * A[:, mask], mask))
        for ti, C, mask in blocks:
            Cp = C - Q @ (Q.T @ C)
            nrm = (Cp ** 2).sum(axis=0)
            ok = nrm > 1e-8 * ((C ** 2).sum(axis=0) + 1e-300)
            gain = np.where(ok, (resid @ Cp) ** 2 / np.maximum(nrm, 1e-300), 0.0)
            worth = n * np.log(rss / np.maximum(rss - gain, 1e-300 + 1e-12 * rss)) - apar[mask] * math.log(n)
            worth = np.where(gain > 0, worth, -np.inf)
            i = int(np.argmax(worth))
            if worth[i] > best[0] or best[2] is None and gain[i] > 0:
                best = (float(worth[i]), ti, int(np.flatnonzero(mask)[i]))
        if best[1] is None and best[2] is None:
            break
        _, ti, ai = best
        term = [atoms[ai]] if ti is None else list(terms[ti]) + [atoms[ai]]
        col = A[:, ai] if ti is None else tcols[ti] * A[:, ai]
        terms.append(term)
        tcols.append(col)
        q = col - Q @ (Q.T @ col)
        q /= np.linalg.norm(q) + 1e-300
        Q = np.column_stack([Q, q])
        resid = resid - q * (q @ resid)
        rss = float(resid @ resid)
        n_par = sum(len(p) for term in terms for (_, _, p) in term) if charge else 0
        path.append((_ebic(rss, n, len(terms) + 1, n_cand, gamma) + n_par * math.log(n), len(terms)))
        if len(path) >= 4 and path[-1][0] > path[-3][0] and path[-2][0] > path[-3][0]:
            break
    k = min(path)[1]
    terms = terms[:k]
    model = AtomModel(variables, terms, np.zeros(k + 1))
    model.coef = lstsq(model.design(X), y)
    if refine and terms:
        model = _refine_atoms(model, X, y)
        model = _drop_duplicates(model, X, y)
        model = _prune_atoms(model, X, y, n_cand, gamma)
    return model


def _refine_atoms(model, X, y):
    slots = [(ti, ai, pi) for ti, term in enumerate(model.terms) for ai, (_, fam, p) in enumerate(term)
             for pi in range(len(p))]
    if not slots or len(slots) > 14:
        return model
    x0 = np.array([model.terms[ti][ai][2][pi] for ti, ai, pi in slots], float)

    def build(x):
        terms = [list(t) for t in model.terms]
        for v, (ti, ai, pi) in zip(x, slots):
            j, fam, p = terms[ti][ai]
            b = FAMILIES[fam][3][pi]
            p = list(p)
            p[pi] = float(min(max(v, b[0]), b[1]))
            terms[ti][ai] = (j, fam, tuple(p))
        return AtomModel(model.vars, terms, model.coef)

    def loss(x):
        m = build(x)
        D = m.design(X)
        if not np.all(np.isfinite(D)):
            return 1e300
        r = y - D @ lstsq(D, y)
        return float(r @ r)

    x, _ = nelder_mead(loss, x0, 0.15 * (np.abs(x0) + 0.1), maxiter=60 * len(x0))
    m = build(x)
    m.coef = lstsq(m.design(X), y)
    r0 = y - model.design(X) @ model.coef
    r1 = y - m.design(X) @ m.coef
    return m if r1 @ r1 < r0 @ r0 else model


def _prune_atoms(model, X, y, n_cand, gamma):
    n = len(y)

    def score(m):
        r = y - m.design(X) @ m.coef
        return _ebic(float(r @ r), n, len(m.terms) + 1, n_cand, gamma)

    cur, cur_s = model, score(model)
    improved = True
    while improved and cur.terms:
        improved = False
        for i in range(len(cur.terms)):
            m = AtomModel(cur.vars, cur.terms[:i] + cur.terms[i + 1:], np.zeros(len(cur.terms)))
            m.coef = lstsq(m.design(X), y)
            s = score(m)
            if s < cur_s:
                cur, cur_s, improved = m, s, True
                break
    return cur


# ------------------------------------------------------------------ rational laws

class RationalModel:
    """y = P(s) / (1 + q . s), P a sparse polynomial of degree <= 2, q >= 0."""

    kind = "rational"

    def __init__(self, variables, idx, monos, pcoef, q):
        self.vars, self.idx, self.monos = variables, list(idx), monos
        self.pcoef, self.q = np.asarray(pcoef, float), np.asarray(q, float)

    def _s(self, X):
        return np.column_stack([self.vars[j].s(X[:, j]) for j in self.idx])

    @staticmethod
    def _mono(S, monos):
        return np.column_stack([np.prod(S[:, list(m)], axis=1) if m else np.ones(len(S)) for m in monos])

    def predict(self, X):
        X = np.atleast_2d(np.asarray(X, float))
        S = np.maximum(self._s(X), 0.0)
        return (self._mono(S, self.monos) @ self.pcoef) / (1.0 + S @ self.q)

    def used(self):
        keep = set()
        for m, c in zip(self.monos, self.pcoef):
            if abs(c) > 0:
                keep |= {self.idx[i] for i in m}
        keep |= {self.idx[i] for i, v in enumerate(self.q) if v > 1e-6}
        return sorted(keep)

    def has_switch(self):
        return False

    def size(self):
        return len(self.monos) + int((self.q > 1e-6).sum())

    def describe(self):
        def nm(m):
            return "*".join(self.vars[self.idx[i]].name for i in m) or "1"
        num = " ".join("%+.4g*%s" % (c, nm(m)) for c, m in zip(self.pcoef, self.monos))
        den = "1" + "".join("%+.4g*%s" % (v, self.vars[self.idx[i]].name) for i, v in enumerate(self.q) if v > 1e-6)
        return "(%s) / (%s)   [inputs scaled by their upper lab bound]" % (num, den)


def fit_rational(variables, X, y, allow=None, gamma=1.0):
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    idx = [j for j in (range(X.shape[1]) if allow is None else allow) if variables[j].nonneg]
    if not idx or len(idx) > 6:
        return None
    d, n = len(idx), len(y)
    monos = [()] + [(i,) for i in range(d)] + [(i, j) for i in range(d) for j in range(i, d)]
    proto = RationalModel(variables, idx, monos, np.zeros(len(monos)), np.zeros(d))
    S = np.maximum(proto._s(X), 0.0)
    M = RationalModel._mono(S, monos)

    def solve(qraw, keep):
        den = 1.0 + S @ (qraw ** 2)
        A = M[:, keep] / den[:, None]
        c = lstsq(A, y)
        r = y - A @ c
        return float(r @ r), c

    keep = list(range(len(monos)))
    q, _ = nelder_mead(lambda v: solve(v, keep)[0], np.full(d, 0.3), np.full(d, 0.5), maxiter=80 * d)
    n_cand = len(monos) + d
    best = None
    while True:
        rss, c = solve(q, keep)
        k = len(keep) + int(((q ** 2) > 1e-6).sum())
        s = _ebic(rss, n, k, n_cand, gamma)
        if best is not None and s >= best[0]:
            break
        best = (s, list(keep), c.copy(), q.copy())
        if len(keep) <= 1:
            break
        trials = []
        for i in range(len(keep)):
            kk = keep[:i] + keep[i + 1:]
            trials.append((solve(q, kk)[0], kk))
        keep = min(trials, key=lambda t: t[0])[1]
        q, _ = nelder_mead(lambda v: solve(v, keep)[0], q, np.full(d, 0.2), maxiter=40 * d)
    _, keep, c, q = best
    return RationalModel(variables, idx, [monos[i] for i in keep], c, q ** 2)


# ------------------------------------------------------------------ evolved expressions

_BIN = {
    "add": lambda a, b: a + b,
    "sub": lambda a, b: a - b,
    "mul": lambda a, b: a * b,
    "div": lambda a, b: a / np.where(np.abs(b) < 1e-6, 1e-6, b),
    "max": lambda a, b: np.maximum(a, b),
    "min": lambda a, b: np.minimum(a, b),
}
_UN = {
    "exp": lambda a: np.exp(np.clip(a, -30, 30)),
    "log": lambda a: np.log(np.abs(a) + 1e-9),
    "sqrt": lambda a: np.sqrt(np.abs(a)),
    "tanh": lambda a: np.tanh(a),
    "sq": lambda a: a * a,
    "neg": lambda a: -a,
}


def _ev(t, S, c):
    k = t[0]
    if k == "x":
        return S[:, t[1]]
    if k == "c":
        return np.full(len(S), c[t[1]])
    if k in _BIN:
        return _BIN[k](_ev(t[1], S, c), _ev(t[2], S, c))
    return _UN[k](_ev(t[1], S, c))


def _size(t):
    return 1 if t[0] in ("x", "c") else 1 + sum(_size(a) for a in t[1:])


def _consts(t, out):
    if t[0] == "c":
        out.append(t[1])
    elif t[0] != "x":
        for a in t[1:]:
            _consts(a, out)
    return out


def _renumber(t, consts, new):
    if t[0] == "c":
        new.append(consts[t[1]])
        return ("c", len(new) - 1)
    if t[0] == "x":
        return t
    return (t[0],) + tuple(_renumber(a, consts, new) for a in t[1:])


def _rand_tree(rng, d, depth, consts):
    if depth <= 0 or rng.random() < 0.25:
        if rng.random() < 0.7:
            return ("x", int(rng.integers(d)))
        consts.append(float(rng.normal(0, 1.5)))
        return ("c", len(consts) - 1)
    if rng.random() < 0.7:
        op = list(_BIN)[int(rng.integers(len(_BIN)))]
        return (op, _rand_tree(rng, d, depth - 1, consts), _rand_tree(rng, d, depth - 1, consts))
    op = list(_UN)[int(rng.integers(len(_UN)))]
    return (op, _rand_tree(rng, d, depth - 1, consts))


def _paths(t, p=()):
    out = [p]
    if t[0] not in ("x", "c"):
        for i, a in enumerate(t[1:], 1):
            out += _paths(a, p + (i,))
    return out


def _get(t, p):
    for i in p:
        t = t[i]
    return t


def _set(t, p, new):
    if not p:
        return new
    return t[:p[0]] + (_set(t[p[0]], p[1:], new),) + t[p[0] + 1:]


class ExprModel:
    """a + b * expr(s), with expr an evolved tree over scaled inputs."""

    kind = "evolved"

    def __init__(self, variables, idx, tree, consts, a, b):
        self.vars, self.idx, self.tree = variables, list(idx), tree
        self.consts, self.a, self.b = list(consts), float(a), float(b)

    def _S(self, X):
        return np.column_stack([self.vars[j].s(X[:, j]) for j in self.idx])

    def predict(self, X):
        X = np.atleast_2d(np.asarray(X, float))
        v = _ev(self.tree, self._S(X), self.consts)
        return self.a + self.b * np.nan_to_num(v, nan=0.0, posinf=1e12, neginf=-1e12)

    def used(self):
        def walk(t, out):
            if t[0] == "x":
                out.add(self.idx[t[1]])
            elif t[0] != "c":
                for a in t[1:]:
                    walk(a, out)
            return out
        return sorted(walk(self.tree, set()))

    def has_switch(self):
        def walk(t):
            return t[0] in ("max", "min") or (t[0] not in ("x", "c") and any(walk(a) for a in t[1:]))
        return walk(self.tree)

    def size(self):
        return _size(self.tree)

    def describe(self):
        def s(t):
            if t[0] == "x":
                return self.vars[self.idx[t[1]]].name
            if t[0] == "c":
                return "%.4g" % self.consts[t[1]]
            return "%s(%s)" % (t[0], ", ".join(s(a) for a in t[1:]))
        return "%.4g %+.4g * %s   [inputs scaled]" % (self.a, self.b, s(self.tree))


def fit_evolved(variables, X, y, allow=None, seed=0, pop=500, gens=60, max_size=25, seeds=()):
    """Tree search with linear scaling, tournament selection and constant tuning."""
    rng = np.random.default_rng(seed)
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    idx = list(range(X.shape[1])) if allow is None else list(allow)
    proto = ExprModel(variables, idx, ("x", 0), [], 0, 1)
    S = proto._S(X)
    d, n = S.shape[1], len(y)
    yc = y - y.mean()
    syy = float(yc @ yc) + 1e-300

    def fitness(tree, consts):
        with np.errstate(all="ignore"):
            v = _ev(tree, S, consts)
        if not np.all(np.isfinite(v)):
            return 1e300, 0.0, 0.0
        vc = v - v.mean()
        svv = float(vc @ vc)
        if svv < 1e-18:
            return syy, float(y.mean()), 0.0
        b = float(vc @ yc) / svv
        a = float(y.mean() - b * v.mean())
        r = yc - b * vc
        return float(r @ r), a, b

    def tune(tree, consts, f, tries):
        consts = list(consts)
        for _ in range(tries):
            if not consts:
                break
            c2 = list(consts)
            i = int(rng.integers(len(c2)))
            c2[i] = c2[i] * (1 + rng.normal(0, 0.2)) + rng.normal(0, 0.05)
            f2 = fitness(tree, c2)[0]
            if f2 < f:
                consts, f = c2, f2
        return consts, f

    def make(tree, consts):
        new = []
        tree = _renumber(tree, consts, new)
        return tree, new

    people = []
    for t, c in seeds:
        people.append(make(t, c))
    while len(people) < pop:
        c = []
        t = _rand_tree(rng, d, int(rng.integers(1, 4)), c)
        people.append(make(t, c))
    fits = [fitness(t, c)[0] for t, c in people]
    front = {}

    def note(t, c, f):
        k = _size(t)
        if k <= max_size and (k not in front or f < front[k][0]):
            front[k] = (f, t, list(c))

    for (t, c), f in zip(people, fits):
        note(t, c, f)

    def pick():
        i = rng.integers(pop, size=4)
        return people[min(i, key=lambda j: fits[j] * (1 + 0.004 * _size(people[j][0])))]

    for _ in range(gens):
        nxt, nfit = [], []
        elite = int(np.argmin(fits))
        nxt.append(people[elite])
        nfit.append(fits[elite])
        while len(nxt) < pop:
            t, c = pick()
            r = rng.random()
            if r < 0.55:
                t2, c2 = pick()
                off = len(c)
                donor = _get(t2, _paths(t2)[int(rng.integers(len(_paths(t2))))])

                def shift(u):
                    if u[0] == "c":
                        return ("c", u[1] + off)
                    if u[0] == "x":
                        return u
                    return (u[0],) + tuple(shift(a) for a in u[1:])
                ps = _paths(t)
                child = _set(t, ps[int(rng.integers(len(ps)))], shift(donor))
                cc = list(c) + list(c2)
            elif r < 0.8:
                cc = list(c)
                sub = _rand_tree(rng, d, int(rng.integers(0, 3)), cc)
                ps = _paths(t)
                child = _set(t, ps[int(rng.integers(len(ps)))], sub)
            else:
                child, cc = t, [v * (1 + rng.normal(0, 0.3)) + rng.normal(0, 0.1) for v in c]
            if _size(child) > max_size:
                child, cc = t, list(c)
            child, cc = make(child, cc)
            f = fitness(child, cc)[0]
            if f < 1e299 and cc and rng.random() < 0.3:
                cc, f = tune(child, cc, f, 4)
            nxt.append((child, cc))
            nfit.append(f)
            note(child, cc, f)
        people, fits = nxt, nfit
    best = None
    for k in sorted(front):
        f, t, c = front[k]
        c, f = tune(t, c, f, 40)
        if c and len(c) <= 6:
            c2, f2 = nelder_mead(lambda v, t=t: fitness(t, list(v))[0], np.array(c),
                                 0.2 * (np.abs(np.array(c)) + 0.1), maxiter=60 * len(c))
            if f2 < f:
                c, f = list(c2), float(f2)
        score = n * math.log(max(f / n, 1e-300)) + 2.0 * (k + 2) * math.log(n)
        if best is None or score < best[0]:
            best = (score, t, c)
    _, t, c = best
    _, a, b = fitness(t, c)
    return ExprModel(variables, idx, t, c, a, b)


# ------------------------------------------------------------------ evolved term structures

def _atom_pool(variables, X, allow, families=None):
    fams = list(FAMILIES) if families is None else list(families)
    pool = []
    for j in allow:
        for fam in fams:
            for params in FAMILIES[fam][1]:
                c = atom_column(variables[j], X[:, j], fam, params)
                if np.all(np.isfinite(c)) and c.std() > 1e-9 * (abs(c).mean() + 1e-12):
                    pool.append((j, fam, params))
    return pool


def _score_terms(variables, terms, X, y, n_cand, gamma, fit=None, test=None):
    """Extended BIC of a term set. With `fit` and `test` row masks the coefficients are
    solved on the `fit` rows and the error is taken on the `test` rows."""
    m = AtomModel(variables, terms, np.zeros(len(terms) + 1))
    D = m.design(X)
    if not np.all(np.isfinite(D)):
        return 1e300, m
    k = 1 + len(terms) + sum(len(t) - 1 for t in terms) * 0.5
    if fit is None:
        m.coef = lstsq(D, y)
        r = y - D @ m.coef
        return _ebic(float(r @ r), len(y), k, n_cand, gamma), m
    m.coef = lstsq(D[fit], y[fit])
    r = y[test] - D[test] @ m.coef
    r_in = y[fit] - D[fit] @ m.coef
    nt = int(test.sum())
    rss = float(r @ r) + float(r_in @ r_in) * nt / max(int(fit.sum()), 1)
    return _ebic(rss, nt, k, n_cand, gamma), m


def fit_product(variables, X, y, allow=None, gamma=1.0, sweeps=3):
    """y = c0 + c * prod_i g_i(x_i): one atom per input, found by alternating search."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    allow = list(range(X.shape[1])) if allow is None else list(allow)
    pool = _atom_pool(variables, X, allow)
    if not pool:
        return AtomModel(variables, [], [y.mean()])
    by_var = {j: [a for a in pool if a[0] == j] for j in allow}
    cols = {a: atom_column(variables[a[0]], X[:, a[0]], a[1], a[2]) for a in pool}
    n = len(y)
    yc = y - y.mean()
    chosen = {}

    def gain_of(prod):
        pc = prod - prod.mean(axis=0)
        return (yc @ pc) ** 2 / np.maximum((pc ** 2).sum(axis=0), 1e-300)

    for _ in range(sweeps):
        for j in allow:
            others = np.ones(n)
            for jj, a in chosen.items():
                if jj != j:
                    others = others * cols[a]
            C = np.column_stack([cols[a] for a in by_var[j]] + [np.ones(n)]) * others[:, None]
            g = gain_of(C)
            i = int(np.argmax(g))
            if i == len(by_var[j]):
                chosen.pop(j, None)
            else:
                chosen[j] = by_var[j][i]
    if not chosen:
        return AtomModel(variables, [], [y.mean()])
    term = [chosen[j] for j in sorted(chosen)]
    best = None
    cur = list(term)
    while cur:
        s, m = _score_terms(variables, [cur], X, y, len(pool), gamma)
        m = _refine_atoms(m, X, y)
        s = _score_terms(variables, m.terms, X, y, len(pool), gamma)[0]
        if best is None or s < best[0]:
            best = (s, m)
        if len(cur) == 1:
            break
        trials = [(_score_terms(variables, [cur[:i] + cur[i + 1:]], X, y, len(pool), gamma)[0], i)
                  for i in range(len(cur))]
        i = min(trials)[1]
        cur = cur[:i] + cur[i + 1:]
    return best[1]


def evolve_terms(variables, X, y, allow=None, seeds=(), seed=0, pop=80, gens=50, max_terms=5,
                 max_order=3, gamma=1.0, families=None, fit=None, test=None):
    """Evolutionary search over sets of product terms. Coefficients are solved, not evolved."""
    rng = np.random.default_rng(seed)
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    allow = list(range(X.shape[1])) if allow is None else list(allow)
    pool = _atom_pool(variables, X, allow, families)
    if not pool:
        return AtomModel(variables, [], [y.mean()])
    n_cand = len(pool)

    def rand_atom(exclude=()):
        for _ in range(20):
            a = pool[int(rng.integers(len(pool)))]
            if a[0] not in exclude:
                return a
        return None

    def jitter(a):
        j, fam, p = a
        if not p:
            return a
        b = FAMILIES[fam][3]
        p = tuple(float(min(max(v * math.exp(rng.normal(0, 0.3)) + rng.normal(0, 0.02), lo), hi))
                  for v, (lo, hi) in zip(p, b))
        return (j, fam, p)

    def mutate(g):
        g = [list(t) for t in g]
        r = rng.random()
        if not g or r < 0.12:
            a = rand_atom()
            if a is not None and len(g) < max_terms:
                g.append([a])
        elif r < 0.22 and len(g) > 1:
            g.pop(int(rng.integers(len(g))))
        else:
            t = g[int(rng.integers(len(g)))]
            i = int(rng.integers(len(t)))
            r2 = rng.random()
            if r2 < 0.35:
                t[i] = jitter(t[i])
            elif r2 < 0.6:
                a = rand_atom([b[0] for k, b in enumerate(t) if k != i])
                if a is not None:
                    t[i] = a
            elif r2 < 0.8 and len(t) < max_order:
                a = rand_atom([b[0] for b in t])
                if a is not None:
                    t.append(a)
            elif len(t) > 1:
                t.pop(i)
            else:
                t[i] = jitter(t[i])
        return g

    def cross(a, b):
        child = [list(t) for t in a if rng.random() < 0.6] + [list(t) for t in b if rng.random() < 0.4]
        return child[:max_terms] or [list(a[0])]

    def score(g):
        return _score_terms(variables, g, X, y, n_cand, gamma, fit, test)[0]

    people = [[list(t) for t in s] for s in seeds if s]
    while len(people) < pop:
        people.append([[rand_atom()] for _ in range(int(rng.integers(1, 3)))])
    fits = [score(g) for g in people]
    for _ in range(gens):
        order = np.argsort(fits)
        nxt = [people[order[0]], people[order[1]]]
        nfit = [fits[order[0]], fits[order[1]]]
        while len(nxt) < pop:
            i = min(rng.integers(pop, size=3), key=lambda k: fits[k])
            g = people[i]
            if rng.random() < 0.3:
                k = min(rng.integers(pop, size=3), key=lambda q: fits[q])
                g = cross(g, people[k])
            g = mutate(g)
            nxt.append(g)
            nfit.append(score(g))
        people, fits = nxt, nfit
    best = None
    for i in np.argsort(fits)[:3]:
        s, m = _score_terms(variables, people[i], X, y, n_cand, gamma, fit, test)
        if fit is None:
            m = _refine_atoms(m, X, y)
            m = _prune_atoms(m, X, y, n_cand, gamma)
            s = _score_terms(variables, m.terms, X, y, n_cand, gamma)[0]
        if best is None or s < best[0]:
            best = (s, m)
    m = best[1]
    m.coef = lstsq(m.design(X), y)
    return m
