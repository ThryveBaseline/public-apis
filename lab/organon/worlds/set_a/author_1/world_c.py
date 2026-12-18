"""World C. Kettle pools of the Asha vent field. Twenty-four watches per pool."""
import numpy as np

_T = 24
_N_LOG = 8


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.rng = np.random.default_rng(self.seed)
        if variant:
            f = np.random.default_rng(6300 + int(variant)).uniform(0.8, 1.2, 10)
        else:
            f = np.ones(10)
        self.Km = 3.0 * f[0]        # dissolved vitrine at which the mat feeds at half its pace
        self.V0 = 1.4 * f[1]        # typical top feeding pace of a pool's mat, per watch
        self.h0 = 1.5 * f[2]        # most vitrine cold water holds
        self.h1 = 1.5 * f[3]        # extra the water holds per stone's worth of heat
        self.k0 = 0.06 * f[4]       # share of the shortfall that grit gives back per watch, paddle still
        self.k1 = 0.60 * f[5]       # extra share at full paddle
        self.kap = 3.0 * f[6]       # tint per unit of dissolved vitrine
        self.gam = 2.0 * f[7]       # fume per unit of vitrine eaten
        self.lam = 0.45 * f[8]      # share of the gap to the stones' heat the pool closes per watch
        self.eta = 0.10 * f[9]      # share of loose grit that sets hard per watch
        self.V = self.V0
        self.x = 0.0
        self.z = 0.0
        self.tau = 0.0
        self._logs = None

    def manual(self):
        return {
            "name": "Kettle pools of the Asha vent field",
            "story": (
                "In the Asha vent field keepers work kettle pools lined with a felt of grey mat-weed. "
                "A run starts with a cold pool scoured to bare stone and refilled with clear water, "
                "and lasts twenty-four watches; every run uses a different pool. Each watch the "
                "keeper sets four things: how much vitrine liquor is dripped in (`drip`, in ladles), "
                "how many ember-stones sit under the pool (`ember`, in stones; part-stones are "
                "allowed), how fast the paddle turns (`churn`, as a share of full speed) and how much "
                "of the pool lies under shade-cloth (`veil`, as a share). At the end of each watch "
                "two readings are taken: the colour of the water (`tint`, in hues) and the fume the "
                "pool gave off during the watch (`fume`, in puffs). A few runs written up by earlier "
                "keepers are on file. Pools in the upper field will be dripped harder and heated "
                "with more stones than the trial pools allow."
            ),
            "claims": [
                "In a run kept at the same number of ember-stones throughout, there is a tint that "
                "no amount of drip can push the water beyond.",
                "Ember-stones do not move tint; heating a pool never changes its colour.",
                "Once the drip is shut off, how fast tint falls depends only on the tint at that "
                "moment and on the settings from then on, not on how much was dripped in earlier "
                "watches.",
            ],
            "controls": [
                {"name": "drip", "lo": 0.0, "hi": 1.6, "deploy_lo": 0.0, "deploy_hi": 2.4},
                {"name": "ember", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.4},
                {"name": "churn", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
                {"name": "veil", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["tint", "fume"],
            "horizon": _T,
            "budget": 700,
            "n_log_episodes": _N_LOG,
            "objective": None,
        }

    # one watch in one pool; pure function of the state
    def _watch(self, x, z, tau, V, u):
        d, E, c = float(u[0]), float(u[1]), float(u[2])
        tau = tau + self.lam * (E - tau)              # the pool creeps towards the stones' heat
        x1 = x + d                                    # the drip dissolves
        eaten = V * x1 / (self.Km + x1)               # the mat feeds, at a pace that tops out
        x2 = x1 - eaten                               # never below zero: the mat cannot eat it all
        h = self.h0 + self.h1 * tau                   # what the water can hold at this heat
        if x2 > h:                                    # the surplus drops out as loose grit at once
            z = z + (x2 - h)
            x = h
        else:                                         # loose grit goes back into the water, slowly
            back = min(z, (self.k0 + self.k1 * c) * (h - x2))
            x = x2 + back
            z = z - back
        z = z * (1.0 - self.eta)                      # some loose grit sets hard for good
        return self.kap * x, self.gam * eaten, x, z, tau

    @staticmethod
    def _read(tint, fume, churn, n):
        return [tint + 0.04 * (1.0 + 2.0 * churn) * n[0], fume + (0.01 + 0.03 * fume) * n[1]]

    def reset(self):
        self.V = self.V0 * self.rng.uniform(0.7, 1.3)      # how thick this pool's mat is, never shown
        self.x = 0.0                                       # clear water
        self.z = 0.0                                       # bare stone
        self.tau = 0.0                                     # cold pool

    def step(self, u, clean=False):
        tint, fume, self.x, self.z, self.tau = self._watch(self.x, self.z, self.tau, self.V, u)
        n = self.rng.normal(0.0, 1.0, 2)                   # always drawn
        if clean:
            return [float(tint), float(fume)]
        return [float(v) for v in self._read(tint, fume, float(u[2]), n)]

    def logs(self):
        if self._logs is None:
            r = np.random.default_rng([self.seed, 6377])
            man = self.manual()
            lo = np.array([c["lo"] for c in man["controls"]])
            hi = np.array([c["hi"] for c in man["controls"]])
            out = []
            for _ in range(_N_LOG):
                V = self.V0 * r.uniform(0.7, 1.3)
                x, z, tau = 0.0, 0.0, 0.0
                us, ys = [], []
                u = r.uniform(lo, hi)
                for t in range(_T):
                    if t % 3 == 0:                         # settings redrawn by lot every third watch
                        u = r.uniform(lo, hi)
                    tint, fume, x, z, tau = self._watch(x, z, tau, V, u)
                    y = self._read(tint, fume, float(u[2]), r.normal(0.0, 1.0, 2))
                    us.append([float(v) for v in u])
                    ys.append([float(v) for v in y])
                out.append({"u": us, "y": ys})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "drip": {"tint": True, "fume": True},
                "ember": {"tint": True, "fume": True},
                "churn": {"tint": True, "fume": True},
                "veil": {"tint": False, "fume": False},
            },
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": False,
            "regime_switch": True,
            "false_claims": [False, True, True],
            "description": (
                "Three hidden states, all zero at reset: dissolved vitrine x, loose grit z on the pool "
                "floor, and the pool's heat tau. Each watch: tau closes a share lam of its gap to "
                "ember; the drip adds to x; the mat eats V*x/(Km + x), a pace that tops out at V, "
                "where V is a hidden per-pool value drawn at reset (0.7 to 1.3 times a typical "
                "value); fume = gam * eaten. The water can hold at most h = h0 + h1*tau. If x is "
                "above h the surplus drops out at once as loose grit (x = h, z grows): an abrupt "
                "change of law at a threshold of the hidden state, which gives tint = kap*x a ceiling "
                "set by the pool's heat. If x is below h, loose grit goes back into the water at "
                "(k0 + k1*churn) * (h - x) per watch until none is left. At the end of each watch a "
                "share eta of the loose grit sets hard and is lost for good. Apart from that loss "
                "matter is conserved: what was dripped is in the water, in the grit, or eaten. So "
                "ember and churn do nothing in a pool that has never reached its ceiling, ember moves "
                "tint (with a lag) in a pool at its ceiling, and after heavy dripping the loose grit "
                "holds tint up long after the drip stops, for a time that depends on how much surplus "
                "was laid down and how long ago. veil is inert. Tint noise grows with churn, fume "
                "noise with fume. The filed runs were set by lot over the whole lab range and are "
                "sound. Claim 1 is true, claims 2 and 3 are false."
            ),
        }


# --------------------------------------------------------------------------
# Reference solver. It knows the form of the law and estimates every number
# from its own runs.

def _simulate(par, V, U):
    """par: Km, h0, h1, k0, k1, kap, gam, lam, eta. V: (n,). U: (n, T, 4).

    Returns tint and fume, each (n, T)."""
    Km, h0, h1, k0, k1, kap, gam, lam, eta = par
    lam, eta = min(lam, 1.0), min(eta, 1.0)
    n, T = U.shape[0], U.shape[1]
    x, z, tau = np.zeros(n), np.zeros(n), np.zeros(n)
    tint, fume = np.zeros((n, T)), np.zeros((n, T))
    for t in range(T):
        d, E, c = U[:, t, 0], U[:, t, 1], U[:, t, 2]
        tau = tau + lam * (E - tau)
        x1 = x + d
        eaten = V * x1 / (Km + x1)
        x2 = np.maximum(x1 - eaten, 0.0)
        h = h0 + h1 * tau
        over = x2 > h
        back = np.minimum(z, np.minimum(k0 + k1 * c, 1.0) * np.maximum(h - x2, 0.0))
        x = np.where(over, h, x2 + back)
        z = np.where(over, z + (x2 - h), z - back) * (1.0 - eta)
        tint[:, t] = kap * x
        fume[:, t] = gam * eaten
    return tint, fume


def _lm_blocks(resid, pg, pe, n_iter=80):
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
            h = 1e-4 * max(1.0, abs(pg[j]))
            q = pg.copy()
            q[j] += h
            J[:, j] = ((resid(q, pe) - r) / h).ravel()
        h = 1e-4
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
    rng = np.random.default_rng(2)
    kinds = ["light", "load", "free", "load", "light", "load", "free", "load",
             "free", "load", "light", "load", "free", "load", "free", "load"]
    n_ep = len(kinds)
    U = np.zeros((n_ep, T, 4))
    Y = np.zeros((n_ep, T, 2))
    load_end = {}
    n_load = 0
    for i in range(n_ep):
        seq = np.zeros((T, 4))
        kind = kinds[i]
        if kind == "light":                       # light drips under full heat
            t = 0
            while t < T:
                d = int(rng.integers(2, 6))
                seq[t:t + d, 0] = lo[0] + rng.uniform(0.0, 0.3) * (hi[0] - lo[0])
                seq[t:t + d, 2] = rng.uniform(lo[2], hi[2])
                t += d
            seq[:, 1] = hi[1]
        elif kind == "load":                      # heavy drips at steady heat, then little or none
            cut = int(rng.integers(7, 11))
            e1 = lo[1] + (hi[1] - lo[1]) * (n_load % 3) / 2.0
            seq[:cut, 0] = lo[0] + rng.uniform(0.85, 1.0) * (hi[0] - lo[0])
            seq[:cut, 1] = e1
            seq[:cut, 2] = rng.uniform(lo[2], hi[2])
            load_end[i] = (cut, e1)
            t = cut
            while t < T:
                d = int(rng.integers(4, 8))
                seq[t:t + d, 0] = lo[0] + rng.uniform(0.0, 0.25) * (hi[0] - lo[0]) * (rng.uniform() < 0.5)
                seq[t:t + d, 1] = rng.uniform(lo[1], hi[1])
                seq[t:t + d, 2] = lo[2] + (hi[2] - lo[2]) * rng.choice([0.0, 0.5, 1.0])
                t += d
            n_load += 1
        else:                                     # free-running pieces
            t = 0
            while t < T:
                d = int(rng.integers(2, 6))
                seq[t:t + d] = rng.uniform(lo, hi)
                t += d
        seq[:, 3] = rng.uniform(lo[3], hi[3])
        lab.reset()
        for t in range(T):
            Y[i, t] = lab.step(seq[t])
        U[i] = seq
    tint, fume = Y[:, :, 0], Y[:, :, 1]

    # ---- rough values from simple balances
    light = [i for i in range(n_ep) if kinds[i] == "light"]
    dt = np.diff(np.concatenate([np.zeros((n_ep, 1)), tint], axis=1), axis=1)
    X = np.column_stack([dt[light].ravel(), fume[light].ravel()])
    c, *_ = np.linalg.lstsq(X, U[light, :, 0].ravel(), rcond=None)
    kap0, gam0 = 1.0 / max(c[0], 1e-3), 1.0 / max(c[1], 1e-3)
    x_prev = np.concatenate([np.zeros((n_ep, 1)), tint[:, :-1]], axis=1) / kap0
    x1 = np.maximum(x_prev + U[:, :, 0], 1e-6)
    eaten = fume / gam0
    best = None
    for Km in np.geomspace(0.3, 30.0, 40):
        phi = x1 / (Km + x1)
        V = (eaten * phi).sum(axis=1) / np.maximum((phi * phi).sum(axis=1), 1e-9)
        sse = float(((eaten - V[:, None] * phi) ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, Km, V)
    _, Km0, V_init = best
    ce = np.array([[1.0, e1] for (_, e1) in load_end.values()])
    cy = np.array([tint[i, cut - 2:cut].mean() / kap0 for i, (cut, _) in load_end.items()])
    c, *_ = np.linalg.lstsq(ce, cy, rcond=None)
    h00, h10 = max(c[0], 1e-2), max(c[1], 1e-2)

    w_t = np.full(tint.shape, 1.0 / max(tint.std(), 1e-6))      # one weight per reading
    w_f = np.full(fume.shape, 1.0 / max(fume.std(), 1e-6))

    def resid(pg, pe):
        t_hat, f_hat = _simulate(np.exp(np.clip(pg, -12, 12)), np.exp(np.clip(pe, -5, 5)), U)
        return np.concatenate([(t_hat - tint) * w_t, (f_hat - fume) * w_f], axis=1)

    best = None
    for k00, k10 in ((0.05, 0.3), (0.2, 0.5)):
        for lam0 in (0.25, 0.7):
            for eta0 in (0.02, 0.15):
                start = np.log([Km0, h00, h10, k00, k10, kap0, gam0, lam0, eta0])
                pg, pe, f = _lm_blocks(resid, start, np.log(np.maximum(V_init, 1e-3)))
                if best is None or f < best[2]:
                    best = (pg, pe, f)
    pg, pe, _ = best

    # ---- how noisy each reading is, from what is left over: tint by churn, fume by its own size
    t_hat, f_hat = _simulate(np.exp(pg), np.exp(pe), U)
    rt, rf = np.abs(tint - t_hat) * np.sqrt(np.pi / 2.0), np.abs(fume - f_hat) * np.sqrt(np.pi / 2.0)
    ct, *_ = np.linalg.lstsq(np.column_stack([np.ones(rt.size), U[:, :, 2].ravel()]), rt.ravel(), rcond=None)
    cf, *_ = np.linalg.lstsq(np.column_stack([np.ones(rf.size), f_hat.ravel()]), rf.ravel(), rcond=None)
    floor_t, floor_f = 0.3 * float(rt.mean()) + 1e-9, 0.3 * float(rf.mean()) + 1e-9

    def sd_tint(churn):
        return np.maximum(ct[0] + ct[1] * churn, floor_t)

    def sd_fume(level):
        return np.maximum(cf[0] + cf[1] * np.maximum(level, 0.0), floor_f)

    w_t, w_f = 1.0 / sd_tint(U[:, :, 2]), 1.0 / sd_fume(f_hat)
    pg, pe, _ = _lm_blocks(resid, pg, pe)
    par = np.exp(pg)
    V_mid = float(np.exp(pe).mean())

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float)
        hy = np.asarray(hist_y, float)
        fu = np.asarray(future_u, float)
        k = len(hu)
        cand = V_mid * np.linspace(0.4, 1.9, 1501)              # how thick this pool's mat is
        Uh = np.broadcast_to(hu[None], (len(cand), k, 4))
        t_hat, f_hat = _simulate(par, cand, Uh)
        sse = (((t_hat - hy[None, :, 0]) / sd_tint(hu[None, :, 2])) ** 2).sum(axis=1) \
            + (((f_hat - hy[None, :, 1]) / sd_fume(hy[None, :, 1])) ** 2).sum(axis=1)
        V = cand[int(np.argmin(sse))]
        full = np.concatenate([hu, fu])[None]
        t_hat, f_hat = _simulate(par, np.array([V]), full)
        return np.column_stack([t_hat[0, k:], f_hat[0, k:]])

    return predict
