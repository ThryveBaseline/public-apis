"""World B: a doping bath for kalvite wafers. One bath charge per episode, one wafer per step."""
import math

import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.variant = int(variant)
        self.rng = np.random.default_rng(self.seed)
        pv = np.random.default_rng(5200 + self.variant)

        def j(w):
            return float(pv.uniform(1.0 - w, 1.0 + w)) if self.variant else 1.0

        self.Mbar = 3.0 * j(0.20)        # typical dopant charge of a fresh bath, in scoops
        self.kap = 0.45 * j(0.30)        # how fast the taken share saturates with drive
        self.Kb = 2.0 * j(0.30)          # sludge level that halves the take
        self.rho = 0.9 * j(0.30)         # opacity units of sludge made per scoop taken up
        self.lam0 = 0.35 * j(0.25)       # share of sludge that settles per step in a still bath
        self.eta = 0.75 * j(0.15)        # how much of that settling full stirring suppresses
        self.delta = 0.05 * j(0.30)      # film gained by probe B per step per unit of sludge
        self.cu = 10.0 * j(0.30)         # grains reported per scoop taken up
        self.M = self.Mbar
        self.B = 0.0
        self.F = 0.0
        self._logs = None

    def manual(self):
        return {
            "name": "Kalvite doping bath",
            "story": "Kalvite wafers are doped one after another in a bath that is charged fresh "
                     "at the start of each run and then used for sixteen wafers. For every wafer the "
                     "operator sets the drive level of the immersion field, may add scoops of dopant "
                     "concentrate to the bath, sets the stirrer, and sets the tilt of the wafer "
                     "rack. After each wafer an assay reports the dopant it took up, in grains, and "
                     "two optical probes of different make report the opacity of the bath. The "
                     "archive holds earlier runs on this line. Production wants to run with "
                     "stronger drive and heavier top-ups than the test cell allows.",
            "claims": [
                "Raising the drive level lowers the uptake of the wafer being processed.",
                "A top-up scoop lifts the uptake of the same wafer it is added with.",
                "Probe B reads higher and higher relative to probe A as a run goes on.",
            ],
            "controls": [
                {"name": "drive_level", "lo": 0.2, "hi": 1.0, "deploy_lo": 0.2, "deploy_hi": 1.5},
                {"name": "topup_scoops", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.6},
                {"name": "stir_rate", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
                {"name": "rack_tilt", "lo": -10.0, "hi": 10.0, "deploy_lo": -15.0, "deploy_hi": 15.0},
            ],
            "observables": ["uptake_grains", "opacity_probe_a", "opacity_probe_b"],
            "horizon": 16,
            "budget": 240,
            "n_log_episodes": 14,
            "objective": {"weights": {"uptake_grains": 1.0}, "at": "mean",
                          "limits": {"opacity_probe_a": 3.0}},
        }

    def reset(self):
        self.M = self.Mbar * float(self.rng.uniform(0.7, 1.3))    # hidden: strength of this charge
        self.B = 0.0
        self.F = 0.0

    def step(self, u, clean=False):
        P, d, s, _tilt = [float(x) for x in u]
        s_in = min(max(s, 0.0), 1.0)                  # only used for the scatter of probe A
        share = 1.0 - math.exp(-self.kap * P)
        U = self.M * share / (1.0 + self.B / self.Kb)
        self.B = (1.0 - self.lam0 * (1.0 - self.eta * s)) * self.B + self.rho * U
        self.M = self.M - U + d                       # what the wafer takes leaves the bath
        self.F = self.F + self.delta * self.B
        y = [self.cu * U, self.B, self.B + self.F]
        e = self.rng.normal(0.0, 1.0, 3)              # always three draws
        if clean:
            return y
        # the assay scatters more on a big take; stirring throws bubbles past probe A
        return [float(y[0] + (0.08 + 0.03 * y[0]) * e[0]), float(y[1] + (0.05 + 0.10 * s_in) * e[1]),
                float(y[2] + 0.03 * e[2])]

    def logs(self):
        if self._logs is None:
            w = World(seed=self.seed * 7919 + 202, variant=self.variant)
            r = np.random.default_rng(self.seed * 104729 + 11)
            man = self.manual()
            T = man["horizon"]
            out = []
            for _ in range(man["n_log_episodes"]):
                w.reset()
                d = float(r.uniform(0.2, 0.8))
                s = float(r.uniform(0.0, 1.0))
                tilt = float(r.uniform(-10.0, 10.0))
                us, ys = [], []
                for t in range(T):
                    jit = r.normal(0.0, 1.0)
                    hop = r.uniform(0.0, 1.0, 4)
                    if t > 0 and hop[0] < 0.25:
                        d = float(0.2 + 0.6 * hop[1])
                        s = float(hop[2])
                        tilt = float(-10.0 + 20.0 * hop[3])
                    # The crew keeps its own books on the bath (a private assay of the fresh charge,
                    # then what went in and out, and how cloudy it is). None of that is archived.
                    # The weaker they judge the bath, the harder they drive it, but only partly.
                    weak = (1.0 + w.B / self.Kb) * self.Mbar / max(w.M, 1e-6)
                    P = float(np.clip(0.36 * math.sqrt(weak) + 0.02 * jit, 0.2, 1.0))
                    u = [P, d, s, tilt]
                    us.append(u)
                    ys.append(w.step(u))
                out.append({"u": us, "y": ys})
            self._logs = out
        return self._logs

    def truth(self):
        obs = ["uptake_grains", "opacity_probe_a", "opacity_probe_b"]
        yes = {o: True for o in obs}
        no = {o: False for o in obs}
        return {
            "edges": {"drive_level": dict(yes), "topup_scoops": dict(yes), "stir_rate": dict(yes),
                      "rack_tilt": dict(no)},
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": True,
            "regime_switch": False,
            "false_claims": [True, True, False],
            "description": (
                "Hidden states: dopant in the bath M (scoops), suspended sludge B, film F on probe B. "
                "At reset M = Mbar * U(0.7, 1.3) (hidden strength of the charge), B = F = 0. Each step: "
                "share = 1 - exp(-kap * drive); take U = M * share / (1 + B / Kb) (sludge inhibits the take); "
                "B <- (1 - lam0 * (1 - eta * stir)) * B + rho * U (the take makes sludge; sludge settles, and "
                "stirring keeps it suspended, so stirring raises opacity and through inhibition lowers later "
                "uptake); M <- M - U + topup (mass balance; a top-up only helps from the next wafer on); "
                "F <- F + delta * B (probe B fouls in proportion to its exposure). Readings: uptake = cu * U "
                "(noise grows with the reading), probe A = B (unbiased, but noisy and noisier the harder the "
                "bath is stirred), probe B = B + F (precise but drifting upward). Rack tilt does nothing. No abrupt change of law. The archive was made by "
                "a crew that kept private books on the bath (an unarchived assay of the fresh charge, what "
                "went in and out, how cloudy it was) and set the drive at every wafer from how weak they "
                "judged the bath, drive proportional to sqrt((1 + B / Kb) / M): harder for a weak bath but "
                "compensating only in part. Top-up, stirring and tilt were set by lot. Drive and uptake are "
                "therefore negatively related in the archive although drive raises uptake. "
                "Claim 1 (more drive lowers the uptake of the current wafer) is false, though the archive "
                "seems to show it; claim 2 (a top-up helps the same wafer) is false; claim 3 (probe B creeps "
                "above probe A) is true."),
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


def _simulate(g, m0, U):
    """Run the bath model for a stack of episodes. g: global numbers, m0: charge per episode,
    U: controls with shape (episodes, steps, 4). Returns readings (episodes, steps, 3)."""
    kap, Kb, rho, lam0, eta, delta, cu = g
    E, T = U.shape[0], U.shape[1]
    M = np.array(m0, float).copy()
    B = np.zeros(E)
    F = np.zeros(E)
    out = np.empty((E, T, 3))
    for t in range(T):
        share = 1.0 - np.exp(-kap * U[:, t, 0])
        take = M * share / (1.0 + B / Kb)
        B = (1.0 - lam0 * (1.0 - eta * U[:, t, 2])) * B + rho * take
        M = M - take + U[:, t, 1]
        F = F + delta * B
        out[:, t, 0] = cu * take
        out[:, t, 1] = B
        out[:, t, 2] = B + F
    return out


def reference_solver(lab):
    """Knows the form of the bath model. Every number comes from its own experiments.
    The archive is left out: nothing vouches for how its settings were chosen."""
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(47)
    n_ep = 8
    U = np.empty((n_ep, T, 4))
    Y = np.empty((n_ep, T, 3))
    for e in range(n_ep):
        lab.reset()
        t = 0
        while t < T:
            d = int(rng.integers(1, 5))
            u = rng.uniform(lo, hi)
            if e % 4 == 3:
                u[1] = lo[1]                          # some runs with no top-up: the bath runs down
            for _ in range(min(d, T - t)):
                U[e, t] = u
                Y[e, t] = lab.step(u)
                t += 1

    # rough starting values read off the data
    pa = Y[:, :, 1]
    X = np.column_stack([pa[:, :-1].ravel(), (pa[:, :-1] * U[:, 1:, 2]).ravel(), Y[:, 1:, 0].ravel()])
    c, *_ = np.linalg.lstsq(X, pa[:, 1:].ravel(), rcond=None)
    lam0 = float(np.clip(1.0 - c[0], 0.05, 0.9))
    eta = float(np.clip(c[1] / lam0, 0.05, 0.95))
    rho_over_cu = max(float(c[2]), 1e-3)
    gap = Y[:, :, 2] - Y[:, :, 1]
    delta = max(float(np.sum(np.diff(gap, axis=1) * pa[:, 1:]) / np.sum(pa[:, 1:] ** 2)), 1e-3)
    sd = Y.reshape(-1, 3).std(axis=0)

    def unpack(p):
        g = np.exp(p[:7])
        g[4] = 1.0 / (1.0 + np.exp(-p[4]))            # the stirring share stays between 0 and 1
        return g, np.exp(p[7:])

    def resid(p, W):
        g, m0 = unpack(p)
        return ((_simulate(g, m0, U) - Y) * W).ravel()

    W = np.ones_like(Y) / sd
    best = None
    for cu0 in (3.0, 10.0, 30.0):
        for kap0 in (0.3, 1.0):
            m0 = Y[:, 0, 0] / (cu0 * (1.0 - np.exp(-kap0 * U[:, 0, 0])))
            p0 = np.concatenate([np.log([kap0, 2.0 * np.median(pa) + 0.1, rho_over_cu * cu0, lam0]),
                                 [np.log(eta / (1.0 - eta))], np.log([delta, cu0]), np.log(m0)])
            p, f = _lm(lambda q: resid(q, W), p0, n_iter=60)
            if best is None or f < best[1]:
                best = (p, f)
    p = best[0]
    # reweight by what the residuals say about each instrument, then polish
    g, m0 = unpack(p)
    pred = _simulate(g, m0, U)
    R = np.abs(pred - Y)
    A = np.column_stack([np.ones(R[:, :, 0].size), pred[:, :, 0].ravel()])
    ab, *_ = np.linalg.lstsq(A, R[:, :, 0].ravel(), rcond=None)
    s_up = np.maximum(ab[0] + ab[1] * pred[:, :, 0], 0.25 * R[:, :, 0].mean() + 1e-6) * 1.2533
    s_a = np.sqrt(np.mean(R[:, :, 1] ** 2)) + 1e-9
    s_b = np.sqrt(np.mean(R[:, :, 2] ** 2)) + 1e-9
    W = np.stack([1.0 / s_up, np.full_like(s_up, 1.0 / s_a), np.full_like(s_up, 1.0 / s_b)], axis=2)
    p, _ = _lm(lambda q: resid(q, W), p, n_iter=60)
    g, m0 = unpack(p)
    lm_lo, lm_hi = float(np.log(m0.min()) - 1.0), float(np.log(m0.max()) + 1.0)
    noise = (max(float(ab[0]), 1e-3), max(float(ab[1]), 0.0), s_a, s_b)

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float).reshape(-1, 4)
        hy = np.asarray(hist_y, float).reshape(-1, 3)
        fu = np.asarray(future_u, float).reshape(-1, 4)
        k = len(hu)
        allu = np.vstack([hu, fu])[None, :, :]

        def cost(lm):
            pr = _simulate(g, [np.exp(lm)], hu[None, :, :])[0]
            su = (noise[0] + noise[1] * np.abs(pr[:, 0])) * 1.2533
            return float(np.sum(((pr[:, 0] - hy[:, 0]) / su) ** 2) + np.sum(((pr[:, 1] - hy[:, 1]) / noise[2]) ** 2)
                         + np.sum(((pr[:, 2] - hy[:, 2]) / noise[3]) ** 2))

        if k == 0:
            lm = 0.5 * (lm_lo + lm_hi)
        else:
            grid = np.linspace(lm_lo, lm_hi, 41)
            cs = [cost(v) for v in grid]
            i = int(np.argmin(cs))
            a, b = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
            for _ in range(40):                       # golden-section refinement
                c1 = b - 0.618 * (b - a)
                c2 = a + 0.618 * (b - a)
                if cost(c1) < cost(c2):
                    b = c2
                else:
                    a = c1
            lm = 0.5 * (a + b)
        return _simulate(g, [np.exp(lm)], allu)[0][k:]
    return predict
