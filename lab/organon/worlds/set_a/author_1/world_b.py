"""World B. Sky-lichen terraces and murrow herds on the Ansel escarpment. Sixteen days per terrace."""
import numpy as np

_T = 16
_N_LOG = 20


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.rng = np.random.default_rng(self.seed)
        if variant:
            f = np.random.default_rng(5200 + int(variant)).uniform(0.75, 1.25, 9)
        else:
            f = np.ones(9)
        self.r0 = 0.15 * f[0]       # regrowth rate of a dry mat, per day
        self.r1 = 0.60 * f[1]       # extra regrowth rate a soaked terrace can reach
        self.mh = 2.0 * f[2]        # pails held in the stone that give half of that extra
        self.a = 0.10 * f[3]        # share of a thin mat one murrow strips in a day
        self.b = 1.2 * f[4]         # how fast a murrow fills up as the mat thickens
        self.w = 0.08 * f[5]        # crowding among murrow, per head
        self.e = 4.0 * f[6]         # gills of milk per unit of mat eaten
        self.K0 = 1.0 * f[7]        # typical ceiling of a terrace's mat
        self.dl = 0.40 * f[8]       # share of the water held in the stone that drains away each day
        self.K = self.K0
        self.P = self.K0
        self.M = 0.0
        self._logs = None

    def manual(self):
        return {
            "name": "Sky-lichen terraces of the Ansel escarpment",
            "story": (
                "On the Ansel escarpment sky-lichen grows as a mat on stone terraces and is grazed by "
                "murrow, which are milked each evening. A run follows one terrace for sixteen days; "
                "the terrace has been left ungrazed and unsprayed for a long while beforehand, and every "
                "run uses a different terrace. Each day the warden sets how many murrow are let onto the terrace "
                "(`herd`, in heads), how many pails of mist-water are sprayed over it that night "
                "(`mist`, in pails) and the tempo of the herding chime (`chime`, in beats). Two "
                "readings are entered each day: the mat's sheen seen from the glider on its dawn pass, "
                "before the herd is let on (`sheen`, in glints), and the milk drawn that evening from "
                "the murrow that grazed the terrace (`milk`, in gills). The terrace book kept by past "
                "wardens is on file. The co-op wants the most milk it can draw from a terrace over the "
                "sixteen days, and on the far terraces it may send larger herds and more mist than the "
                "trial ground allows."
            ),
            "claims": [
                "Larger herds thicken the mat: raising `herd` raises `sheen` on the days that follow, "
                "as the terrace book shows.",
                "Mist does not change the milk of the day it is sprayed; whatever it does to milk "
                "shows only from the next day on.",
            ],
            "controls": [
                {"name": "herd", "lo": 0.0, "hi": 10.0, "deploy_lo": 0.0, "deploy_hi": 14.0},
                {"name": "mist", "lo": 0.0, "hi": 4.0, "deploy_lo": 0.0, "deploy_hi": 6.0},
                {"name": "chime", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["milk", "sheen"],
            "horizon": _T,
            "budget": 400,
            "n_log_episodes": _N_LOG,
            "objective": {"weights": {"milk": 1.0}, "at": "mean", "limits": {}},
        }

    # one day on one terrace; pure function of the state
    def _day(self, P, M, K, u):
        g, m = float(u[0]), float(u[1])
        eaten = g * self.a * P / (1.0 + self.b * P + self.w * g)
        milk = self.e * eaten
        sheen = P
        M_next = (1.0 - self.dl) * M + m           # the stone holds the night's mist and drains slowly
        grow = (self.r0 + self.r1 * M_next / (self.mh + M_next)) * P * (1.0 - P / K)
        P_next = P + grow - eaten                  # stays above zero: a herd never strips a whole mat
        return milk, sheen, P_next, M_next

    @staticmethod
    def _read(milk, sheen, n):
        return [milk + (0.01 + 0.03 * milk) * n[0], sheen + 0.015 * n[1]]

    def reset(self):
        self.K = self.K0 * self.rng.uniform(0.6, 1.4)     # this terrace's ceiling, never shown
        self.P = self.K                                   # a rested terrace sits at its ceiling
        self.M = 0.0                                      # and its stone is dry

    def step(self, u, clean=False):
        milk, sheen, self.P, self.M = self._day(self.P, self.M, self.K, u)
        n = self.rng.normal(0.0, 1.0, 2)                  # always drawn
        if clean:
            return [float(milk), float(sheen)]
        return [float(v) for v in self._read(milk, sheen, n)]

    def logs(self):
        if self._logs is None:
            r = np.random.default_rng([self.seed, 5277])
            out = []
            for _ in range(_N_LOG):
                K = self.K0 * r.uniform(0.6, 1.4)
                P, M = K, 0.0
                # the wardens knew their terraces: richer ground was given a bigger herd
                base = 0.8 + 3.8 * (K / self.K0 - 0.6) / 0.8 + r.normal(0.0, 0.3)
                chime = r.uniform(0.0, 1.0)
                us, ys = [], []
                mist = r.uniform(0.0, 4.0)
                for t in range(_T):
                    if t % 4 == 0:
                        mist = r.uniform(0.0, 4.0)
                    u = [float(np.clip(base + r.normal(0.0, 0.3), 0.0, 10.0)), float(mist), float(chime)]
                    milk, sheen, P, M = self._day(P, M, K, u)
                    y = self._read(milk, sheen, r.normal(0.0, 1.0, 2))
                    us.append(u)
                    ys.append([float(v) for v in y])
                out.append({"u": us, "y": ys})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "herd": {"milk": True, "sheen": True},
                "mist": {"milk": True, "sheen": True},
                "chime": {"milk": False, "sheen": False},
            },
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": True,
            "regime_switch": False,
            "false_claims": [True, False],
            "description": (
                "Hidden stock P (the lichen mat) with a hidden per-terrace ceiling K drawn at reset "
                "(0.6 to 1.4 times a typical value); a rested terrace starts at P = K with dry stone. "
                "Each day the herd eats herd*a*P / (1 + b*P + w*herd): intake per head saturates with "
                "the mat and falls with crowding. milk = e * eaten (same day). sheen reads P at dawn, "
                "before grazing. A second hidden state M, the water held in the terrace stone, starts "
                "at zero and follows M <- (1 - dl)*M + mist each night, so mist lingers for a few "
                "days. Then P <- P + (r0 + r1*M/(mh + M)) * P * (1 - P/K) - eaten: regrowth is "
                "fastest at half the ceiling and its rate saturates with the water held. So herd "
                "depletes the mat and lowers later sheen and later milk per head; mist acts on milk "
                "only from the next day and keeps acting for days; chime is inert. Milk noise grows "
                "with milk. No abrupt regime change. The terrace book is confounded: wardens gave "
                "richer terraces (high K) bigger herds, so in the logs herd and sheen rise together "
                "although grazing lowers sheen. Claim 1 is false, claim 2 is true. The best plan "
                "grazes the mat down towards its fastest regrowth, holds it there with full mist, and "
                "strips it at the end."
            ),
        }


