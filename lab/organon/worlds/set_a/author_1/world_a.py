"""World A. Lumen-reed sap vats on the tide-flats of Keth. One trial per vat."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.rng = np.random.default_rng(self.seed)
        if variant:
            f = np.random.default_rng(4100 + int(variant)).uniform(0.74, 1.26, 9)
        else:
            f = np.ones(9)
        self.G = 10.0 * f[0]                    # glow scale
        self.K = 1.2 * f[1]                     # half-uptake dose of thessal
        self.Ka = 2.0 * f[2]                    # orrin dose that doubles the half-uptake dose
        self.Ki = 5.0 * f[3]                    # self-choking constant of thessal
        self.w0 = 24.0 + 10.0 * (f[4] - 1.0)    # best warmth
        self.sw = 7.0 * f[5]                    # breadth of the warmth response
        self.M = 2.0 * f[6]                     # scum scale
        self.gam = 0.06 * f[7]                  # warmth sensitivity of scum
        self.Km = 3.0 * f[8]                    # thessal dose that halves scum
        self._logs = None

    def manual(self):
        return {
            "name": "Lumen-reed sap vats of Keth",
            "story": (
                "On the tide-flats of Keth, keepers raise lumen-reeds in stone vats and tap them for "
                "glowing sap. A trial uses one fresh vat for one tide. The keeper sets four things: the "
                "dose of thessal brine poured in (`thessal`, in drams), the orrin ash stirred in "
                "(`orrin`, in pinches), the warmth of the vat (`warmth`, in marks) and the pitch of the "
                "drone-pipes played over it (`drone`, in tones). At the end of the tide two readings are "
                "taken: the brightness of the tapped sap (`glow`, in lumes) and the weight of film "
                "skimmed off the surface (`scum`, in grains). A sheaf of trial sheets left by earlier "
                "keepers is on file. The guild wants the brightest sap it can get from a vat while the "
                "scum stays within what the skimmers can clear. Vats on the outer flats will be run "
                "with heavier thessal and orrin doses than the trial shed allows."
            ),
            "claims": [
                "Glow keeps rising as the thessal dose is raised, all the way across the lab range.",
                "Orrin ash has no effect on scum.",
                "Orrin ash cuts glow by the same percentage whatever the thessal dose.",
            ],
            "controls": [
                {"name": "thessal", "lo": 0.5, "hi": 8.0, "deploy_lo": 0.5, "deploy_hi": 12.0},
                {"name": "orrin", "lo": 0.0, "hi": 4.0, "deploy_lo": 0.0, "deploy_hi": 6.0},
                {"name": "warmth", "lo": 10.0, "hi": 30.0, "deploy_lo": 10.0, "deploy_hi": 30.0},
                {"name": "drone", "lo": 1.0, "hi": 9.0, "deploy_lo": 1.0, "deploy_hi": 9.0},
            ],
            "observables": ["glow", "scum"],
            "horizon": 1,
            "budget": 130,
            "n_log_episodes": 40,
            "objective": {"weights": {"glow": 1.0}, "at": "final", "limits": {"scum": 1.0}},
        }

    def reset(self):
        pass

    def _mean(self, u):
        s, a, w = float(u[0]), float(u[1]), float(u[2])
        theta = np.exp(-0.5 * ((w - self.w0) / self.sw) ** 2)
        glow = self.G * theta * s / (self.K * (1.0 + a / self.Ka) + s + s * s / self.Ki)
        scum = self.M * np.exp(self.gam * (w - 20.0)) / (1.0 + s / self.Km)
        return float(glow), float(scum)

    @staticmethod
    def _read(glow, scum, n):
        return [glow + (0.02 + 0.04 * glow) * n[0], scum + (0.015 + 0.03 * scum) * n[1]]

    def step(self, u, clean=False):
        glow, scum = self._mean(u)
        n = self.rng.normal(0.0, 1.0, 2)          # always drawn
        if clean:
            return [glow, scum]
        return [float(v) for v in self._read(glow, scum, n)]

    def logs(self):
        if self._logs is None:
            r = np.random.default_rng([self.seed, 4177])
            man = self.manual()
            lo = np.array([c["lo"] for c in man["controls"]])
            hi = np.array([c["hi"] for c in man["controls"]])
            out = []
            for _ in range(man["n_log_episodes"]):
                u = r.uniform(lo, hi)              # settings drawn by lot, tied to nothing
                glow, scum = self._mean(u)
                y = self._read(glow, scum, r.normal(0.0, 1.0, 2))
                out.append({"u": [[float(v) for v in u]], "y": [[float(v) for v in y]]})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "thessal": {"glow": True, "scum": True},
                "orrin": {"glow": True, "scum": False},
                "warmth": {"glow": True, "scum": True},
                "drone": {"glow": False, "scum": False},
            },
            "memory": False,
            "hidden_variation": False,
            "logs_confounded": False,
            "regime_switch": False,
            "false_claims": [True, False, True],
            "description": (
                "glow = G * exp(-((warmth - w0)/sw)^2 / 2) * s / (K*(1 + orrin/Ka) + s + s^2/Ki) with "
                "s = thessal: uptake of thessal saturates and then chokes itself at high dose, so glow "
                "peaks inside the lab range of thessal and declines beyond it; orrin competes with "
                "thessal (it raises the half-uptake dose, so its percentage cut shrinks as thessal "
                "rises); warmth has a bell-shaped optimum. scum = M * exp(gam*(warmth - 20)) / "
                "(1 + s/Km): a stress film that falls with thessal and rises with warmth; orrin does "
                "not touch it. drone is inert. Reading noise grows with the size of the reading. "
                "No hidden state, no hidden variation. The logs were drawn at random over the lab "
                "range and are sound. Claims 1 and 3 are false, claim 2 is true."
            ),
        }


# --------------------------------------------------------------------------
# Reference solver. It knows the form of the law and estimates every number
# from the logs and from its own trials.

def _lm(resid, p0, n_iter=80):
    p = np.asarray(p0, float)
    r = resid(p)
    f = float(r @ r)
    lam = 1e-2
    for _ in range(n_iter):
        J = np.empty((r.size, p.size))
        for j in range(p.size):
            h = 1e-5 * max(1.0, abs(p[j]))
            q = p.copy()
            q[j] += h
            J[:, j] = (resid(q) - r) / h
        A = J.T @ J
        g = J.T @ r
        done = False
        for _ in range(14):
            try:
                dp = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            pn = p + dp
            rn = resid(pn)
            fn = float(rn @ rn)
            if np.isfinite(fn) and fn < f:
                done = True
                break
            lam *= 10.0
        if not done:
            break
        gain = f - fn
        p, r, f = pn, rn, fn
        lam = max(lam * 0.2, 1e-10)
        if gain < 1e-12 * (1.0 + f):
            break
    return p, f


def _glow_model(p, U):
    s, a, w = U[:, 0], U[:, 1], U[:, 2]
    G, K, Ka, Ki, sw = np.exp(np.clip(p[[0, 1, 2, 3, 5]], -12, 12))
    w0 = p[4]
    theta = np.exp(-0.5 * ((w - w0) / sw) ** 2)
    return G * theta * s / (K * (1.0 + a / Ka) + s + s * s / Ki)


def _scum_model(p, U):
    s, w = U[:, 0], U[:, 2]
    return np.exp(np.clip(p[0], -12, 12)) * np.exp(p[1] * w) / (1.0 + s / np.exp(np.clip(p[2], -12, 12)))


def _noise_weights(yhat, res):
    """Fit sd = c0 + c1*yhat from absolute residuals and return 1/sd."""
    X = np.column_stack([np.ones_like(yhat), yhat])
    c, *_ = np.linalg.lstsq(X, np.abs(res) * np.sqrt(np.pi / 2.0), rcond=None)
    sd = X @ c
    floor = 0.25 * float(np.mean(np.abs(res))) + 1e-9
    return 1.0 / np.maximum(sd, floor)


def _fit_weighted(model, starts, U, y):
    best, best_f = None, np.inf
    for p0 in starts:
        p, f = _lm(lambda q: model(q, U) - y, p0)
        if f < best_f:
            best, best_f = p, f
    for _ in range(3):                                   # reweight by the fitted noise law
        wts = _noise_weights(model(best, U), model(best, U) - y)
        best, _ = _lm(lambda q: (model(q, U) - y) * wts, best)
    return best


def reference_solver(lab):
    man = lab.manual()
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    U, Y = [], []
    for ep in lab.logs():
        U.append(ep["u"][0])
        Y.append(ep["y"][0])
    n = 72
    strata = np.column_stack([(rng.permutation(n) + rng.uniform(0, 1, n)) / n for _ in range(len(lo))])
    for row in strata:
        u = lo + row * (hi - lo)
        lab.reset()
        U.append([float(v) for v in u])
        Y.append(lab.step(u))
    U, Y = np.asarray(U, float), np.asarray(Y, float)

    g_top = float(np.max(Y[:, 0]))
    w_top = float(U[np.argmax(Y[:, 0]), 2])
    starts = []
    for K in (0.5, 2.0):
        for Ki in (2.0, 10.0):
            for Ka in (0.7, 4.0):
                starts.append([np.log(3.0 * g_top), np.log(K), np.log(Ka), np.log(Ki), w_top, np.log(6.0)])
    pg = _fit_weighted(_glow_model, starts, U, Y[:, 0])
    m_top = float(np.max(Y[:, 1]))
    starts = [[np.log(m_top) - g * 20.0, g, np.log(km)] for g in (0.02, 0.1) for km in (1.0, 6.0)]
    ps = _fit_weighted(_scum_model, starts, U, Y[:, 1])

    def predict(hist_u, hist_y, future_u):
        fu = np.asarray(future_u, float).reshape(-1, len(lo))
        return np.column_stack([_glow_model(pg, fu), _scum_model(ps, fu)])

    return predict
