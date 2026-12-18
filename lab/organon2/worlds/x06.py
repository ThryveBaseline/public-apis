"""Sealed unit. The mechanism is hidden; the interface is that of CONTRACT.md."""
import numpy as np

_HI = [2.0, 2.0]         # upper lab limits; every lower limit is 0
_DHI = [3.0, 3.14]        # upper deployment limits
_P0 = [2.1571, 0.69746, 0.40082, 0.50864, 0.4228, 3.4312, 0.020097, 1.0194]
_JIT = [0.1, 0.12, 0.15, 0.15, 0.1, 0.3, 0.1, 0.1]
_NF = 0.0469          # noise sd as a share of the reading's spread over the lab range
_CACHE = {}

_T = 14
_IZ0, _IZ1 = 6, 7


def _start(p, z):
    return z


def _advance(p, z, s, x):
    x1 = x[0]
    x2 = x[1]
    drv = (x1**p[0]/(p[1]**p[0] + x1**p[0]))
    s = s + p[2]*(drv - s)
    return s, p[5]*((s/(p[3] + s))*(x2**p[4]))


def _numbers(variant):
    """Numbers of the mechanism for a variant, and the noise sd. Computed once per variant."""
    if variant not in _CACHE:
        p = np.array(_P0, float)
        if variant:
            v = np.random.default_rng(2000 + variant)
            p = p * (1.0 + np.array(_JIT) * v.uniform(-1.0, 1.0, len(p)))
        g = np.random.default_rng(4321)
        n, m = 200, len(_HI)
        x = np.zeros((n, _T, m))
        for i in range(n):                                   # piecewise-constant inputs over the lab range
            t = 0
            while t < _T:
                d = int(g.integers(1, max(3, _T // 4) + 1))
                x[i, t:t + d] = g.uniform(0.0, 1.0, m)
                t += d
        z = g.uniform(p[_IZ0], p[_IZ1], n)
        s = _start(p, z) + 0.0 * z
        ys = []
        for t in range(_T):
            s, y = _advance(p, z, s, [x[:, t, i] for i in range(m)])
            ys.append(y)
        _CACHE[variant] = (p, _NF * float(np.std(ys)))
    return _CACHE[variant]


class World:
    def __init__(self, seed, variant=0):
        self.rng = np.random.default_rng(seed)
        self.p, self.sig = _numbers(int(variant))
        self.z = 0.5 * (self.p[_IZ0] + self.p[_IZ1])
        self.s = _start(self.p, self.z)

    def manual(self):
        return {'name': 'Unit 7520', 'story': 'A sealed unit with numbered inputs and one reading. A run lasts a fixed number of steps. The inputs may be changed at every step and each step returns one reading. Nothing is known about what is inside.', 'claims': [], 'controls': [{'name': 'c1', 'lo': 0.0, 'hi': 2.0, 'deploy_lo': 0.0, 'deploy_hi': 3.0}, {'name': 'c2', 'lo': 0.0, 'hi': 2.0, 'deploy_lo': 0.0, 'deploy_hi': 3.14}], 'observables': ['m1'], 'horizon': 14, 'budget': 420, 'n_log_episodes': 0, 'objective': None}

    def reset(self):
        self.z = float(self.rng.uniform(self.p[_IZ0], self.p[_IZ1]))   # hidden, one draw per run
        self.s = _start(self.p, self.z)

    def step(self, u, clean=False):
        self.s, y = _advance(self.p, self.z, self.s, [float(u[i]) / _HI[i] for i in range(len(_HI))])
        e = float(self.rng.normal(0.0, self.sig))            # always one draw
        return [float(y)] if clean else [float(y) + e]

    def logs(self):
        return []

    def truth(self):
        return {'edges': {'c1': {'m1': True}, 'c2': {'m1': True}}, 'memory': True, 'hidden_variation': True, 'logs_confounded': False, 'regime_switch': False, 'false_claims': [], 'description': 'One hidden state s carries memory. z is drawn once per reset and is the initial state. No logs, no regime switch. In lab-scaled controls: z ~ uniform[z1, z2] at reset; s0 = z; each step: drv = (x1**n1/(K1**n1 + x1**n1)); s = s + a1*(drv - s); m1 = A1*((s/(K2 + s))*(x2**n2)); x_i = c_i/hi_i.'}


def _sim(q, z, X):
    """Form of the mechanism for a batch of runs. X is (runs, steps, controls), lab-scaled; z is the hidden draw."""
    s = z + 0.0 * z
    out = np.empty(X.shape[:2])
    for t in range(X.shape[1]):
        x1 = X[:, t, 0]
        x2 = X[:, t, 1]
        drv = (x1**q[0]/(q[1]**q[0] + x1**q[0]))
        s = s + q[2]*(drv - s)
        out[:, t] = q[5]*((s/(q[3] + s))*(x2**q[4]))
    return out


def reference_solver(lab):
    """Knows the form of the mechanism. Estimates every number from experiments, from broad random starts."""
    man = lab.manual()
    hi = np.array([c["hi"] for c in man["controls"]], float)
    m, T = len(hi), man["horizon"]
    E = lab.remaining() // T
    rng = np.random.default_rng(0)
    X, Y = np.zeros((E, T, m)), np.zeros((E, T))
    for e in range(E):
        t = 0
        while t < T:                                         # piecewise-constant inputs
            d = int(rng.integers(1, max(3, T // 4) + 1))
            X[e, t:t + d] = rng.uniform(0.0, 1.0, m)
            t += d
        lab.reset()
        for t in range(T):
            Y[e, t] = lab.step([float(v) for v in X[e, t] * hi])[0]
    lo, up = np.array([0.5, 0.03, 0.02, 0.02, 0.1, -1000000000.0]), np.array([10.0, 5.0, 0.98, 10.0, 6.0, 1000000000.0])             # broad box of the shared numbers
    lg = np.array([1, 1, 0, 1, 1, 0], bool)
    nq = len(lo)
    zlo, zup = -1.0, 3.0                                       # box of the hidden draw
    ta = np.where(lg, np.log(np.where(lg, lo, 1.0)), lo)
    tb = np.where(lg, np.log(np.where(lg, up, 1.0)), up)

    def draw():
        v = ta + rng.uniform(0.0, 1.0, nq) * (tb - ta)
        return np.where(lg, np.exp(np.where(lg, v, 0.0)), v)

    def run(q, z, U):
        with np.errstate(all="ignore"):
            out = _sim(q, z, U)
        return np.where(np.isfinite(out), out, 1e6)

    def start(q):
        """First guess of the hidden draw of every run, given the shared numbers."""
        q = q.copy()
        q[5] = 1.0
        ZG = np.linspace(-0.2, 2.0, 23)
        H = run(q, np.tile(ZG, E), np.repeat(X, len(ZG), axis=0)).reshape(E, len(ZG), T)
        num, den = (H * Y[:, None, :]).sum(2), np.maximum((H * H).sum(2), 1e-12)
        j = np.argmax(num * num / den, axis=1)
        for _ in range(2):
            Hs = H[np.arange(E), j]
            amp = float((Y * Hs).sum() / max(float((Hs * Hs).sum()), 1e-12))
            j = np.argmin(((amp * H - Y[:, None, :]) ** 2).sum(2), axis=1)
        q[5] = amp
        return q, ZG[j]

    def fit(q, z, iters):
        """Levenberg-Marquardt on the shared numbers and one hidden draw per run."""
        r = run(q, z, X) - Y
        f, lam, gain = float((r * r).sum()), 1e-2, 0.0
        for _ in range(iters):
            Jq = np.empty((E, T, nq))
            for j in range(nq):
                h = 1e-6 * max(abs(q[j]), 1e-2)
                if q[j] + h > up[j]:
                    h = -h
                qq = q.copy()
                qq[j] += h
                Jq[:, :, j] = (run(qq, z, X) - Y - r) / h
            hz = 1e-6 * np.maximum(np.abs(z), 1e-2)
            Dz = (run(q, z + hz, X) - Y - r) / hz[:, None]
            A = np.einsum("eti,etj->ij", Jq, Jq)
            Bm = np.einsum("eti,et->ei", Jq, Dz)
            C = (Dz * Dz).sum(1)
            gq, gz = np.einsum("eti,et->i", Jq, r), (Dz * r).sum(1)
            moved = False
            for _ in range(8):
                Cd = C * (1.0 + lam) + 1e-12
                W = Bm / Cd[:, None]
                S = A + lam * (np.diag(np.diag(A)) + 1e-12 * np.eye(nq)) - W.T @ Bm
                try:
                    dq = np.linalg.solve(S, -gq + W.T @ gz)
                except np.linalg.LinAlgError:
                    lam *= 10.0
                    continue
                dz = (-gz - Bm @ dq) / Cd
                qn, zn = np.clip(q + dq, lo, up), np.clip(z + dz, zlo, zup)
                rn = run(qn, zn, X) - Y
                fn = float((rn * rn).sum())
                if np.isfinite(fn) and fn < f:
                    gain, q, z, r, f, lam, moved = f - fn, qn, zn, rn, fn, max(lam / 5.0, 1e-10), True
                    break
                lam *= 5.0
            if not moved or gain < 1e-10 * (f + 1e-300):
                break
        return q, z, f

    cands = []
    for _ in range(30):
        q, z = start(draw())
        cands.append(fit(q, z, 10))
    cands.sort(key=lambda c: c[2])
    best = None
    for q, z, f in cands[:4]:
        q, z, f = fit(q, z, 100)
        if best is None or f < best[2]:
            best = (q, z, f)
    qb, zb, fb = best
    s2 = max(fb / max(E * T - nq - E, 1), 1e-12)             # noise variance, from the residuals
    mu, tau = float(np.mean(zb)), float(np.std(zb)) + 1e-9   # spread of the hidden draw seen in the lab
    span = float(zb.max() - zb.min()) + 1e-9
    ZC = np.linspace(zb.min() - 0.5 * span, zb.max() + 0.5 * span, 201)

    def predict(hist_u, hist_y, future_u):
        hu, fu = np.asarray(hist_u, float) / hi, np.asarray(future_u, float) / hi
        y = np.asarray(hist_y, float)[:, 0]
        k = len(hu)
        out = run(qb, ZC, np.repeat(hu[None], len(ZC), axis=0))
        cost = ((out - y[None, :]) ** 2).sum(1) / s2 + ((ZC - mu) / tau) ** 2
        j = int(np.argmin(cost))
        zh = ZC[j]
        if 0 < j < len(ZC) - 1:
            den = cost[j - 1] - 2.0 * cost[j] + cost[j + 1]
            if den > 0:
                zh = ZC[j] + 0.5 * (cost[j - 1] - cost[j + 1]) / den * (ZC[1] - ZC[0])
        full = run(qb, np.array([zh]), np.vstack([hu, fu])[None])
        return full[0, k:][:, None]
    return predict
