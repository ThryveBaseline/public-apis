"""Held-out fixtures: this lab's translation of the four synthetic cases (A-D) supplied by
the other lab's independent physics task for the shared motor build. Written after the
planner was frozen. The planner is not changed for these runs.

Their model (settled observations, one reading per action):
  omega = (V - R tau / kt) / (ke + R b / kt),   i = (tau + b omega) / kt
  X(omega) = U omega^2 / (k - m omega^2 + j c omega)          [m], U complex [kg m]
  readings: y_i = i + bi, y_w = omega + bw, y_X = 1e6 X + bX (complex, um)
  calibrated speed reference: omega only (sd 0.1 rad/s)
Constants: kt = ke = 0.1, R0 = 0.5, b0 = 0.001, tau0 = 0.1, m = 1, c = 100, k = 1e5.
Noise sd: 0.01 A, 0.05 rad/s, 0.02 um per quadrature.

Two translations of their candidates:
  literal: each named candidate is a point hypothesis (token "@name", no free parameter).
           Insufficiency extensions free one mechanism at a time around that point.
  family:  each candidate becomes the family of its anomaly mechanisms, all free.
"""
import numpy as np

KT = KE = 0.1
NOMP = dict(R=0.5, tau=0.1, b=0.001, bi=0.0, bw=0.0, ur=0.0, ui=0.0, xr=0.0, xi=0.0)
MSPR = (1.0, 100.0, 1e5)
SIG = np.array([0.01, 0.05, 0.02, 0.02, 0.1])     # i, w (sensor), X re, X im, w (reference)

MECH = {   # mechanism -> [(param, null, scale, init)]  (init None = take from the point/nominal)
    "R": [("R", 0.5, 0.2, None)],
    "load": [("tau", 0.1, 0.05, None)],
    "drag": [("b", 0.001, 0.0005, None)],
    "ibias": [("bi", 0.0, 0.5, None)],
    "wbias": [("bw", 0.0, 2.0, None)],
    "imb": [("ur", 0.0, 1e-5, None), ("ui", 0.0, 1e-5, None)],
    "pickup": [("xr", 0.0, 0.5, None), ("xi", 0.0, 0.5, None)],
}
LIBRARY = ["R", "load", "drag", "ibias", "wbias", "imb", "pickup"]

POINTS = {
    "A_R": dict(R=1.0, tau=0.11),
    "A_load_bias": dict(tau=0.31, bi=-2.0),
    "B_imbalance": dict(ur=2e-5),
    "B_pickup": dict(ur=1e-5, xr=1.097561, xi=-0.121951),
    "C_load": dict(tau=0.1),
    "C_R_bias": dict(R=1.0, tau=0.0, bi=1.0),
    "D_nominal": dict(tau=0.1),
    "D_composite": dict(tau=0.205, bi=-1.0, bw=5.0),
}

ACTIONS = {   # action -> (cost, volts, reference channel only)
    "V11": (0, 11.0, False),
    "repeat_V11": (1, 11.0, False),
    "V13": (1, 13.0, False),
    "V13.1": (1, 13.1, False),
    "cal_speed_V11": (1, 11.0, True),
}


def reading(p, volts, ref):
    R, tau, b = p["R"], p["tau"], p["b"]
    w = (volts - R * tau / KT) / (KE + R * b / KT)
    i = (tau + b * w) / KT
    m, c, k = MSPR
    U = p["ur"] + 1j * p["ui"]
    X = 1e6 * U * w ** 2 / (k - m * w ** 2 + 1j * c * w) + (p["xr"] + 1j * p["xi"])
    nan = np.full_like(np.asarray(w, float), np.nan)
    if ref:
        return np.stack([nan, nan, nan, nan, w], -1)
    return np.stack([i + p["bi"], w + p["bw"], np.real(X), np.imag(X), nan], -1)