# --------------------------------------------------------------------------
# Reference solver. It knows the form of the law and estimates every number
# from its own runs.

def _simulate(par, K, U):
    """par: r0, r1, mh, a, b, w, e, dl. K: (n,). U: (n, T, 3). Returns milk and sheen, each (n, T)."""
    r0, r1, mh, a, b, w, e, dl = par
    dl = min(dl, 1.0)
    n, T = U.shape[0], U.shape[1]
    P = np.array(K, float).copy()
    M = np.zeros(n)
    milk, sheen = np.zeros((n, T)), np.zeros((n, T))
    for t in range(T):
        g, m = U[:, t, 0], U[:, t, 1]
        eaten = g * a * P / (1.0 + b * P + w * g)
        milk[:, t] = e * eaten
        sheen[:, t] = P
        M = (1.0 - dl) * M + m
        P = np.maximum(P + (r0 + r1 * M / (mh + M)) * P * (1.0 - P / K) - eaten, 1e-12)
    return milk, sheen


def _lm_blocks(resid, pg, pe, n_iter=60):
    """Levenberg-Marquardt for shared parameters pg and one parameter per episode pe.

    resid(pg, pe) returns an (episodes, k) array; row i depends on pe only through pe[i]."""
    pg, pe = np.asarray(pg, float).copy(), np.asarray(pe, float).copy()
    r = resid(pg, pe)
    f = float((r * r).sum())
    lam = 1e-2
    ng, ne = pg.size, pe.size
    for _ in range(n_iter):
        J = np.zeros((r.size, ng + ne))
        for j in range(ng):
            h = 1e-5 * max(1.0, abs(pg[j]))
            q = pg.copy()
            q[j] += h
            J[:, j] = ((resid(q, pe) - r) / h).ravel()
        h = 1e-5
        d = (resid(pg, pe + h) - r) / h
        k = r.shape[1]
        for i in range(ne):
            J[i * k:(i + 1) * k, ng + i] = d[i]
        A = J.T @ J
        g = J.T @ r.ravel()
        done = False
        for _ in range(14):
            try:
                dp = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            rn = resid(pg + dp[:ng], pe + dp[ng:])
            fn = float((rn * rn).sum())
            if np.isfinite(fn) and fn < f:
                done = True
                break
            lam *= 10.0
        if not done:
            break
        gain = f - fn
        pg, pe, r, f = pg + dp[:ng], pe + dp[ng:], rn, fn
        lam = max(lam * 0.2, 1e-10)
        if gain < 1e-10 * (1.0 + f):
            break
    return pg, pe, f


