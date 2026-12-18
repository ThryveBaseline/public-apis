"""World C: a tempering lehr for quillon ribbon. One coil per episode, twenty stations per coil."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.variant = int(variant)
        self.rng = np.random.default_rng(self.seed)
        pv = np.random.default_rng(6300 + self.variant)

        def j(w):
            return float(pv.uniform(1.0 - w, 1.0 + w)) if self.variant else 1.0

        self.alpha = 0.40 * j(0.20)      # share of the gap to the power setting closed per step
        self.x_idle = 0.25 * j(0.30)     # core heat of a ribbon entering the zone
        self.T0 = 300.0 * j(0.10)        # pyrometer reading at zero core heat
        self.Ts = 600.0 * j(0.15)        # pyrometer units per unit of core heat
        self.th0 = 0.72 + (float(pv.uniform(-0.04, 0.04)) if self.variant else 0.0)   # onset, clean coil
        self.tau = 0.22 * j(0.30)        # how far a fully dirty coil lowers the onset
        self.xi = 0.15 * j(0.30)         # how far full flux raises the onset
        self.r = 0.60 * j(0.30)          # share of sound glass spoiled per step per unit of excess heat
        self.b0 = 1.0 * j(0.30)          # haze of a clean, unspoiled coil
        self.b1 = 1.2 * j(0.30)          # extra haze of a fully dirty coil
        self.b2 = 0.5 * j(0.30)          # tint from full flux
        self.g = 4.0 * j(0.30)           # fully spoiled glass shows (1 + g) times its own baseline haze
        self.K = 50.0 * j(0.30)          # temper per unit core heat at unlimited mist
        self.Km = 0.40 * j(0.30)         # mist rate giving half of that
        self.psi = 0.60 * j(0.25)        # share of temper lost in fully spoiled glass
        self.z = 0.5
        self.x = self.x_idle
        self.phi = 0.0
        self.pipe = [0.0, 0.0]
        self._logs = None

    def manual(self):
        return {
            "name": "Quillon ribbon lehr",
            "story": "A ribbon of quillon glass is drawn from a coil through a heated zone and "
                     "then past a mist curtain. Flux can be metered onto the ribbon at the feed "
                     "end, some way ahead of the zone. Each run uses a fresh coil and lasts twenty "
                     "stations. At every station the operator sets zone power, mist rate and flux "
                     "feed. A pyrometer looks at the ribbon in the zone; after the curtain a haze "
                     "meter and a temper gauge read the ribbon. The archive holds earlier runs on "
                     "this line. The line will later be allowed more zone power than the test "
                     "cell permits.",
            "claims": [
                "Mist rate has no influence on haze.",
                "Haze brought on by running the zone hot fades again once the zone is run cool.",
                "With flux off, every coil begins to haze at the same pyrometer reading.",
            ],
            "controls": [
                {"name": "zone_power", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.25},
                {"name": "mist_rate", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
                {"name": "flux_feed", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["pyrometer", "haze", "temper"],
            "horizon": 20,
            "budget": 600,
            "n_log_episodes": 24,
            "objective": {"weights": {"temper": 1.0}, "at": "final", "limits": {"haze": 3.2}},
        }

    def reset(self):
        self.z = float(self.rng.uniform(0.0, 1.0))    # hidden: how dirty this coil is
        self.x = self.x_idle
        self.phi = 0.0
        self.pipe = [0.0, 0.0]

    def step(self, u, clean=False):
        q, m, f = [float(v) for v in u]
        f_here = self.pipe[0]                         # flux metered two steps ago reaches the zone now
        self.pipe = [self.pipe[1], f]
        self.x = self.x + self.alpha * (q - self.x)
        onset = self.th0 - self.tau * self.z + self.xi * f_here
        self.phi = self.phi + self.r * max(0.0, self.x - onset) * (1.0 - self.phi)
        pyro = self.T0 + self.Ts * self.x
        haze = (self.b0 + self.b1 * self.z) * (1.0 + self.g * self.phi) + self.b2 * f_here
        temper = self.K * self.x * m / (m + self.Km) * (1.0 - self.psi * self.phi)
        e = self.rng.normal(0.0, 1.0, 3)              # always three draws
        if clean:
            return [pyro, haze, temper]
        return [float(pyro + 6.0 * e[0]), float(haze + (0.04 + 0.025 * haze) * e[1]),
                float(temper + 0.5 * e[2])]

    def logs(self):
        if self._logs is None:
            w = World(seed=self.seed * 7919 + 303, variant=self.variant)
            r = np.random.default_rng(self.seed * 104729 + 13)
            man = self.manual()
            T, n = man["horizon"], man["n_log_episodes"]
            out, tries = [], 0
            while len(out) < n:
                tries += 1
                w.reset()
                us, ys = [], []
                u = [0.0, 0.0, 0.0]
                for t in range(T):
                    hop = r.uniform(0.0, 1.0, 4)
                    if t == 0 or hop[0] < 0.3:
                        u = [float(0.15 + 0.80 * hop[1]), float(hop[2]), float(hop[3])]
                    us.append(list(u))
                    ys.append(w.step(u))
                # Only coils that passed final inspection were filed: the ribbon had to leave about as
                # clear as it entered (a tenth more haze, plus an allowance for flux tint).
                passed = ys[-1][1] <= 1.10 * ys[0][1] + 0.6 * self.b2
                if passed or tries > 60 * n:          # the second test only guards against an endless loop
                    out.append({"u": us, "y": ys})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "zone_power": {"pyrometer": True, "haze": True, "temper": True},
                "mist_rate": {"pyrometer": False, "haze": False, "temper": True},
                "flux_feed": {"pyrometer": False, "haze": True, "temper": True},
            },
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": True,
            "regime_switch": True,
            "false_claims": [False, True, True],
            "description": (
                "Hidden per coil: dirtiness z ~ U(0, 1). Hidden states: core heat x (starts at x_idle), "
                "spoiled share phi (starts at 0, never decreases), and a two-step flux line. Each step: "
                "x <- x + alpha * (power - x) (thermal lag); flux metered two steps earlier arrives; "
                "onset = th0 - tau * z + xi * flux_arrived; phi <- phi + r * max(0, x - onset) * (1 - phi), "
                "so spoiling starts abruptly once core heat passes an onset that is lower for dirty coils "
                "and higher under flux, and it is irreversible. Readings: pyrometer = T0 + Ts * x; "
                "haze = (b0 + b1 * z) * (1 + g * phi) + b2 * flux_arrived (the haze of an unspoiled coil "
                "reveals its dirtiness and hence its onset; spoiling multiplies that baseline, so a dirty "
                "coil also hazes more per spoiled share; noise grows with haze); "
                "temper = K * x * mist / (mist + Km) * (1 - psi * phi), so spoiled glass holds less temper. "
                "Mist touches only temper. Flux never touches the pyrometer; it tints the haze reading two "
                "steps later and, by delaying spoiling, changes haze and temper. The archive was run with settings "
                "drawn by lot, but only coils that passed final inspection were filed (final haze no more "
                "than a tenth above the first reading, plus a tint allowance). In it, hot runs are clean "
                "coils that did not spoil, so power looks harmless or even beneficial for haze: selection "
                "on the outcome. Claim 1 (mist does "
                "not move haze) is true; claim 2 (haze fades on cooling) is false; claim 3 (same onset "
                "reading for every coil) is false."),
        }


# ---------------------------------------------------------------- reference solver

def _lm(fun, p0, n_iter=80):
    """Levenberg-Marquardt with a forward-difference Jacobian."""
    p = np.array(p0, float)
    r = fun(p)
    f = float(r @ r)
    lam = 1e-2
    for _ in range(n_iter):
        Jm = np.empty((len(r), len(p)))
        for i in range(len(p)):
            h = 1e-5 * max(1.0, abs(p[i]))
            q = p.copy()
            q[i] += h
            Jm[:, i] = (fun(q) - r) / h
        g = Jm.T @ r
        Hm = Jm.T @ Jm
        moved, gain = False, 0.0
        for _ in range(12):
            try:
                dp = np.linalg.solve(Hm + lam * (np.diag(np.diag(Hm)) + 1e-12 * np.eye(len(p))), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            q = p + dp
            rq = fun(q)
            fq = float(rq @ rq)
            if np.all(np.isfinite(rq)) and fq < f:
                gain = f - fq
                p, r, f = q, rq, fq
                lam = max(lam / 3.0, 1e-10)
                moved = True
                break
            lam *= 4.0
        if not moved or gain < 1e-10 * max(f, 1e-30):
            break
    return p, f


def _golden(cost, a, b, n=40):
    for _ in range(n):
        c1 = b - 0.618 * (b - a)
        c2 = a + 0.618 * (b - a)
        if cost(c1) < cost(c2):
            b = c2
        else:
            a = c1
    return 0.5 * (a + b)


def _heat(alpha, x0, Q):
    """Core heat for a stack of power sequences Q (episodes, steps) under a first-order lag."""
    x = np.full(Q.shape[0], float(x0))
    out = np.empty(Q.shape)
    for t in range(Q.shape[1]):
        x = x + alpha * (Q[:, t] - x)
        out[:, t] = x
    return out


def _arrived(Fd):
    """Flux that reaches the zone at each step: what was metered two steps earlier."""
    out = np.zeros(Fd.shape)
    out[:, 2:] = Fd[:, :-2]
    return out


def _haze(h, beta, X, FH):
    """Haze and spoiled share for a stack of episodes. h = (A, Bc, xi, r, b2, g); beta = baseline
    haze per episode; X = core heat, FH = flux arrived, both (episodes, steps)."""
    A, Bc, xi, r, b2, g = h
    beta = np.asarray(beta, float)
    phi = np.zeros(X.shape[0])
    out = np.empty(X.shape)
    share = np.empty(X.shape)
    for t in range(X.shape[1]):
        onset = A - Bc * beta + xi * FH[:, t]
        phi = phi + np.clip(r * np.maximum(0.0, X[:, t] - onset), 0.0, 1.0) * (1.0 - phi)
        out[:, t] = beta * (1.0 + g * phi) + b2 * FH[:, t]
        share[:, t] = phi
    return out, share


def reference_solver(lab):
    """Knows the form of the lehr model. Every number comes from its own experiments.
    The archive is left out: nothing vouches for how its runs were chosen."""
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    span = hi - lo
    rng = np.random.default_rng(61)
    n_cool = 4
    cool = lo[0] + 0.15 * span[0]
    plans = []
    # slow climbs of zone power at a fixed flux level, then a hot hold
    for fl in (0.0, 0.0, 0.5, 1.0, 1.0, 0.5):
        seq = np.empty((T, 3))
        seq[:, 0] = cool
        top = rng.uniform(0.85, 1.0)
        for t in range(n_cool, T):
            seq[t, 0] = lo[0] + span[0] * min(top, 0.30 + 0.065 * (t - n_cool + 1))
        seq[:, 2] = lo[2] + span[2] * fl
        plans.append(seq)
    # a jump to a fixed level, held
    for lev in (0.65, 0.8, 0.9, 1.0):
        seq = np.empty((T, 3))
        seq[:, 0] = cool
        seq[n_cool:, 0] = lo[0] + span[0] * lev
        seq[:, 2] = lo[2] + span[2] * rng.uniform(0.0, 1.0)
        plans.append(seq)
    # irregular runs
    for _ in range(6):
        seq = np.empty((T, 3))
        t = 0
        while t < T:
            d = int(rng.integers(1, 6))
            seq[t:t + d] = rng.uniform(lo, hi)
            t += d
        seq[:n_cool, 0] = cool
        plans.append(seq)
    for seq in plans:                                 # mist wanders on every run
        t = 0
        while t < T:
            d = int(rng.integers(1, 5))
            seq[t:t + d, 1] = rng.uniform(lo[1], hi[1])
            t += d
    E = len(plans)
    U = np.asarray(plans)
    Y = np.empty((E, T, 3))
    for e in range(E):
        lab.reset()
        for t in range(T):
            Y[e, t] = lab.step(U[e, t])
    Q, Mi, FH = U[:, :, 0], U[:, :, 1], _arrived(U[:, :, 2])

    # 1. pyrometer: lag share and entry heat
    def pyro_fit(alpha):
        Lg = _heat(alpha, 0.0, Q)
        dec = np.tile((1.0 - alpha) ** np.arange(1, T + 1), (E, 1))
        Xm = np.column_stack([np.ones(E * T), dec.ravel(), Lg.ravel()])
        c, *_ = np.linalg.lstsq(Xm, Y[:, :, 0].ravel(), rcond=None)
        return float(np.sum((Xm @ c - Y[:, :, 0].ravel()) ** 2)), c

    grid = np.linspace(0.05, 0.95, 46)
    i = int(np.argmin([pyro_fit(a)[0] for a in grid]))
    alpha = _golden(lambda a: pyro_fit(a)[0], grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)])
    c = pyro_fit(alpha)[1]
    T0, Ts = float(c[0]), float(c[2])
    x0 = float(c[1] / c[2])
    X = _heat(alpha, x0, Q)

    # 2. haze: starting values read off the cool start and the first sign of spoiling
    Hz = Y[:, :, 1]
    beta0 = Hz[:, :2].mean(axis=1)
    s_base = float(np.std(Hz[:, 1] - Hz[:, 0]) / np.sqrt(2.0)) + 1e-6
    num = np.sum((Hz[:, 2:n_cool] - beta0[:, None]) * FH[:, 2:n_cool])
    b2 = float(num / max(np.sum(FH[:, 2:n_cool] ** 2), 1e-9))
    Ex = Hz - beta0[:, None] - b2 * FH
    thr = 6.0 * s_base + 0.03 * np.abs(Hz)
    rows, rhs = [], []
    for e in range(E):
        hit = None
        for t in range(n_cool, T - 1):
            if Ex[e, t] > thr[e, t] and Ex[e, t + 1] > thr[e, t + 1]:
                hit = t
                break
        if hit is not None:
            xa, xb = X[e, hit - 1], X[e, hit]
            rows.append([1.0, -beta0[e], FH[e, hit]])
            rhs.append(0.5 * (xa + xb) if xb > xa else xb)
    if len(rows) >= 4:
        c, *_ = np.linalg.lstsq(np.asarray(rows), np.asarray(rhs), rcond=None)
        A0, Bc0, xi0 = float(c[0]), float(max(c[1], 0.0)), float(max(c[2], 0.0))
    else:
        A0, Bc0, xi0 = float(np.median(X)), 0.0, 0.0
    exmax = float(max((Ex / np.maximum(beta0[:, None], 1e-6)).max(), 0.2))

    def unpack(p):
        return (p[0], p[1], p[2], np.exp(p[3]), p[4], np.exp(p[5])), p[6:]

    def resid(p, W):
        h, beta = unpack(p)
        return ((_haze(h, beta, X, FH)[0] - Hz) * W).ravel()

    W = 1.0 / (s_base + 0.02 * np.abs(Hz))
    best = None
    for r0 in (0.25, 0.6, 1.5):
        for hm in (1.1, 1.8):
            p0 = np.concatenate([[A0, Bc0, xi0, np.log(r0), b2, np.log(hm * exmax)], beta0])
            p, f = _lm(lambda q: resid(q, W), p0, n_iter=60)
            if best is None or f < best[1]:
                best = (p, f)
    p = best[0]
    h, beta = unpack(p)
    pred = _haze(h, beta, X, FH)[0]
    R = np.abs(pred - Hz).ravel()
    Am = np.column_stack([np.ones(R.size), pred.ravel()])
    ab, *_ = np.linalg.lstsq(Am, R, rcond=None)
    n0, n1 = max(float(ab[0]) * 1.2533, 0.3 * s_base), max(float(ab[1]) * 1.2533, 0.0)
    W = 1.0 / (n0 + n1 * np.abs(pred))
    p, _ = _lm(lambda q: resid(q, W), p, n_iter=60)
    h, beta = unpack(p)
    pad = 0.6 * (beta.max() - beta.min()) + 5.0 * s_base      # coils outside the range seen so far

    # 3. temper gauge: mist saturation and the loss in spoiled glass
    Phi = _haze(h, beta, X, FH)[1]
    Tg = Y[:, :, 2].ravel()

    def temper_fit(lk):
        b = X * Mi / (Mi + np.exp(lk) + 1e-12)
        Xm = np.column_stack([b.ravel(), -(b * Phi).ravel()])
        c, *_ = np.linalg.lstsq(Xm, Tg, rcond=None)
        return float(np.sum((Xm @ c - Tg) ** 2)), c

    grid = np.linspace(np.log(0.02), np.log(20.0), 60)
    i = int(np.argmin([temper_fit(v)[0] for v in grid]))
    lk = _golden(lambda v: temper_fit(v)[0], grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)])
    c = temper_fit(lk)[1]
    Km, K, psi = float(np.exp(lk)), float(c[0]), float(c[1] / c[0])
    b_lo, b_hi = float(max(beta.min() - pad, 0.05 * beta.min())), float(beta.max() + pad)

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float).reshape(-1, 3)
        hy = np.asarray(hist_y, float).reshape(-1, 3)
        fu = np.asarray(future_u, float).reshape(-1, 3)
        k = len(hu)
        au = np.vstack([hu, fu])
        xs = _heat(alpha, x0, au[None, :, 0])
        fh = _arrived(au[None, :, 2])

        def cost(b):
            pr = _haze(h, [b], xs[:, :k], fh[:, :k])[0][0]
            return float(np.sum(((pr - hy[:, 1]) / (n0 + n1 * np.abs(pr))) ** 2))

        if k == 0:
            b = 0.5 * (b_lo + b_hi)
        else:
            grid = np.linspace(b_lo, b_hi, 241)
            cs = [cost(v) for v in grid]
            i = int(np.argmin(cs))
            b = _golden(cost, grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)], n=30)
        hz, ph = _haze(h, [b], xs, fh)
        hz, ph = hz[0], ph[0]
        m = au[:, 1]
        out = np.column_stack([T0 + Ts * xs[0], hz, K * xs[0] * m / (m + Km + 1e-12) * (1.0 - psi * ph)])
        return out[k:]
    return predict
