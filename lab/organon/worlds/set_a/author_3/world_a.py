"""World A: a hot-press line for vessene panels. One panel per episode."""
import math

import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.variant = int(variant)
        self.rng = np.random.default_rng(self.seed)
        pv = np.random.default_rng(4100 + self.variant)

        def j(w):
            return float(pv.uniform(1.0 - w, 1.0 + w)) if self.variant else 1.0

        # stiffness branch
        self.S = 90.0 * j(0.30)          # stiffness of a fully set, undamaged, hardener-free network
        self.a1 = 0.11 * j(0.25)         # setting rate per beat per part hardener at 180 marks
        self.th1 = 30.0 * j(0.20)        # marks per e-fold of the setting rate
        self.a2 = 0.009 * j(0.25)        # scorch rate per beat at 180 marks
        self.th2 = 18.0 * j(0.15)        # marks per e-fold of the scorch rate
        self.p = 0.35 * j(0.30)          # softening per part of hardener left in the network
        # void branch
        self.V0 = 2.0 * j(0.30)          # void level per (part hardener)^gam below the blister point
        self.gam = 1.4 * j(0.20)
        self.J = 0.16 * j(0.30)          # extra void per mark above the blister point
        self.Hs = 196.0 + (float(pv.uniform(-5.0, 5.0)) if self.variant else 0.0)   # blister point
        self.beta = 0.30 * j(0.30)       # relief per vent pulse
        # instruments
        self.sn = 1.3
        self.vn0, self.vn1 = 0.03, 0.06
        self._logs = None

    def manual(self):
        return {
            "name": "Vessene panel press",
            "story": "A heated platen press sets panels of vessene, a filled resin mixed on the line "
                     "with a liquid hardener. For each panel the operator chooses the platen heat "
                     "(in marks on the heater dial), the number of beats the press stays closed, the "
                     "parts of hardener per part of resin, and how many times the press is cracked "
                     "open briefly to vent. After pressing, a flexure rig reports stiffness and an "
                     "ultrasonic scan reports a void index. The archive holds panels pressed on this "
                     "line earlier. The line will later be run with a hotter platen and longer presses "
                     "than the test cell allows.",
            "claims": [
                "Adding hardener always raises stiffness.",
                "Press time has no effect on the void index.",
                "With one part of hardener and a 12-beat press, stiffness keeps rising with platen "
                "heat all the way to the top of the lab range.",
            ],
            "controls": [
                {"name": "platen_heat", "lo": 140.0, "hi": 220.0, "deploy_lo": 140.0, "deploy_hi": 240.0},
                {"name": "press_beats", "lo": 2.0, "hi": 12.0, "deploy_lo": 2.0, "deploy_hi": 18.0},
                {"name": "hardener_parts", "lo": 0.4, "hi": 2.0, "deploy_lo": 0.4, "deploy_hi": 2.0},
                {"name": "vent_pulses", "lo": 0.0, "hi": 6.0, "deploy_lo": 0.0, "deploy_hi": 6.0},
            ],
            "observables": ["stiffness", "void_index"],
            "horizon": 1,
            "budget": 200,
            "n_log_episodes": 40,
            "objective": {"weights": {"stiffness": 1.0, "void_index": -3.0}, "at": "final",
                          "limits": {"void_index": 3.0}},
        }

    def reset(self):
        pass

    def _law(self, u):
        H, t, r, v = [float(x) for x in u]
        k1 = self.a1 * math.exp((H - 180.0) / self.th1)
        k2 = self.a2 * math.exp((H - 180.0) / self.th2)
        setting = 1.0 - math.exp(-k1 * t * r)
        stiff = self.S * setting * math.exp(-k2 * t) / (1.0 + self.p * r)
        void = (r ** self.gam) * (self.V0 + self.J * max(0.0, H - self.Hs)) / (1.0 + self.beta * v)
        return stiff, void

    def step(self, u, clean=False):
        stiff, void = self._law(u)
        e = self.rng.normal(0.0, 1.0, 2)             # always two draws
        if clean:
            return [stiff, void]
        return [float(stiff + self.sn * e[0]), float(void + (self.vn0 + self.vn1 * void) * e[1])]

    def logs(self):
        if self._logs is None:
            w = World(seed=self.seed * 7919 + 101, variant=self.variant)
            r = np.random.default_rng(self.seed * 104729 + 7)
            man = self.manual()
            lo = np.array([c["lo"] for c in man["controls"]])
            hi = np.array([c["hi"] for c in man["controls"]])
            out = []
            for _ in range(man["n_log_episodes"]):
                u = [float(x) for x in r.uniform(lo, hi)]     # settings were drawn by lot
                w.reset()
                out.append({"u": [u], "y": [w.step(u)]})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "platen_heat": {"stiffness": True, "void_index": True},
                "press_beats": {"stiffness": True, "void_index": False},
                "hardener_parts": {"stiffness": True, "void_index": True},
                "vent_pulses": {"stiffness": False, "void_index": True},
            },
            "memory": False,
            "hidden_variation": False,
            "logs_confounded": False,
            "regime_switch": True,
            "false_claims": [True, False, True],
            "description": (
                "No hidden state and no hidden variation; every panel is independent. "
                "Stiffness = S * (1 - exp(-k1 * beats * hardener)) * exp(-k2 * beats) / (1 + p * hardener), "
                "with k1 = a1 * exp((heat - 180) / th1) (setting, speeded by heat and by hardener) and "
                "k2 = a2 * exp((heat - 180) / th2) (scorch, which grows much faster with heat than setting "
                "does, th2 < th1). Hence an optimum heat that moves down as the press gets longer, and a "
                "hardener effect that changes sign: it helps an under-set panel and softens a fully set one. "
                "Void index = hardener^gam * (V0 + J * max(0, heat - Hs)) / (1 + beta * vents): flat in heat "
                "below a blister point Hs near 196 marks (inside the lab range) and rising linearly above "
                "it, an abrupt change of law at a control threshold. Press time does not touch voids and "
                "venting does not touch stiffness (both exactly). Stiffness noise is constant; void noise "
                "grows with the void level. The archive is a randomised trial campaign over the lab box "
                "(sound). Claims: hardener does not always raise stiffness (false claim), press time has "
                "no void effect (true), stiffness at 12 beats peaks below the top of the lab heat range "
                "(false claim)."),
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
        moved = False
        for _ in range(12):
            try:
                dp = np.linalg.solve(Hm + lam * (np.diag(np.diag(Hm)) + 1e-12 * np.eye(len(p))), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            q = p + dp
            rq = fun(q)
            fq = float(rq @ rq)
            if np.isfinite(fq) and fq < f:
                gain = f - fq
                p, r, f = q, rq, fq
                lam = max(lam / 3.0, 1e-10)
                moved = True
                break
            lam *= 4.0
        if not moved or gain < 1e-10 * max(f, 1e-30):
            break
    return p, f


def reference_solver(lab):
    """Knows the form of the two laws. Every number comes from experiments and the archive."""
    man = lab.manual()
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(31)
    href = 0.5 * (lo[0] + hi[0])                       # a reference heat for the parametrisation

    def run(u):
        lab.reset()
        return lab.step(u)

    U, Y = [], []
    for _ in range(50):                                # spread over the whole lab box
        u = rng.uniform(lo, hi)
        U.append(u)
        Y.append(run(u))
    # a ladder of heats in the upper half, each at short, medium and full press time with plenty
    # of hardener: the panel is fully set there, so what the longer press loses is damage alone
    for hf in (0.55, 0.70, 0.85, 1.0):
        for tf in (0.3, 0.65, 1.0):
            for _ in range(4):
                u = rng.uniform(lo, hi)
                u[0] = lo[0] + (hi[0] - lo[0]) * hf
                u[1] = lo[1] + (hi[1] - lo[1]) * tf
                u[2] = lo[2] + (hi[2] - lo[2]) * rng.uniform(0.5, 1.0)
                U.append(u)
                Y.append(run(u))
    for _ in range(12):                                # the hottest edge, to anchor what is carried beyond it
        u = rng.uniform(lo, hi)
        u[0] = lo[0] + (hi[0] - lo[0]) * rng.uniform(0.85, 1.0)
        U.append(u)
        Y.append(run(u))
    U, Y = np.asarray(U, float), np.asarray(Y, float)

    def stiff_model(p, X):
        S, la1, th1, la2, th2, pp = p
        dH = X[:, 0] - href
        k1 = np.exp(np.clip(la1 + dH / th1, -50, 50))
        k2 = np.exp(np.clip(la2 + dH / th2, -50, 50))
        return S * (1.0 - np.exp(-k1 * X[:, 1] * X[:, 2])) * np.exp(-k2 * X[:, 1]) / (1.0 + pp * X[:, 2])

    def void_model(p, X):
        lV, gam, lJ, Hs, lb = p
        ramp = np.maximum(0.0, X[:, 0] - Hs)
        return X[:, 2] ** gam * (np.exp(lV) + np.exp(lJ) * ramp) / (1.0 + np.exp(lb) * X[:, 3])

    def fit(X, Z):
        best, anyfit = None, None
        smax = float(Z[:, 0].max())
        for th1 in (20.0, 40.0):
            for th2 in (10.0, 20.0):
                for la2 in (-6.0, -4.5):
                    p0 = [1.6 * smax, -2.0, th1, la2, th2, 0.3]
                    p, f = _lm(lambda q: stiff_model(q, X) - Z[:, 0], p0)
                    if anyfit is None or f < anyfit[1]:
                        anyfit = (p, f)
                    if p[2] > 0 and p[4] > 0 and p[0] > 0 and (best is None or f < best[1]):
                        best = (p, f)
        ps = (best or anyfit)[0]
        zv = np.log(np.maximum(Z[:, 1], 1e-3))
        bestv = None
        for Hs in np.linspace(lo[0] + 5.0, hi[0] - 5.0, 15):
            p0 = [float(np.median(zv)), 1.0, -2.0, Hs, -1.0]
            p, f = _lm(lambda q: np.log(np.maximum(void_model(q, X), 1e-6)) - zv, p0)
            if bestv is None or f < bestv[1]:
                bestv = (p, f)
        pvv = bestv[0]
        # polish on the raw scale; the weights come from how the scatter grows with the level
        lev = void_model(pvv, X)
        Am = np.column_stack([np.ones(len(lev)), lev])
        ab, *_ = np.linalg.lstsq(Am, np.abs(lev - Z[:, 1]), rcond=None)
        w = 1.0 / np.maximum(ab[0] + ab[1] * lev, 0.2 * np.mean(np.abs(lev - Z[:, 1])) + 1e-9)
        p, f = _lm(lambda q: (void_model(q, X) - Z[:, 1]) * w, pvv)
        if np.all(np.isfinite(p)):
            pvv = p
        return ps, pvv

    ps, pvv = fit(U, Y)

    # the archive is free: pool it only if it agrees with the experiments
    L = lab.logs()
    if L:
        UL = np.asarray([ep["u"][0] for ep in L], float)
        YL = np.asarray([ep["y"][0] for ep in L], float)
        s_exp = np.sqrt(np.mean((stiff_model(ps, U) - Y[:, 0]) ** 2))
        s_log = np.sqrt(np.mean((stiff_model(ps, UL) - YL[:, 0]) ** 2))
        v_exp = np.sqrt(np.mean((np.log(np.maximum(void_model(pvv, U), 1e-6)) - np.log(np.maximum(Y[:, 1], 1e-3))) ** 2))
        v_log = np.sqrt(np.mean((np.log(np.maximum(void_model(pvv, UL), 1e-6)) - np.log(np.maximum(YL[:, 1], 1e-3))) ** 2))
        if s_log < 1.6 * s_exp and v_log < 1.6 * v_exp:
            ps, pvv = fit(np.vstack([U, UL]), np.vstack([Y, YL]))

    def predict(hist_u, hist_y, future_u):
        X = np.asarray(future_u, float).reshape(-1, 4)
        return np.column_stack([stiff_model(ps, X), void_model(pvv, X)])
    return predict
