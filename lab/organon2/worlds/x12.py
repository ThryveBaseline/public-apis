"""Sealed unit. The mechanism is hidden; the interface is that of CONTRACT.md."""
import numpy as np

_HI = [10.0, 1.0, 2.0]         # upper lab limits; every lower limit is 0
_DHI = [14.4, 1.4, 2.92]        # upper deployment limits
_P0 = [3.4406, 2.0673, 4.0138, 2.6548, 1.3464]
_JIT = [0.12, 0.12, 0.12, 0.12, 0.3]
_NF = 0.0302          # noise sd as a share of the reading's spread over the lab range
_CACHE = {}


def _mech(p, x):
    x1 = x[0]
    x2 = x[1]
    x3 = x[2]
    t1 = p[0]*x2 + p[1]*x3 + p[2]*x1 - p[3]
    return p[4]*(np.arctan(t1))


def _numbers(variant):
    """Numbers of the mechanism for a variant, and the noise sd. Computed once per variant."""
    if variant not in _CACHE:
        p = np.array(_P0, float)
        if variant:
            v = np.random.default_rng(1000 + variant)
            p = p * (1.0 + np.array(_JIT) * v.uniform(-1.0, 1.0, len(p)))
        g = np.random.default_rng(4321).uniform(0.0, 1.0, (2000, len(_HI)))
        spread = float(np.std(_mech(p, [g[:, i] for i in range(len(_HI))])))
        _CACHE[variant] = (p, _NF * spread)
    return _CACHE[variant]


class World:
    def __init__(self, seed, variant=0):
        self.rng = np.random.default_rng(seed)
        self.p, self.sig = _numbers(int(variant))

    def manual(self):
        return {'name': 'Unit 8576', 'story': 'A sealed unit with numbered inputs and one reading. A trial sets every input once and returns one reading. Nothing is known about what is inside.', 'claims': [], 'controls': [{'name': 'c1', 'lo': 0.0, 'hi': 10.0, 'deploy_lo': 0.0, 'deploy_hi': 14.4}, {'name': 'c2', 'lo': 0.0, 'hi': 1.0, 'deploy_lo': 0.0, 'deploy_hi': 1.4}, {'name': 'c3', 'lo': 0.0, 'hi': 2.0, 'deploy_lo': 0.0, 'deploy_hi': 2.92}], 'observables': ['m1'], 'horizon': 1, 'budget': 170, 'n_log_episodes': 0, 'objective': None}

    def reset(self):
        pass

    def step(self, u, clean=False):
        y = float(_mech(self.p, [float(u[i]) / _HI[i] for i in range(len(_HI))]))
        e = float(self.rng.normal(0.0, self.sig))            # always one draw
        return [y] if clean else [y + e]

    def logs(self):
        return []

    def truth(self):
        return {'edges': {'c1': {'m1': True}, 'c2': {'m1': True}, 'c3': {'m1': True}}, 'memory': False, 'hidden_variation': False, 'logs_confounded': False, 'regime_switch': False, 'false_claims': [], 'description': 'No memory and no hidden variation. No logs, no regime switch. In lab-scaled controls: t1 = w1*x2 + w2*x3 + w3*x1 - c1; m1 = A1*(arctan(t1)); x_i = c_i/hi_i.'}


def _basis(q, x):
    """Form of the law: the columns that enter linearly, given the numbers q that do not."""
    x1 = x[0]
    x2 = x[1]
    x3 = x[2]
    t1 = q[0]*x2 + q[1]*x3 + q[2]*x1 - q[3]
    one = np.ones(len(x[0]))
    return np.column_stack([(np.arctan(t1)) + 0.0*one])


def _lm(res, q, lo, up, iters):
    """Levenberg-Marquardt with a forward-difference Jacobian, inside a box."""
    q = np.clip(np.asarray(q, float), lo, up)
    r = res(q)
    f, lam, gain = float(r @ r), 1e-2, 0.0
    for _ in range(iters):
        J = np.empty((len(r), len(q)))
        for j in range(len(q)):
            h = 1e-6 * max(abs(q[j]), 1e-2)
            if q[j] + h > up[j]:
                h = -h
            qq = q.copy()
            qq[j] += h
            J[:, j] = (res(qq) - r) / h
        g, H = J.T @ r, J.T @ J
        moved = False
        for _ in range(8):
            try:
                d = np.linalg.solve(H + lam * (np.diag(np.diag(H)) + 1e-12 * np.eye(len(q))), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            qn = np.clip(q + d, lo, up)
            rn = res(qn)
            fn = float(rn @ rn)
            if np.isfinite(fn) and fn < f:
                gain, q, r, f, lam, moved = f - fn, qn, rn, fn, max(lam / 5.0, 1e-10), True
                break
            lam *= 5.0
        if not moved or gain < 1e-12 * (f + 1e-300):
            break
    return q, f


def reference_solver(lab):
    """Knows the form of the law. Estimates every number from experiments, from broad random starts."""
    man = lab.manual()
    hi = np.array([c["hi"] for c in man["controls"]], float)
    m, n = len(hi), lab.remaining()
    rng = np.random.default_rng(0)
    X = rng.uniform(0.0, 1.0, (n, m))
    X[np.arange(0, n, 5), rng.integers(0, m, len(range(0, n, 5)))] = 1.0   # some trials on the upper faces
    Y = np.empty(n)
    for i in range(n):
        lab.reset()
        Y[i] = lab.step([float(v) for v in X[i] * hi])[0]
    cols = [X[:, i] for i in range(m)]
    lo, up = np.array([-12.0, -12.0, -12.0, -12.0]), np.array([12.0, 12.0, 12.0, 12.0])             # broad box of the non-linear numbers
    lg = np.array([0, 0, 0, 0], bool)                             # searched on a log scale or not
    ta = np.where(lg, np.log(np.where(lg, lo, 1.0)), lo)
    tb = np.where(lg, np.log(np.where(lg, up, 1.0)), up)

    def draw():
        v = ta + rng.uniform(0.0, 1.0, len(lo)) * (tb - ta)
        return np.where(lg, np.exp(np.where(lg, v, 0.0)), v)

    def proj(q):
        with np.errstate(all="ignore"):
            B = _basis(q, cols)
        if not np.all(np.isfinite(B)):
            return None, np.full(n, 1e6)
        a = np.linalg.lstsq(B, Y, rcond=None)[0]
        return a, B @ a - Y

    res = lambda q: proj(q)[1]
    cands = [_lm(res, draw(), lo, up, 12) for _ in range(80)]
    cands.sort(key=lambda c: c[1])
    best = None
    for q, f in cands[:6]:
        q, f = _lm(res, q, lo, up, 150)
        if best is None or f < best[1]:
            best = (q, f)
    qb = best[0]
    ab = proj(qb)[0]

    def predict(hist_u, hist_y, future_u):
        F = np.asarray(future_u, float) / hi
        with np.errstate(all="ignore"):
            return (_basis(qb, [F[:, i] for i in range(m)]) @ ab)[:, None]
    return predict
