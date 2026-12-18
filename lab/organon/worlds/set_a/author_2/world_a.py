"""World A: the Varn coupler on its bench (one setting per trial)."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.seed = int(seed)
        self.variant = int(variant)
        self.rng = np.random.default_rng(self.seed)
        v = np.random.default_rng(4100 + self.variant)      # numbers depend on the variant only
        s = v.uniform(0.7, 1.3, 9) if self.variant else np.ones(9)
        self.e2 = 10.0 * s[0]       # ceiling of the squared field
        self.xh = 1.3 * s[1]        # exciter level at which the field is half its ceiling
        self.ri = 1.2 * s[2]        # inner hindrance of the drum, in take-off notches
        self.hk = 6.0 * s[3]        # warmth per unit of inner loss, louvre shut
        self.gv = 1.8 * s[4]        # extra shedding per unit of louvre opening
        self.w0 = 2.0 * s[5]        # resting warmth reading
        self.b0 = 0.5 * s[6]        # zero offset of the strap meter
        self.ms = 2.2 * s[7]        # strap meter scale
        self.ma = 0.25 * s[8]       # strap meter pick-up of shell warmth
        self._logs = None

    def manual(self):
        return {
            "name": "Varn coupler bench",
            "story": "A sealed rotary coupler pulled from a wrecked survey tender, clamped to a bench. "
                     "Four knobs: the exciter level (tals), the take-off notch, the louvre opening on the "
                     "shell, and a small trimmer marked only with a glyph. Three gauges: shaft yield (kem), "
                     "shell warmth (dor), and an older strap-on yield meter of a different make that reads "
                     "in its own units. Each trial sets the knobs, waits for the needles to settle and "
                     "takes one reading. The shell must not be run hotter than the stated warmth. The "
                     "previous crew left a notebook of settled readings and three remarks.",
            "claims": [
                "Shaft yield keeps rising as the take-off notch is raised, at any exciter level.",
                "The glyph trimmer moves none of the three gauges.",
                "Opening the louvre changes neither of the two yield readings.",
            ],
            "controls": [
                {"name": "exciter", "lo": 0.2, "hi": 2.0, "deploy_lo": 0.2, "deploy_hi": 3.2},
                {"name": "takeoff", "lo": 0.4, "hi": 3.4, "deploy_lo": 0.4, "deploy_hi": 6.8},
                {"name": "louvre", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
                {"name": "trimmer", "lo": -1.0, "hi": 1.0, "deploy_lo": -1.0, "deploy_hi": 1.0},
            ],
            "observables": ["yield", "warmth", "strap_yield"],
            "horizon": 1,
            "budget": 100,
            "n_log_episodes": 40,
            "objective": {"weights": {"yield": 1.0}, "at": "final", "limits": {"warmth": 3.5}},
        }

    def reset(self):
        pass                                                  # nothing carries over between trials

    def _law(self, u):
        x, r, v = float(u[0]), float(u[1]), float(u[2])       # the trimmer is not connected to anything
        field2 = self.e2 * x * x / (x + self.xh) ** 2
        den = (r + self.ri) ** 2
        y = field2 * r / den
        loss = field2 * self.ri / den
        w = self.w0 + self.hk * loss / (1.0 + self.gv * v)
        s = self.b0 + self.ms * y + self.ma * w
        return y, w, s, v

    def step(self, u, clean=False):
        y, w, s, v = self._law(u)
        z = self.rng.normal(0.0, 1.0, 3)                      # always three draws
        if clean:
            return [y, w, s]
        return [y + (0.008 + 0.03 * y) * z[0],
                w + 0.04 * (1.0 + 2.0 * v) * z[1],
                s + 0.03 * z[2]]

    def logs(self):
        if self._logs is None:
            man = self.manual()
            r = np.random.default_rng(self.seed * 7 + 311)
            w = World(self.seed + 90001, self.variant)        # separate noise stream
            out = []
            for _ in range(man["n_log_episodes"]):
                u = [float(r.uniform(c["lo"], c["hi"])) for c in man["controls"]]   # settings drawn by lot
                w.reset()
                out.append({"u": [u], "y": [w.step(u)]})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "exciter": {"yield": True, "warmth": True, "strap_yield": True},
                "takeoff": {"yield": True, "warmth": True, "strap_yield": True},
                "louvre": {"yield": False, "warmth": True, "strap_yield": True},
                "trimmer": {"yield": False, "warmth": False, "strap_yield": False},
            },
            "memory": False,
            "hidden_variation": False,
            "logs_confounded": False,
            "regime_switch": False,
            "false_claims": [True, False, True],
            "description": (
                "Squared field F = e2 x^2/(x+xh)^2 saturates with the exciter x. Yield = F r/(r+ri)^2 has "
                "an optimum at take-off r = ri (inner hindrance). Inner loss = F ri/(r+ri)^2; warmth = "
                "w0 + hk loss/(1 + gv louvre). The strap meter reads b0 + ms yield + ma warmth, so it "
                "responds to the louvre while the true yield does not. The trimmer is inert. Yield noise "
                "grows with yield, warmth noise grows with louvre opening. Logs are settings drawn at "
                "random, hence sound."),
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
        for _ in range(12):
            try:
                dp = np.linalg.solve(A + lam * (np.diag(np.diag(A)) + 1e-12 * np.eye(len(p))), -g)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            r2 = fun(p + dp)
            c2 = float(r2 @ r2)
            if np.isfinite(c2) and c2 < c:
                done = c - c2 < 1e-12 * max(c, 1e-300)
                p, r, c, ok = p + dp, r2, c2, True
                lam = max(lam / 3.0, 1e-10)
                break
            lam *= 5.0
        if not ok or done:
            break
    return p, c


def reference_solver(lab):
    """Knows the form of the law; every number comes from the lab."""
    man = lab.manual()
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    n = 56
    U = np.empty((n, len(lo)))
    for j in range(len(lo)):                                  # one stratum per trial on every knob
        U[:, j] = lo[j] + (hi[j] - lo[j]) * (rng.permutation(n) + rng.uniform(0.0, 1.0, n)) / n
    Y = []
    for u in U:
        lab.reset()
        Y.append(lab.step(u))
    Y = np.asarray(Y, float)

    def shapes(U_, xh, ri):
        x, r = U_[:, 0], U_[:, 1]
        f = x * x / (x + xh) ** 2
        return f * r / (r + ri) ** 2, f / (r + ri) ** 2

    def fit(U_, Y_):
        v = U_[:, 2]
        # stage 1, yield alone: scale * x^2/(x+xh)^2 * r/(r+ri)^2, weights from the residual pattern
        wts = np.ones(len(U_))
        best, sy = None, None
        for _ in range(3):
            def res(p):
                g, _ = shapes(U_, np.exp(p[1]), np.exp(p[2]))
                return (Y_[:, 0] - np.exp(p[0]) * g) * wts
            cands = []
            for a in (0.4, 1.0, 2.5):
                for b in (0.4, 1.0, 2.5):
                    g, _ = shapes(U_, a, b)
                    sc = max(float((g * Y_[:, 0]).sum() / (g * g).sum()), 1e-6)
                    cands.append(_lm(res, [np.log(sc), np.log(a), np.log(b)]))
            best = min(cands, key=lambda t: t[1])[0]
            g, _ = shapes(U_, np.exp(best[1]), np.exp(best[2]))
            yhat = np.exp(best[0]) * g
            A = np.column_stack([np.ones(len(U_)), yhat])
            aby, *_ = np.linalg.lstsq(A, np.abs(Y_[:, 0] - yhat), rcond=None)
            floor_y = 0.25 * np.abs(Y_[:, 0] - yhat).mean() + 1e-9
            sy = np.maximum(A @ aby, floor_y)
            wts = 1.0 / sy
        g, q = shapes(U_, np.exp(best[1]), np.exp(best[2]))
        yhat = np.exp(best[0]) * g
        # stage 2, warmth alone: w0 + H q/(1 + gv louvre)
        wts = np.ones(len(U_))
        pw, sw = None, None
        for _ in range(3):
            def resw(p):
                return (Y_[:, 1] - p[0] - np.exp(p[1]) * q / (1.0 + np.exp(p[2]) * v)) * wts
            cands = [_lm(resw, [float(Y_[:, 1].min()), np.log(max(np.ptp(Y_[:, 1]) / max(q.max(), 1e-9), 1e-6)), np.log(a)])
                     for a in (0.3, 1.0, 3.0)]
            pw = min(cands, key=lambda t: t[1])[0]
            what = pw[0] + np.exp(pw[1]) * q / (1.0 + np.exp(pw[2]) * v)
            A = np.column_stack([np.ones(len(U_)), v])
            abw, *_ = np.linalg.lstsq(A, np.abs(Y_[:, 1] - what), rcond=None)
            sw = np.maximum(A @ abw, 0.25 * np.abs(Y_[:, 1] - what).mean() + 1e-9)
            wts = 1.0 / sw
        what = pw[0] + np.exp(pw[1]) * q / (1.0 + np.exp(pw[2]) * v)
        # stage 3, strap meter: offset + scale * yield + pick-up * warmth, on fitted values
        A = np.column_stack([np.ones(len(U_)), yhat, what])
        cs, *_ = np.linalg.lstsq(A, Y_[:, 2], rcond=None)
        ss = float(np.abs(Y_[:, 2] - A @ cs).mean()) + 1e-9
        # stage 4, all three gauges together: the shared shape numbers are pinned by every gauge

        def res_all(p):
            g_, q_ = shapes(U_, np.exp(p[1]), np.exp(p[2]))
            y_ = np.exp(p[0]) * g_
            w_ = p[3] + np.exp(p[4]) * q_ / (1.0 + np.exp(p[5]) * v)
            s_ = p[6] + p[7] * y_ + p[8] * w_
            return np.concatenate([(Y_[:, 0] - y_) / sy, (Y_[:, 1] - w_) / sw, (Y_[:, 2] - s_) / ss])
        pa, _ = _lm(res_all, np.concatenate([best, pw, cs]), n_iter=200)
        return {"sc": np.exp(pa[0]), "xh": np.exp(pa[1]), "ri": np.exp(pa[2]), "w0": pa[3], "H": np.exp(pa[4]),
                "gv": np.exp(pa[5]), "cs": pa[6:9]}

    def model(m, U_):
        g, q = shapes(U_, m["xh"], m["ri"])
        y = m["sc"] * g
        w = m["w0"] + m["H"] * q / (1.0 + m["gv"] * U_[:, 2])
        s = m["cs"][0] + m["cs"][1] * y + m["cs"][2] * w
        return np.column_stack([y, w, s])

    m = fit(U, Y)
    # the notebook: use it only if it agrees with our own trials
    logs = lab.logs()
    if logs:
        UL = np.asarray([e["u"][0] for e in logs], float)
        YL = np.asarray([e["y"][0] for e in logs], float)
        own = np.sqrt(((Y - model(m, U)) ** 2).mean(axis=0)) + 1e-12
        theirs = np.sqrt(((YL - model(m, UL)) ** 2).mean(axis=0))
        if np.all(theirs < 2.0 * own):
            m = fit(np.vstack([U, UL]), np.vstack([Y, YL]))

    def predict(hist_u, hist_y, future_u):
        return model(m, np.asarray(future_u, float).reshape(-1, len(lo)))
    return predict