class SteadyWorld:
    def __init__(self, truth, candidates, actions, budget, seed=None):
        self.truth = dict(NOMP, **truth)
        self.candidates = [tuple(c) for c in candidates]
        self.actions = {a: ACTIONS[a][0] for a in actions}
        self.passive = "V11"
        self.sigma = SIG
        self.budget = budget
        self.library = LIBRARY
        self.rng = None if seed is None else np.random.default_rng(seed)

    @staticmethod
    def _split(fam):
        return [x for x in fam if x.startswith("@")], [x for x in fam if not x.startswith("@")]

    def name(self, fam):
        return "+".join(fam) if fam else "nominal"

    def _base(self, fam):
        toks, _ = self._split(fam)
        p = dict(NOMP)
        for t in toks:
            p.update(POINTS[t[1:]])
        return p

    def param_spec(self, fam):
        _, free = self._split(fam)
        base = self._base(fam)
        out = []
        for m in free:
            for nm, null, sc, _ in MECH[m]:
                out.append((nm, null, sc, base[nm]))
        return out

    def nests(self, small, big):
        ts, fs = self._split(small)
        tb, fb = self._split(big)
        return set(ts) == set(tb) and set(fs) < set(fb)

    def extend(self, fam, mech):
        toks, free = self._split(fam)
        return tuple(sorted(toks)) + tuple(sorted(set(free) | {mech}))

    def nu_free(self, fam):
        return []

    def nu_circular(self, fam):
        return []

    def nu_scale(self):
        return np.ones(4)

    def nu_init(self, fam, theta, action, y=None):
        return np.zeros(4)

    def clip(self, fam, theta):
        th = theta.copy()
        for k, (nm, _, _, _) in enumerate(self.param_spec(fam)):
            if nm == "R":
                th[k] = max(th[k], 0.05)
        return th

    def channels(self, action):
        ref = ACTIONS[action][2]
        return np.array([not ref, not ref, not ref, not ref, ref])

    def simulate(self, fam, TH, NUv, action):
        TH = np.atleast_2d(np.asarray(TH, float))
        B = max(TH.shape[0], np.atleast_2d(NUv).shape[0])
        base = self._base(fam)
        p = {k: np.full(B, v, float) for k, v in base.items()}
        for k, (nm, _, _, _) in enumerate(self.param_spec(fam)):
            p[nm] = TH[:, k]
        _, volts, ref = ACTIONS[action]
        return reading(p, volts, ref)[:, None, :]

    def starts(self, fam, data):
        return [np.array([s[3] for s in self.param_spec(fam)], float)]

    def summary(self, pred, action):
        names = ["i", "w", "Xr", "Xi", "wref"]
        return ";".join("%s=%.4f" % (n, v) for n, v in zip(names, pred[0]) if np.isfinite(v))

    def novelty(self, action, tried):
        seen = {(ACTIONS[a][1], ACTIONS[a][2]) for a in tried}
        return int((ACTIONS[action][1], ACTIONS[action][2]) not in seen)

    def execute(self, action):
        p = {k: np.array([v]) for k, v in self.truth.items()}
        _, volts, ref = ACTIONS[action]
        y = reading(p, volts, ref)[0][None, :]
        if self.rng is not None:
            y = y + self.rng.normal(size=y.shape) * SIG[None, :]
        return y


TRUTH = {"A": POINTS["A_R"], "B": POINTS["B_imbalance"], "C": dict(b=0.002, tau=0.0),
         "D": POINTS["D_nominal"], "Dc": POINTS["D_composite"]}
ACTSETS = {
    "A": ["repeat_V11", "V13"],
    "B": ["repeat_V11", "V13.1"],
    "C": ["repeat_V11", "V13.1"],
    "D_ref": ["repeat_V11", "V13.1", "cal_speed_V11"],
    "D_noref": ["repeat_V11", "V13.1"],
}
LITERAL = {"A": [["@A_R"], ["@A_load_bias"]], "B": [["@B_imbalance"], ["@B_pickup"]],
           "C": [["@C_load"], ["@C_R_bias"]], "D": [["@D_nominal"], ["@D_composite"]]}
FAMILY = {"A": [["R", "load"], ["ibias", "load"]], "B": [["imb"], ["imb", "pickup"]],
          "C": [["load"], ["R", "ibias", "load"]], "D": [[], ["ibias", "load", "wbias"]]}

# case id -> (candidate set key, truth key, action set key)
CASES = {"A": ("A", "A", "A"), "B": ("B", "B", "B"), "C": ("C", "C", "C"),
         "D_ref": ("D", "D", "D_ref"), "D_noref": ("D", "D", "D_noref"),
         "Dc_ref": ("D", "Dc", "D_ref"), "Dc_noref": ("D", "Dc", "D_noref")}


def world(case, translation, budget, seed=None):
    ck, tk, ak = CASES[case]
    cands = (LITERAL if translation == "literal" else FAMILY)[ck]
    return SteadyWorld(TRUTH[tk], cands, ACTSETS[ak], budget, seed)
