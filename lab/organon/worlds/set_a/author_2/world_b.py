"""World B: the Hask rotor store (runs of twenty beats)."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.variant = int(variant)
        self.rng = np.random.default_rng(self.seed)
        v = np.random.default_rng(5200 + self.variant)        # numbers depend on the variant only
        s = v.uniform(0.7, 1.3, 9) if self.variant else np.ones(9)
        t = np.array([v.uniform(0.85, 1.15), v.uniform(0.95, 1.05)]) if self.variant else np.ones(2)
        self.alpha = 0.18 * s[0]     # spin gained per beat per unit feed, rotor at rest
        self.wm = 1.8 * s[1]         # spin at which the feed stops pushing
        self.phi0 = 0.02 * s[2]      # bearing drag per beat
        self.phi1 = 0.16 * s[3]      # extra drag per beat per unit tap
        self.kappa = 0.30 * s[4]     # governor shoe drag per beat on the excess spin
        free = self.alpha / (self.alpha / self.wm + self.phi0)
        self.wc = 0.38 * t[0] * free # spin at which the governor shoes touch
        self.e = 4.0 * s[5]          # yield per unit tap per squared spin, cold windings
        self.eta = 0.10 * s[6]       # fade gained per beat per unit yield
        self.b0 = 0.10 * s[7]        # fade shed per beat, vent shut
        self.b1 = 0.30 * s[8]        # extra fade shed per beat per unit vent
        self.cw = 8.55 * t[1] / self.wc   # pips of whine per unit spin
        self.w = 0.0
        self.g = 0.0

    def manual(self):
        return {
            "name": "Hask rotor store",
            "story": "A heavy sealed rotor in a cradle, found in a flooded pump hall with its plates "
                     "corroded away. Three levers: feed (how hard the drive pushes the rotor), tap (how "
                     "much is drawn off through the side windings) and vent (a flap over the windings). "
                     "Two gauges: whine (pips), the pitch of the sound the rotor makes, and yield (marks) "
                     "drawn at the tap. A run is twenty beats; the levers may be moved every beat and both "
                     "gauges are read at the end of each beat. Between runs the windings are left until "
                     "they are stone cold, and the yard crew have the use of the rotor in the meantime. "
                     "The cradle is rated for the stated whine. Three remarks were chalked on the cradle.",
            "claims": [
                "There is a whine level above which extra feed buys far less extra whine than below it.",
                "The vent flap never moves the whine gauge.",
                "With the feed held still, a run with more tap always ends on a higher yield.",
            ],
            "controls": [
                {"name": "feed", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.5},
                {"name": "tap", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.4},
                {"name": "vent", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["whine", "yield"],
            "horizon": 20,
            "budget": 260,
            "n_log_episodes": 0,
            "objective": {"weights": {"yield": 1.0}, "at": "final", "limits": {"whine": 9.4}},
        }

    def reset(self):
        self.w = self.wc * self.rng.uniform(0.2, 1.2)         # spin left in the rotor, hidden, drawn once per run
        self.g = 0.0                                          # windings start cold

    def step(self, u, clean=False):
        s, d, v = float(u[0]), float(u[1]), float(u[2])
        w = self.w
        w = w + self.alpha * s * (1.0 - w / self.wm) - (self.phi0 + self.phi1 * d) * w \
            - self.kappa * max(w - self.wc, 0.0)
        p = self.e * d * w * w / (1.0 + self.g)
        self.g = self.g + self.eta * p - (self.b0 + self.b1 * v) * self.g
        self.w = w
        z = self.rng.normal(0.0, 1.0, 2)                      # always two draws
        whine = self.cw * w
        if clean:
            return [whine, p]
        return [whine + (0.05 + 0.10 * w) * z[0], p + (0.01 + 0.03 * p) * z[1]]

    def logs(self):
        return []

    def truth(self):
        return {
            "edges": {"feed": {"whine": True, "yield": True},
                      "tap": {"whine": True, "yield": True},
                      "vent": {"whine": False, "yield": True}},
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": False,
            "regime_switch": True,
            "false_claims": [False, False, True],
            "description": (
                "Hidden spin w, drawn at reset. Each beat: w += alpha feed (1 - w/wm) - (phi0 + phi1 tap) w "
                "- kappa max(w - wc, 0); the last term is a friction governor that engages abruptly above "
                "the spin wc. Whine = cw w. Yield = e tap w^2 / (1 + g), where the hidden winding fade g "
                "starts at zero and follows g += eta yield - (b0 + b1 vent) g. So the settling rate "
                "depends on feed and tap, tap raises yield at once but lowers spin later (an optimum in "
                "tap at steady state), sustained yield fades and the vent only acts through the fade "
                "(never on whine). No logs."),
        }


# ---------------------------------------------------------------- reference solver

def _lm(fun, p0, n_iter=80):
    p = np.asarray(p0, float).copy()
    r = fun(p)
    c = float(r @ r)
    lam = 1e-2
    for _ in range(n_iter):
        J = np.empty((len(r), len(p)))
        for j in range(len(p)):
            h = 1e-6 * max(1.0, abs(p[j]))
            q = p.copy()
            q[j] += h
            J[:, j] = (fun(q) - r) / h
        A, g = J.T @ J, J.T @ r
        ok = False
        done = False
        for _ in range(12):
            try:
                dp = np.linalg.solve(A + lam * (np.diag(np.diag(A)) + 1e-12 * np.eye(len(p))), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            r2 = fun(p + dp)
            c2 = float(r2 @ r2)
            if np.all(np.isfinite(r2)) and c2 < c:
                done = c - c2 < 1e-10 * max(c, 1e-300)
                p, r, c, ok = p + dp, r2, c2, True
                lam = max(lam / 3.0, 1e-10)
                break
            lam *= 5.0
        if not ok or done:
            break
    return p, c


def _sim(q, U, w0, g0=None):
    """q = A, B, F0, F1, K, Wc, E, eta, b0, b1 in gauge units. U is (runs, beats, 3)."""
    A, B, F0, F1, K, Wc, E, eta, b0, b1 = q
    n, T = U.shape[0], U.shape[1]
    W = np.array(w0, float).copy()
    G = np.zeros(n) if g0 is None else np.array(g0, float).copy()
    out = np.empty((n, T, 2))
    for t in range(T):
        s, d, v = U[:, t, 0], U[:, t, 1], U[:, t, 2]
        W = W + A * s - B * s * W - (F0 + F1 * d) * W - K * np.maximum(W - Wc, 0.0)
        P = E * d * W * W / (1.0 + G)
        G = G + eta * P - (b0 + b1 * v) * G
        out[:, t, 0] = W
        out[:, t, 1] = P
    return out, W, G


def reference_solver(lab):
    """Knows the form of the law; every number comes from experiments in the lab."""
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    n_ep = 7

    def level(j):
        r = rng.uniform()
        if r < 0.3:
            return lo[j]
        if r < 0.6:
            return hi[j]
        return rng.uniform(lo[j], hi[j])

    U = np.empty((n_ep, T, 3))
    for e in range(n_ep):
        t = 0
        while t < T:
            d = int(rng.integers(3, 7))
            u = np.array([level(0), level(1), level(2)])
            if e < 3 and t < 8:                                # a few long hard spin-ups with little tap
                u[0], u[1] = hi[0] * (1.0 - 0.15 * e), lo[1] + 0.1 * e * (hi[1] - lo[1])
            U[e, t:t + d] = u
            t += d
    Y = np.empty((n_ep, T, 2))
    for e in range(n_ep):
        lab.reset()
        for t in range(T):
            Y[e, t] = lab.step(U[e, t])

    # --- starting values from one-beat differences of the whine
    W0, W1 = Y[:, :-1, 0].ravel(), Y[:, 1:, 0].ravel()
    S, D = U[:, 1:, 0].ravel(), U[:, 1:, 1].ravel()
    best = None
    for Wc in np.quantile(Y[:, :, 0], np.linspace(0.3, 0.95, 27)):
        X = np.column_stack([S, -S * W0, -W0, -D * W0, -np.maximum(W0 - Wc, 0.0)])
        co, *_ = np.linalg.lstsq(X, W1 - W0, rcond=None)
        c = float(((X @ co - (W1 - W0)) ** 2).sum())
        if best is None or c < best[0]:
            best = (c, Wc, co)
    _, Wc, co = best
    co = np.maximum(co, 1e-3)
    first = U[:, 0, 1] > 0.15
    E0 = float(np.median(Y[first, 0, 1] / (U[first, 0, 1] * Y[first, 0, 0] ** 2))) if first.any() else 0.05
    w_first = np.clip((Y[:, 0, 0] - co[0] * U[:, 0, 0]) / np.maximum(1.0 - co[1] * U[:, 0, 0] - co[2] - co[3] * U[:, 0, 1], 0.2),
                      0.0, None)
    sw, sy = max(0.01 * np.ptp(Y[:, :, 0]), 1e-6), max(0.01 * np.ptp(Y[:, :, 1]), 1e-6)

    def res(p):
        with np.errstate(all="ignore"):
            out, _, _ = _sim(np.exp(np.clip(p[:10], -30.0, 30.0)), U, p[10:])
            return np.concatenate([((out[:, :, 0] - Y[:, :, 0]) / sw).ravel(),
                                   ((out[:, :, 1] - Y[:, :, 1]) / (sy * rel)).ravel()])

    rel = np.ones((n_ep, T))
    fits = []
    for eta0, b00, b10 in ((0.05, 0.1, 0.2), (0.2, 0.3, 0.3), (0.02, 0.03, 0.1)):
        p0 = np.concatenate([np.log([co[0], co[1], co[2], co[3], co[4], Wc, max(E0, 1e-6), eta0, b00, b10]), w_first])
        fits.append(_lm(res, p0, n_iter=120))
    p = min(fits, key=lambda f: f[1])[0]
    # reweight the yield residuals by the spread seen at each level, then polish
    out, _, _ = _sim(np.exp(p[:10]), U, p[10:])
    r = np.abs(out[:, :, 1] - Y[:, :, 1]).ravel()
    X = np.column_stack([np.ones(r.size), out[:, :, 1].ravel()])
    ab, *_ = np.linalg.lstsq(X, r, rcond=None)
    spread = np.maximum(X @ ab, 0.3 * r.mean() + 1e-9).reshape(n_ep, T)
    rel = spread / sy
    sw = max(float(np.sqrt(((out[:, :, 0] - Y[:, :, 0]) ** 2).mean())), 1e-9)
    p, _ = _lm(res, p, n_iter=120)
    q = np.exp(p[:10])
    out, _, _ = _sim(q, U, p[10:])
    sw = max(float(np.sqrt(((out[:, :, 0] - Y[:, :, 0]) ** 2).mean())), 1e-9)
    w_hi = 1.5 * float(Y[:, :, 0].max())

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float).reshape(-1, 3)
        hy = np.asarray(hist_y, float).reshape(-1, 2)
        fu = np.asarray(future_u, float).reshape(-1, 3)
        grid = np.linspace(0.0, w_hi, 121)
        for _ in range(3):                                     # the residual spin, by nested grids
            o, Wk, Gk = _sim(q, np.repeat(hu[None], len(grid), axis=0), grid)
            sp = np.maximum(ab[0] + ab[1] * o[:, :, 1], 0.3 * r.mean() + 1e-9)
            cost = (((o[:, :, 0] - hy[None, :, 0]) / sw) ** 2).sum(axis=1) + \
                   (((o[:, :, 1] - hy[None, :, 1]) / sp) ** 2).sum(axis=1)
            i = int(np.argmin(cost))
            step = grid[1] - grid[0]
            grid = np.linspace(max(grid[i] - step, 0.0), grid[i] + step, 41)
        f, _, _ = _sim(q, fu[None], Wk[i:i + 1], Gk[i:i + 1])   # carry spin and fade into the second half
        return f[0]
    return predict
