"""World C: the crate of Tessel rings (runs of twenty beats, the next ring from the crate each run)."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.variant = int(variant)
        self.rng = np.random.default_rng(self.seed)
        v = np.random.default_rng(6300 + self.variant)        # numbers depend on the variant only
        if self.variant:
            s = np.concatenate([v.uniform(0.85, 1.15, 1), v.uniform(0.7, 1.3, 1), v.uniform(0.75, 1.25, 1),
                                v.uniform(0.7, 1.3, 1), v.uniform(0.92, 1.08, 1), v.uniform(-1.5, 1.5, 1),
                                v.uniform(0.8, 1.2, 2), v.uniform(0.7, 1.3, 1)])
        else:
            s = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0])
        self.width = 5.0 * s[0]          # half-width of the sweet spot, in collar marks
        self.kbar = 8.0 * s[1]           # typical glow of a fresh ring at full push on the sweet spot
        self.c0 = 0.35 * s[2]            # share of the wander shed per beat, sluice shut
        self.c1 = 0.25 * s[3]            # extra share shed per beat per unit sluice
        self.eta = 1.0 * s[4] * self.width * self.c0   # marks of wander gained per beat per unit of uptake
        self.fbar = 50.0 + s[5]          # centre of the rest marks in the crate
        self.fspread = 3.0 * s[6]        # half-range of rest marks between rings
        self.kspread = 0.22 * s[7]       # half-range of ring strength, relative
        self.rho = 0.045 * s[8]          # share of the remaining charge spent per beat per unit of uptake
        self.fu = self.fbar
        self.ku = self.kbar
        self.shift = 0.0
        self.charge = 1.0
        self._logs = None

    def manual(self):
        return {
            "name": "Tessel ring crate",
            "story": "A crate of palm-sized ceramic rings and the test cradle they were shipped with. For "
                     "every run the cradle takes the next ring from the crate and sets it down cold. Four "
                     "controls: push (how hard the cradle drives the ring), a sliding collar with engraved "
                     "marks, a sluice that lets brine over the ring, and a vane on the housing. Two gauges: "
                     "glow (lumes), the useful output, and a lean needle that swings between -1 and +1. A "
                     "run is twenty beats; the controls may be moved every beat and both gauges are read "
                     "each beat. The previous operators kept a log of their own runs and left three remarks.",
            "claims": [
                "Glow rises steadily with the vane setting: an open vane is worth roughly half again the glow of a shut one.",
                "Moving the collar by three marks changes the glow by less than a tenth, wherever the collar starts.",
                "A ring pushed hard with the sluice shut wanders: the collar mark giving the most glow climbs "
                "during the run, and brine over the ring brings it back down.",
            ],
            "controls": [
                {"name": "push", "lo": 0.5, "hi": 1.0, "deploy_lo": 0.5, "deploy_hi": 1.15},
                {"name": "collar", "lo": 42.0, "hi": 58.0, "deploy_lo": 36.0, "deploy_hi": 64.0},
                {"name": "sluice", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.5},
                {"name": "vane", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["glow", "lean"],
            "horizon": 20,
            "budget": 320,
            "n_log_episodes": 24,
            "objective": None,
        }

    def reset(self):
        d = self.rng.uniform(-1.0, 1.0, 2)                    # the next ring: two hidden draws
        self.fu = self.fbar + self.fspread * d[0]             # its rest mark
        self.ku = self.kbar * (1.0 + self.kspread * d[1])     # its strength
        self.shift = 0.0                                      # set down cold
        self.charge = 1.0                                     # and unused

    def step(self, u, clean=False):
        a, f, c = float(u[0]), float(u[1]), float(u[2])       # the vane is not connected to anything
        delta = (f - self.fu - self.shift) / self.width
        uptake = a * a / (1.0 + delta * delta)
        glow = self.ku * self.charge * uptake
        lean = delta / np.sqrt(1.0 + delta * delta)
        self.shift = self.shift * (1.0 - self.c0 - self.c1 * c) + self.eta * uptake
        self.charge = self.charge * (1.0 - self.rho * uptake)
        z = self.rng.normal(0.0, 1.0, 2)                      # always two draws
        if clean:
            return [glow, lean]
        amp = np.sqrt(a * a / (1.0 + delta * delta))
        return [glow + (0.03 + 0.015 * glow) * z[0], lean + (0.005 + 0.005 / (amp + 0.2)) * z[1]]

    def logs(self):
        if self._logs is None:
            man = self.manual()
            T = man["horizon"]
            lo = [c["lo"] for c in man["controls"]]
            hi = [c["hi"] for c in man["controls"]]
            r = np.random.default_rng(self.seed * 13 + 577)
            w = World(self.seed + 70001, self.variant)        # separate stream of rings and noise
            out = []
            for _ in range(man["n_log_episodes"]):
                w.reset()
                # the operators knew each ring: they set the vane by its strength grade and kept the
                # collar on the ring's sweet spot, following it as it wandered
                vane = float(np.clip(0.5 + 2.0 * (w.ku / w.kbar - 1.0) + r.normal(0.0, 0.04), lo[3], hi[3]))
                us, ys = [], []
                t_next, a, c = 0, 0.0, 0.0
                for t in range(T):
                    if t == t_next:
                        a = float(r.uniform(lo[0], hi[0]))
                        c = float(r.uniform(lo[2], hi[2]))
                        t_next = t + int(r.integers(4, 8))
                    f = float(np.clip(w.fu + w.shift + r.normal(0.0, 0.35), lo[1], hi[1]))
                    u = [a, f, c, vane]
                    us.append(u)
                    ys.append(w.step(u))
                out.append({"u": us, "y": ys})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {"push": {"glow": True, "lean": True},
                      "collar": {"glow": True, "lean": True},
                      "sluice": {"glow": True, "lean": True},
                      "vane": {"glow": False, "lean": False}},
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": True,
            "regime_switch": False,
            "false_claims": [True, True, False],
            "description": (
                "Each ring has a hidden rest mark fu and strength ku, drawn at reset. With offset "
                "d = (collar - fu - shift)/width and uptake q = push^2/(1 + d^2): glow = ku charge q (a "
                "sweet spot in the collar) and lean = d/sqrt(1 + d^2), so glow = ku charge push^2 "
                "(1 - lean^2). Two hidden states are driven by the same uptake. The shift starts at zero "
                "and follows shift <- shift (1 - c0 - c1 sluice) + eta q: the ring warms with what it takes "
                "up, its sweet spot climbs, and that feeds back on the uptake; it recovers when rested or "
                "cooled. The charge starts at one and follows charge <- charge (1 - rho q): it is spent "
                "for good. Push and sluice reach lean only through the shift. The vane is inert. Lean "
                "noise grows when the ring responds weakly, glow noise grows with glow. The logs are "
                "confounded twice: the operators knew each ring, set the vane by its strength (so glow "
                "rises with vane in the logs) and kept the collar on the moving sweet spot (so the collar "
                "looks unimportant in the logs)."),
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


def _sim(g, U, fu, s0=None, r0=None):
    """g = width, eta, c0, c1, rho. U is (runs, beats, >=3).

    Returns charge*uptake (glow per unit strength), lean, response amplitude, final shift, final charge."""
    width, eta, c0, c1, rho = g
    n, T = U.shape[0], U.shape[1]
    s = np.zeros(n) if s0 is None else np.array(s0, float).copy()
    r = np.ones(n) if r0 is None else np.array(r0, float).copy()
    base = np.empty((n, T))
    lean = np.empty((n, T))
    amp = np.empty((n, T))
    for t in range(T):
        a, f, c = U[:, t, 0], U[:, t, 1], U[:, t, 2]
        d = (f - fu - s) / width
        q = a * a / (1.0 + d * d)
        base[:, t] = r * q
        lean[:, t] = d / np.sqrt(1.0 + d * d)
        amp[:, t] = np.sqrt(q)
        s = s * (1.0 - c0 - c1 * c) + eta * q
        r = r * (1.0 - rho * q)
    return base, lean, amp, s, r


def reference_solver(lab):
    """Knows the form of the law; every number comes from experiments in the lab."""
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    n_ep = 8
    mid, span = 0.5 * (lo[1] + hi[1]), hi[1] - lo[1]
    U = np.zeros((n_ep, T, 4))
    Y = np.zeros((n_ep, T, 2))
    w_guess, f_guess = [], []
    for e in range(n_ep):
        lab.reset()
        # two opening beats at a gentle push on either side of the middle: locate this ring
        probes = [mid - 0.16 * span, mid + 0.16 * span]
        d_est = []
        for t in range(2):
            U[e, t] = [lo[0], probes[t], hi[2], 0.5 * (lo[3] + hi[3])]
            Y[e, t] = lab.step(U[e, t])
            ln = float(np.clip(Y[e, t, 1], -0.985, 0.985))
            d_est.append(ln / np.sqrt(1.0 - ln * ln))
        wg = (probes[0] - probes[1]) / min(d_est[0] - d_est[1], -0.2)
        fg = 0.5 * ((probes[0] - wg * d_est[0]) + (probes[1] - wg * d_est[1]))
        w_guess.append(wg)
        f_guess.append(fg)
        wg = float(np.median(w_guess))
        # then blocks around the ring's own sweet spot, hard and soft, sluice shut and open
        t = 2
        while t < T:
            d = int(rng.integers(3, 7))
            a = hi[0] if rng.uniform() < 0.55 else rng.uniform(lo[0], hi[0])
            c = (lo[2], hi[2], rng.uniform(lo[2], hi[2]))[int(rng.integers(0, 3))]
            f = float(np.clip(fg + wg * rng.uniform(-1.3, 1.6), lo[1], hi[1]))
            vn = rng.uniform(lo[3], hi[3])
            for _ in range(d):
                if t >= T:
                    break
                U[e, t] = [a, f, c, vn]
                Y[e, t] = lab.step(U[e, t])
                t += 1

    sy = np.full((n_ep, T), max(0.01 * np.ptp(Y[:, :, 0]), 1e-9))
    sl = np.full((n_ep, T), 0.01)

    def unpack(p):
        return np.exp(np.clip(p[:5], -30.0, 30.0)), p[5:5 + n_ep]

    def strengths(base, wts):
        return (base * Y[:, :, 0] * wts).sum(axis=1) / np.maximum((base * base * wts).sum(axis=1), 1e-12)

    def res(p):
        with np.errstate(all="ignore"):
            g, fu = unpack(p)
            base, lean, _, _, _ = _sim(g, U, fu)
            k = strengths(base, 1.0 / sy ** 2)
            return np.concatenate([((k[:, None] * base - Y[:, :, 0]) / sy).ravel(), ((lean - Y[:, :, 1]) / sl).ravel()])

    w0 = float(np.median(w_guess))
    p = None
    for _ in range(3):
        if p is None:
            fits = []
            for eta0, c00, c10, rho0 in ((0.1 * w0, 0.1, 0.2, 0.02), (0.03 * w0, 0.05, 0.1, 0.005), (0.2 * w0, 0.3, 0.3, 0.05)):
                fits.append(_lm(res, np.concatenate([np.log([w0, eta0, c00, c10, rho0]), f_guess]), n_iter=100))
            p = min(fits, key=lambda f: f[1])[0]
        else:
            p, _ = _lm(res, p, n_iter=100)
        # spread of each gauge as it depends on the level of the response
        g, fu = unpack(p)
        base, lean, amp, _, _ = _sim(g, U, fu)
        k = strengths(base, 1.0 / sy ** 2)
        ry = np.abs(k[:, None] * base - Y[:, :, 0]).ravel()
        Xy = np.column_stack([np.ones(ry.size), (k[:, None] * base).ravel()])
        aby, *_ = np.linalg.lstsq(Xy, ry, rcond=None)
        floor_y = 0.3 * ry.mean() + 1e-9
        sy = np.maximum(Xy @ aby, floor_y).reshape(n_ep, T) * 1.2533
        rl = np.abs(lean - Y[:, :, 1]).ravel()
        edges = np.quantile(amp.ravel(), [0.0, 0.25, 0.5, 0.75, 1.0])
        centres, levels = [], []
        for b in range(4):
            m = (amp.ravel() >= edges[b]) & (amp.ravel() <= edges[b + 1])
            centres.append(float(amp.ravel()[m].mean()))
            levels.append(float(rl[m].mean()) * 1.2533 + 1e-9)
        sl = np.interp(amp.ravel(), centres, levels).reshape(n_ep, T)
    g, fu = unpack(p)
    base, lean, amp, _, _ = _sim(g, U, fu)
    k_fit = strengths(base, 1.0 / sy ** 2)
    f_mu, f_sd = float(np.mean(fu)), float(np.std(fu) * 1.5 + 0.25 * g[0])
    k_mu, k_sd = float(np.mean(k_fit)), float(np.std(k_fit) * 1.5 + 0.05 * np.mean(k_fit))

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float).reshape(-1, 4)
        hy = np.asarray(hist_y, float).reshape(-1, 2)
        fut = np.asarray(future_u, float).reshape(-1, 4)
        grid = np.linspace(f_mu - 4.0 * f_sd, f_mu + 4.0 * f_sd, 241)
        best = None
        for _ in range(3):                                     # the ring's rest mark, by nested grids
            b, ln, am, s_end, r_end = _sim(g, np.repeat(hu[None], len(grid), axis=0), grid)
            wl = 1.0 / np.interp(am, centres, levels) ** 2
            k = np.full(len(grid), k_mu)
            for _ in range(3):                                 # ring strength: weighted, with the crate as prior
                wy = 1.0 / (np.maximum(aby[0] + aby[1] * k[:, None] * b, floor_y) * 1.2533) ** 2
                k = ((b * hy[None, :, 0] * wy).sum(axis=1) + k_mu / k_sd ** 2) / ((b * b * wy).sum(axis=1) + 1.0 / k_sd ** 2)
            cost = (wy * (k[:, None] * b - hy[None, :, 0]) ** 2).sum(axis=1) + (wl * (ln - hy[None, :, 1]) ** 2).sum(axis=1) \
                + ((grid - f_mu) / f_sd) ** 2 + ((k - k_mu) / k_sd) ** 2
            i = int(np.argmin(cost))
            best = (grid[i], k[i], s_end[i], r_end[i])
            step = grid[1] - grid[0]
            grid = np.linspace(grid[i] - step, grid[i] + step, 41)
        fb, fl, _, _, _ = _sim(g, fut[None], np.array([best[0]]), np.array([best[2]]), np.array([best[3]]))
        return np.column_stack([best[1] * fb[0], fl[0]])
    return predict
