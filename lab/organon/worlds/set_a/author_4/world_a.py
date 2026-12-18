"""World A: the Harrow Gap crossing. One trading day per episode."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self._seed = int(seed)
        self._variant = int(variant)
        self.rng = np.random.default_rng(self._seed)
        v = np.random.default_rng(4100 + self._variant)          # numbers depend on the variant only
        s = v.uniform(0.7, 1.3, 8) if self._variant else np.ones(8)
        self.pull = 60.0 * s[0]        # wagons a day that would come at no levy
        self.shy = 2.2 * s[1]          # levy over which the coming traffic falls by a factor e
        self.pace = 12.0 * s[2]        # wagons a day one booth can pass
        self.jam_loss = 0.15 * s[3]    # share of booth capacity lost while a line stands
        self.patience = 3.0 * s[4]     # ceiling of the wait, hours
        self.steep = 2.5 * s[5]        # how sharply the wait rises with crowding
        self.marshal_half = 1.5 * s[6] # marshals that halve the wait
        self.upkeep = 6.0 * s[7]       # marks a day to keep one booth crewed
        self._logs = None

    def manual(self):
        return {
            "name": "Harrow Gap crossing",
            "story": "Harrow Gap is the only wagon road between the Sarn salt pans and the Derrin "
                     "fairs. The gap-wardens fix a levy per wagon (marks), crew a number of booths "
                     "(part-crews count as fractions), post marshals along the approach, and trim "
                     "the ridge beacon. One episode is one trading day at fixed settings; days do "
                     "not carry over. The day-book records the wagons that crossed, the average "
                     "hours a wagon stood in line, and the wardens' net takings (marks). Day-books "
                     "kept by the previous wardens are available as logs. The design target is the "
                     "day's takings with the line kept short.",
            "claims": [
                "A brighter beacon brings more wagons through the gap.",
                "Raising the levy never increases the number of wagons that cross.",
                "Marshals shorten the wait but leave the takings as they were.",
            ],
            "controls": [
                {"name": "levy", "lo": 0.5, "hi": 4.0, "deploy_lo": 0.5, "deploy_hi": 6.0},
                {"name": "booths", "lo": 1.0, "hi": 6.0, "deploy_lo": 1.0, "deploy_hi": 9.0},
                {"name": "marshals", "lo": 0.0, "hi": 2.0, "deploy_lo": 0.0, "deploy_hi": 4.0},
                {"name": "beacon", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["crossings", "wait", "takings"],
            "horizon": 1,
            "budget": 170,
            "n_log_episodes": 40,
            "objective": {"weights": {"takings": 1.0}, "at": "final", "limits": {"wait": 0.30}},
        }

    def reset(self):
        pass                                                     # days do not carry over

    def _law(self, u):
        levy, booths, marshals, _beacon = [float(x) for x in u]
        coming = self.pull * np.exp(-levy / self.shy)
        room = self.pace * booths
        if coming <= room:
            crossings = coming                                   # everyone who comes gets through
        else:
            crossings = (1.0 - self.jam_loss) * room             # a standing line costs capacity
        crowd = (coming / room) ** self.steep
        wait = self.patience * crowd / (1.0 + crowd) / (1.0 + marshals / self.marshal_half)
        takings = levy * crossings - self.upkeep * booths
        return crossings, wait, takings

    def step(self, u, clean=False):
        c, w, k = self._law(u)
        z = self.rng.normal(0.0, 1.0, 3)                         # always three draws
        if clean:
            return [float(c), float(w), float(k)]
        return [float(c + (0.30 + 0.015 * c) * z[0]),
                float(w + (0.02 + 0.06 * w) * z[1]),
                float(k + (0.50 + 0.02 * abs(k)) * z[2])]

    def logs(self):
        if self._logs is None:
            man = self.manual()
            twin = World(seed=self._seed * 7919 + 101, variant=self._variant)
            r = np.random.default_rng(self._seed * 31 + 77)
            out = []
            for _ in range(man["n_log_episodes"]):
                u = [float(r.uniform(c["lo"], c["hi"])) for c in man["controls"]]   # settings drawn by lot
                twin.reset()
                out.append({"u": [u], "y": [twin.step(u)]})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "levy": {"crossings": True, "wait": True, "takings": True},
                "booths": {"crossings": True, "wait": True, "takings": True},
                "marshals": {"crossings": False, "wait": True, "takings": False},
                "beacon": {"crossings": False, "wait": False, "takings": False},
            },
            "memory": False,
            "hidden_variation": False,
            "logs_confounded": False,
            "regime_switch": True,
            "false_claims": [True, True, False],
            "description": (
                "Coming traffic falls exponentially with the levy: coming = pull*exp(-levy/shy). "
                "Booth capacity is room = pace*booths. If coming <= room every wagon crosses "
                "(crossings = coming); if coming > room a line stands and the booths pass only "
                "(1-jam_loss)*room, so crossings drop discontinuously at the threshold coming = room "
                "(raising the levy across it makes crossings jump up). wait = patience*r/(1+r)/"
                "(1+marshals/marshal_half) with r = (coming/room)^steep, smooth across the threshold. "
                "takings = levy*crossings - upkeep*booths. The beacon does nothing; marshals touch only "
                "the wait. Reading noise grows with the reading. Logs were drawn by lot (sound)."),
        }


# ---------------------------------------------------------------- reference solver

def _simplex_min(fun, x0, scale, iters=400):
    """Plain downhill simplex."""
    x0 = np.asarray(x0, float)
    n = len(x0)
    pts = [x0] + [x0 + np.eye(n)[i] * scale[i] for i in range(n)]
    vals = [fun(p) for p in pts]
    for _ in range(iters):
        order = np.argsort(vals)
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        cen = np.mean(pts[:-1], axis=0)
        ref = cen + (cen - pts[-1])
        fr = fun(ref)
        if fr < vals[0]:
            ex = cen + 2.0 * (cen - pts[-1])
            fe = fun(ex)
            if fe < fr:
                pts[-1], vals[-1] = ex, fe
            else:
                pts[-1], vals[-1] = ref, fr
        elif fr < vals[-2]:
            pts[-1], vals[-1] = ref, fr
        else:
            con = cen + 0.5 * (pts[-1] - cen)
            fc = fun(con)
            if fc < vals[-1]:
                pts[-1], vals[-1] = con, fc
            else:
                pts = [pts[0]] + [pts[0] + 0.5 * (p - pts[0]) for p in pts[1:]]
                vals = [vals[0]] + [fun(p) for p in pts[1:]]
    i = int(np.argmin(vals))
    return pts[i], vals[i]


def reference_solver(lab):
    """Knows the form of the law; every number comes from the day-books and from trial days."""
    man = lab.manual()
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    U, Y = [], []
    for ep in lab.logs():
        U.append(list(ep["u"][0]))
        Y.append(list(ep["y"][0]))

    def trial(u):
        u = np.clip(np.asarray(u, float), lo, hi)
        lab.reset()
        Y.append(lab.step(u))
        U.append([float(x) for x in u])

    # a jittered grid over levy and booths, the other two dials drawn at random
    g = 6
    for i in range(g):
        for j in range(g):
            trial([lo[0] + (hi[0] - lo[0]) * (i + rng.uniform()) / g,
                   lo[1] + (hi[1] - lo[1]) * (j + rng.uniform()) / g,
                   rng.uniform(lo[2], hi[2]), rng.uniform(lo[3], hi[3])])

    def fit_crossings(l_grid, q_grid):
        u = np.asarray(U, float)
        y = np.asarray(Y, float)[:, 0]
        x, b = u[:, 0], u[:, 1]
        best = (np.inf, None)
        syy = float(y @ y)
        for L in l_grid:
            e = np.exp(-x / L)
            free = (q_grid[:, None] * e[None, :]) <= b[None, :]            # (n_q, n)
            sye = free @ (y * e)
            see = free @ (e * e)
            syb = (~free) @ (y * b)
            sbb = (~free) @ (b * b)
            ok = (free.sum(1) >= 4) & ((~free).sum(1) >= 4)
            a_hat = sye / np.maximum(see, 1e-12)
            m_hat = syb / np.maximum(sbb, 1e-12)
            sse = syy - a_hat * sye - m_hat * syb
            sse = np.where(ok, sse, np.inf)
            k = np.flatnonzero(sse <= sse.min() + 1e-9)
            if sse.min() < best[0] and np.isfinite(sse.min()):
                kk = k[len(k) // 2]
                best = (float(sse.min()), (float(L), float(q_grid[kk]), float(a_hat[kk]), float(m_hat[kk])))
        return best[1]

    def full_fit():
        par = fit_crossings(np.geomspace(0.3, 15.0, 110), np.geomspace(0.5, 120.0, 320))
        for width in (0.08, 0.02, 0.005, 0.0012):
            L, q = par[0], par[1]
            par = fit_crossings(L * np.linspace(1 - width, 1 + width, 41),
                                q * np.linspace(1 - 1.5 * width, 1 + 1.5 * width, 121))
        return par

    def booth_span(par):
        """Booth counts at which the line can be made to stand or clear inside the lab's levy range."""
        L, q = par[0], par[1]
        b_lo = max(lo[1], q * np.exp(-hi[0] / L))
        b_hi = min(hi[1], q * np.exp(-lo[0] / L))
        return (b_lo, b_hi) if b_hi > b_lo else (lo[1], hi[1])

    par = full_fit()
    # extra trial days close to where the line starts to stand, closing in by rounds
    for eps in (0.06, 0.02):
        L, q = par[0], par[1]
        b_lo, b_hi = booth_span(par)
        for i, b in enumerate(np.linspace(b_lo + 0.12 * (b_hi - b_lo), b_hi - 0.03 * (b_hi - b_lo), 12)):
            x = L * np.log(q / b) + L * eps * (1.0 if i % 2 else -1.0) * rng.uniform(0.3, 1.0)
            trial([x, b, rng.uniform(lo[2], hi[2]), rng.uniform(lo[3], hi[3])])
        par = full_fit()

    # then pin the standing-line boundary at two booth counts by halving on the levy
    L, q, a_hat, m_hat = par
    uu = np.asarray(U, float)
    yy = np.asarray(Y, float)[:, 0]
    coming = a_hat * np.exp(-uu[:, 0] / L)
    fitted = np.where(coming * q <= a_hat * uu[:, 1], coming, m_hat * uu[:, 1])
    spread = max(float(np.sqrt(np.mean((yy - fitted) ** 2))), 1e-6)

    def line_stands(x, b):
        """Repeat a trial day until the reading says clearly which side of the boundary it is on."""
        free, jam = a_hat * np.exp(-x / L), m_hat * b
        odds = 0.0
        for _ in range(4):
            trial([x, b, rng.uniform(lo[2], hi[2]), rng.uniform(lo[3], hi[3])])
            r = Y[-1][0]
            odds += ((r - free) ** 2 - (r - jam) ** 2) / (2.0 * spread ** 2)
            if abs(odds) > 6.0:
                break
        return odds > 0

    b_lo, b_hi = booth_span(par)
    for frac in (0.95, 0.45):
        b = b_lo + frac * (b_hi - b_lo)
        mid = L * np.log(q / b)
        x_jam, x_free = mid - 0.04 * L, mid + 0.04 * L
        for _ in range(2):
            if x_jam <= lo[0] or line_stands(x_jam, b):
                break
            x_jam -= 0.08 * L
        for _ in range(2):
            if x_free >= hi[0] or not line_stands(x_free, b):
                break
            x_free += 0.08 * L
        x_jam, x_free = max(x_jam, lo[0]), min(x_free, hi[0])
        for _ in range(9):
            x = 0.5 * (x_jam + x_free)
            if line_stands(x, b):
                x_jam = x
            else:
                x_free = x
    par = full_fit()
    L, q = par[0], par[1]
    # crowded and half-crowded days at the lowest levies, marshals at their two ends
    for i, crowd in enumerate(np.geomspace(0.5, 4.0, 16)):
        x = lo[0] + 0.1 * (hi[0] - lo[0]) * rng.uniform()
        b = q * np.exp(-x / L) / crowd
        if b > hi[1] or b < lo[1]:
            b = float(np.clip(b, lo[1], hi[1]))
        trial([x, b, lo[2] if i % 2 else hi[2], rng.uniform(lo[3], hi[3])])
    par = full_fit()
    L, q, a_hat, m_hat = par
    pace = a_hat / q

    u = np.asarray(U, float)
    y = np.asarray(Y, float)

    def crossings_of(x, b):
        coming = a_hat * np.exp(-x / L)
        return np.where(coming <= pace * b, coming, m_hat * b)

    def crowd_of(x, b):
        return a_hat * np.exp(-x / L) / (pace * b)

    # the wait: ceiling, steepness and marshal half-effect; readings are noisier when larger
    rho = crowd_of(u[:, 0], u[:, 1])
    mar = u[:, 2]
    yw = y[:, 1]

    def wait_basis(p, m0):
        r = rho ** p
        return r / (1.0 + r) / (1.0 + mar / m0)

    def wait_scale(bas, wts):
        return float((wts * yw) @ bas) / float((wts * bas) @ bas)

    wts = np.ones(len(yw))
    p_hat, m0_hat, w_hat = 2.0, 1.0, 1.0
    for _ in range(3):
        best = (np.inf, None)
        for p in np.linspace(0.6, 6.0, 55):
            for m0 in np.geomspace(0.1, 30.0, 60):
                bas = wait_basis(p, m0)
                sse = float((wts * (yw - wait_scale(bas, wts) * bas) ** 2).sum())
                if sse < best[0]:
                    best = (sse, (np.log(p), np.log(m0)))

        def wait_loss(th):
            bas = wait_basis(np.exp(th[0]), np.exp(th[1]))
            return float((wts * (yw - wait_scale(bas, wts) * bas) ** 2).sum())

        th, _ = _simplex_min(wait_loss, best[1], [0.05, 0.1], iters=120)
        p_hat, m0_hat = float(np.exp(th[0])), float(np.exp(th[1]))
        bas = wait_basis(p_hat, m0_hat)
        w_hat = wait_scale(bas, wts)
        pred = w_hat * bas
        size = np.abs(yw - pred) * np.sqrt(np.pi / 2.0)
        X = np.column_stack([np.ones(len(pred)), pred])
        c, *_ = np.linalg.lstsq(X, size, rcond=None)
        floor = 0.2 * float(np.sqrt(np.mean((yw - pred) ** 2))) + 1e-6
        wts = 1.0 / (max(float(c[0]), floor) + max(float(c[1]), 0.0) * pred) ** 2

    # upkeep per booth from the takings
    short = u[:, 0] * crossings_of(u[:, 0], u[:, 1]) - y[:, 2]
    keep = float(short @ u[:, 1]) / float(u[:, 1] @ u[:, 1])

    def predict(hist_u, hist_y, future_u):
        f = np.asarray(future_u, float).reshape(-1, len(lo))
        c = crossings_of(f[:, 0], f[:, 1])
        r = crowd_of(f[:, 0], f[:, 1]) ** p_hat
        w = w_hat * r / (1.0 + r) / (1.0 + f[:, 2] / m0_hat)
        k = f[:, 0] * c - keep * f[:, 1]
        return np.column_stack([c, w, k])

    return predict