def reference_solver(lab):
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(1)
    n_ep = 13
    U = np.zeros((n_ep, T, 3))
    Y = np.zeros((n_ep, T, 2))
    for i in range(n_ep):
        seq = np.zeros((T, 3))
        if i % 2 == 0:                       # free-running pieces
            t = 0
            while t < T:
                d = int(rng.integers(2, 5))
                seq[t:t + d] = rng.uniform(lo, hi)
                t += d
        else:                                # graze down dry, then rest under a chosen mist
            cut = int(rng.integers(4, 7))
            seq[:cut, 0] = lo[0] + rng.uniform(0.6, 1.0) * (hi[0] - lo[0])
            seq[:cut, 1] = lo[1] + (hi[1] - lo[1]) * rng.choice([0.0, 0.0, 0.5])
            seq[cut:, 0] = lo[0] + rng.uniform(0.0, 0.3) * (hi[0] - lo[0])
            seq[cut:, 1] = lo[1] + (hi[1] - lo[1]) * (1 + (i // 2) % 3) / 3.0
            stop = cut + int(rng.integers(3, 6))
            seq[stop:, 1] = lo[1] + (hi[1] - lo[1]) * rng.choice([0.0, 0.0, 1.0])
            seq[-2:, 0] = lo[0] + rng.uniform(0.3, 1.0) * (hi[0] - lo[0])
        seq[:, 2] = rng.uniform(lo[2], hi[2])
        lab.reset()
        for t in range(T):
            Y[i, t] = lab.step(seq[t])
        U[i] = seq
    milk, sheen = Y[:, :, 0], Y[:, :, 1]

    # ---- rough values by regression on the readings themselves
    K_init = sheen[:, 0].copy()
    P = np.maximum(sheen, 1e-3)
    g = U[:, :, 0]
    ok = (g > 0.1 * hi[0]) & (milk > 0.05 * milk.max())
    X = np.column_stack([np.ones(ok.sum()), P[ok], g[ok]])
    c, *_ = np.linalg.lstsq(X, g[ok] * P[ok] / milk[ok], rcond=None)
    ea = 1.0 / max(c[0], 1e-6)
    b0, w0 = max(c[1] * ea, 1e-3), max(c[2] * ea, 1e-4)
    dP = P[:, 1:] - P[:, :-1]
    Pc, mc, mk = P[:, :-1], U[:, :-1, 1], milk[:, :-1]
    room = Pc * (1.0 - Pc / K_init[:, None])
    best = None
    for dl in (0.15, 0.3, 0.5, 0.75, 1.0):
        held = np.zeros_like(mc)                        # water held in the stone on each night
        acc = np.zeros(n_ep)
        for t in range(T - 1):
            acc = (1.0 - dl) * acc + mc[:, t]
            held[:, t] = acc
        for mh in np.geomspace(0.3, 40.0, 24):
            X = np.column_stack([room.ravel(), (held / (mh + held) * room).ravel(), -mk.ravel()])
            c, *_ = np.linalg.lstsq(X, dP.ravel(), rcond=None)
            sse = float(((X @ c - dP.ravel()) ** 2).sum())
            if best is None or sse < best[0]:
                best = (sse, mh, dl, c)
    _, mh0, dl0, c = best
    r00, r10 = max(c[0], 1e-3), max(c[1], 1e-3)
    e0 = 1.0 / max(c[2], 1e-3)
    a0 = max(ea / e0, 1e-4)
    start = np.log([r00, r10, mh0, a0, b0, w0, e0, dl0])

    # ---- refine everything against whole runs
    wts = np.array([1.0, 1.0])

    def resid(pg, pe):
        m_hat, s_hat = _simulate(np.exp(np.clip(pg, -12, 12)), np.exp(np.clip(pe, -5, 5)), U)
        return np.concatenate([(m_hat - milk) * wts[0], (s_hat - sheen) * wts[1]], axis=1)

    pg, pe, _ = _lm_blocks(resid, start, np.log(np.maximum(K_init, 1e-3)))
    r = resid(pg, pe)
    wts = 1.0 / np.maximum(np.array([r[:, :T].std(), r[:, T:].std()]), 1e-6)   # weigh by fitted noise
    pg, pe, _ = _lm_blocks(resid, pg, pe)
    par = np.exp(pg)

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float)
        hy = np.asarray(hist_y, float)
        fu = np.asarray(future_u, float)
        k = len(hu)
        first = max(float(hy[0, 1]), 1e-3)
        cand = first * np.linspace(0.8, 1.2, 801)             # this terrace's ceiling
        Uh = np.broadcast_to(hu[None], (len(cand), k, 3))
        m_hat, s_hat = _simulate(par, cand, Uh)
        sse = (((m_hat - hy[None, :, 0]) * wts[0]) ** 2).sum(axis=1) \
            + (((s_hat - hy[None, :, 1]) * wts[1]) ** 2).sum(axis=1)
        K = cand[int(np.argmin(sse))]
        full = np.concatenate([hu, fu])[None]
        m_hat, s_hat = _simulate(par, np.array([K]), full)
        return np.column_stack([m_hat[0, k:], s_hat[0, k:]])

    return predict
