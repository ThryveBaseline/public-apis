"""Synthetic DC motor world for the planner (development fixtures only).

Everything here is synthetic. Nothing is fitted to, or validated on, a real motor.

States: current i (A), speed w (rad/s), rotor angle th (rad).
  L di/dt = V - R i - Ke w
  J dw/dt = Kt g(i) i - b w - tau(w, th)
  dth/dt  = w
  tau = tau0 + tx + m sin(th) + cq w|w| + db w + tc tanh(w/5)
  g(i) = 1 / (1 + ks i^2)            (torque-per-amp loss at high current; 1 when ks = 0)
Readings: current = i + bi + ap sin(2 pi fp t + ph) + noise   (every action)
          speed   = w + noise                                  (only with the calibrated speed sensor)

A mechanism is a named group of parameters. A family is a set of mechanisms.
The empty family is the nominal motor.
"""
import numpy as np

NOM = dict(R=1.0, L=0.01, J=1e-4, Ke=0.05, Kt=0.05, b=1e-4, tau0=0.01)
DT = 2e-3            # integration step (s), RK4
DEC = 2              # keep every 2nd step: 250 samples per second
DUR = 0.6            # episode length (s)
NSTEP = int(round(DUR / DT))
NSAMP = NSTEP // DEC
TOUT = np.arange(NSAMP) * DEC * DT
SIG = np.array([0.02, 0.5])          # reading noise sd: current (A), speed (rad/s)

# mechanism -> [(parameter, null value, finite-difference/LM scale, initial value)]
PAR = {
    "R":      [("R", 1.0, 0.3, 1.0)],
    "load":   [("tx", 0.0, 0.003, 0.0)],
    "ibias":  [("bi", 0.0, 0.03, 0.0)],
    "imb":    [("m", 0.0, 0.01, 0.01)],
    "pickup": [("ap", 0.0, 0.02, 0.02), ("fp", None, 2.0, 36.0)],
    "quad":   [("cq", 0.0, 5e-8, 0.0)],
    "visc":   [("db", 0.0, 2e-5, 0.0)],
    "coul":   [("tc", 0.0, 0.003, 0.0)],
    "sat":    [("ks", 0.0, 0.2, 0.0)],
}
# extension library offered when every candidate fails (deliberately without "sat")
LIBRARY = ["R", "load", "ibias", "imb", "pickup", "quad", "visc", "coul"]

NU_NAMES = ["i0", "w0", "th0", "ph"]
NU_SCALE = np.array([0.05, 3.0, 0.5, 0.5])

# action -> cost, voltage profile [(start time, volts)], calibrated speed channel
ACTIONS = {
    "hold12":    dict(cost=0, prof=[(0.0, 12.0)], speed=False),
    "step6":     dict(cost=2, prof=[(0.0, 12.0), (0.1, 6.0)], speed=False),
    "step18":    dict(cost=2, prof=[(0.0, 12.0), (0.1, 18.0)], speed=False),
    "step3":     dict(cost=2, prof=[(0.0, 12.0), (0.1, 3.0)], speed=False),
    "stair":     dict(cost=3, prof=[(0.0, 12.0), (0.1, 6.0), (0.35, 18.0)], speed=False),
    "cal_speed": dict(cost=5, prof=[(0.0, 12.0)], speed=True),
}
ORDER = ["step6", "step18", "step3", "stair", "cal_speed"]


def fam_key(mechs):
    return tuple(sorted(set(mechs)))


def fam_name(fam):
    return "+".join(fam) if fam else "nominal"


def params(fam):
    out = []
    for m in fam:
        out.extend(PAR[m])
    return out


def volts(action):
    v = np.empty(NSTEP)
    for t0, val in ACTIONS[action]["prof"]:
        v[int(round(t0 / DT)):] = val
    return v


def _sim_core(p, nu, vt, nstep=NSTEP):
    """p: dict of (B,) arrays or floats; nu: (B,4); vt: (nstep,) volts. Returns i (B,ns), w (B,ns), final state."""
    B = nu.shape[0]
    R = p.get("R", NOM["R"]); L = NOM["L"]; J = NOM["J"]; Ke = NOM["Ke"]; Kt = NOM["Kt"]; b = NOM["b"]
    tau0 = NOM["tau0"] + p.get("tx", 0.0)
    m = p.get("m", 0.0); cq = p.get("cq", 0.0); db = p.get("db", 0.0); tc = p.get("tc", 0.0); ks = p.get("ks", 0.0)
    use_th = not np.all(np.asarray(m) == 0)
    use_tc = not np.all(np.asarray(tc) == 0)
    use_cq = not np.all(np.asarray(cq) == 0)
    use_ks = not np.all(np.asarray(ks) == 0)

    def f(i, w, th, V):
        g = 1.0 / (1.0 + ks * i * i) if use_ks else 1.0
        tau = tau0 + db * w
        if use_th:
            tau = tau + m * np.sin(th)
        if use_cq:
            tau = tau + cq * w * np.abs(w)
        if use_tc:
            tau = tau + tc * np.tanh(w / 5.0)
        return (V - R * i - Ke * w) / L, (Kt * g * i - b * w - tau) / J, w

    i = nu[:, 0].astype(float).copy(); w = nu[:, 1].astype(float).copy(); th = nu[:, 2].astype(float).copy()
    ns = nstep // DEC
    oi = np.empty((B, ns)); ow = np.empty((B, ns))
    h = DT
    for n in range(nstep):
        if n % DEC == 0:
            oi[:, n // DEC] = i; ow[:, n // DEC] = w
        V = vt[n]
        a1, b1, c1 = f(i, w, th, V)
        a2, b2, c2 = f(i + 0.5 * h * a1, w + 0.5 * h * b1, th + 0.5 * h * c1, V)
        a3, b3, c3 = f(i + 0.5 * h * a2, w + 0.5 * h * b2, th + 0.5 * h * c2, V)
        a4, b4, c4 = f(i + h * a3, w + h * b3, th + h * c3, V)
        i = i + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        w = w + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        th = th + h / 6 * (c1 + 2 * c2 + 2 * c3 + c4)
    return oi, ow, (i, w, th)


class MotorWorld:
    """Planner adapter. `truth` maps parameter -> value (for the simulated hidden motor)."""

    def __init__(self, truth, candidates, seed, actions=None, budget=16):
        self.truth = dict(truth)
        self.candidates = [fam_key(c) for c in candidates]
        self.actions = {a: ACTIONS[a]["cost"] for a in (actions or ORDER)}
        self.passive = "hold12"
        self.sigma = SIG
        self.budget = budget
        self.library = LIBRARY
        self.rng = np.random.default_rng(seed)
        self._ss_cache = {}

    # ---- families -------------------------------------------------------
    def name(self, fam):
        return fam_name(fam)

    def param_spec(self, fam):
        return params(fam)

    def nests(self, small, big):
        return set(small) < set(big)

    def extend(self, fam, mech):
        return fam_key(tuple(fam) + (mech,))

    def nu_free(self, fam):
        free = [0, 1]
        if "imb" in fam:
            free.append(2)
        if "pickup" in fam:
            free.append(3)
        return free

    def nu_circular(self, fam):
        return [q for q in self.nu_free(fam) if q in (2, 3)]

    def nu_scale(self):
        return NU_SCALE

    def clip(self, fam, theta):
        th = theta.copy()
        for k, (nm, _, _, _) in enumerate(params(fam)):
            if nm == "R":
                th[k] = min(max(th[k], 0.2), 10.0)
            elif nm == "fp":
                th[k] = min(max(th[k], 2.0), 120.0)
            elif nm == "ks":
                th[k] = min(max(th[k], 0.0), 20.0)
        return th

    def channels(self, action):
        return np.array([True, ACTIONS[action]["speed"]])

    # ---- simulation -----------------------------------------------------
    def _pdict(self, fam, TH):
        return {nm: TH[:, k] for k, (nm, _, _, _) in enumerate(params(fam))}

    def simulate(self, fam, TH, NUv, action):
        """TH (B,P), NUv (B,4) -> predictions (B, NSAMP, 2); unmeasured channel is NaN."""
        TH = np.atleast_2d(np.asarray(TH, float)); NUv = np.atleast_2d(np.asarray(NUv, float))
        if TH.shape[1] == 0:
            TH = np.zeros((NUv.shape[0], 0))
        p = self._pdict(fam, TH)
        oi, ow, _ = _sim_core(p, NUv, volts(action))
        cur = oi + p.get("bi", 0.0)[:, None] if "bi" in p else oi
        if "ap" in p:
            cur = cur + p["ap"][:, None] * np.sin(2 * np.pi * p["fp"][:, None] * TOUT[None, :] + NUv[:, 3:4])
        spd = ow if ACTIONS[action]["speed"] else np.full_like(ow, np.nan)
        return np.stack([cur, spd], -1)

    def steady(self, fam, theta):
        key = (fam, tuple(np.round(theta, 12)))
        if key not in self._ss_cache:
            p = {nm: np.array([theta[k]]) for k, (nm, _, _, _) in enumerate(params(fam))}
            nu = np.array([[0.65, 225.0, 0.0, 0.0]])
            vt = np.full(NSTEP, 12.0)
            for _ in range(2):
                _, _, (i, w, th) = _sim_core(p, nu, vt)
                nu = np.array([[i[0], w[0], 0.0, 0.0]])
            self._ss_cache[key] = nu[0, :2].copy()
        return self._ss_cache[key]

    def nu_init(self, fam, theta, action, y=None):
        ss = self.steady(fam, theta)
        return np.array([ss[0], ss[1], 0.0, 0.0])

    def starts(self, fam, data):
        """Initial parameter vectors (the planner always also tries a warm start)."""
        th = np.array([v[3] for v in params(fam)], float)
        if "pickup" in fam and data:
            # frequency of the largest current ripple in the passive record (5..100 Hz)
            y = data[0][1][:, 0]
            y = y - np.polyval(np.polyfit(TOUT, y, 2), TOUT)
            F = np.abs(np.fft.rfft(y * np.hanning(len(y))))
            fr = np.fft.rfftfreq(len(y), DEC * DT)
            ok = (fr > 5) & (fr < 100)
            k = [n for n, (nm, _, _, _) in enumerate(params(fam)) if nm == "fp"][0]
            th[k] = fr[ok][np.argmax(F[ok])]
        return [th]

    def summary(self, pred, action):
        """Readable predicted observation: late-window means of each measured channel."""
        late = TOUT >= DUR - 0.1
        out = ["i=%.4f" % np.nanmean(pred[late, 0])]
        if ACTIONS[action]["speed"]:
            out.append("w=%.2f" % np.nanmean(pred[late, 1]))
        return ";".join(out)

    def novelty(self, action, tried):
        seen = set()
        for a in tried:
            for _, v in ACTIONS[a]["prof"]:
                seen.add((v, "i"))
                if ACTIONS[a]["speed"]:
                    seen.add((v, "w"))
        new = set()
        for _, v in ACTIONS[action]["prof"]:
            new.add((v, "i"))
            if ACTIONS[action]["speed"]:
                new.add((v, "w"))
        return len(new - seen)

    # ---- the hidden motor -------------------------------------------------
    def execute(self, action):
        fam = fam_key([m for m, ps in PAR.items() if any(nm in self.truth for nm, _, _, _ in ps)])
        theta = np.array([self.truth[nm] for nm, _, _, _ in params(fam)], float)
        p = {nm: np.array([theta[k]]) for k, (nm, _, _, _) in enumerate(params(fam))}
        # bring the motor to steady 12 V running, then a random extra settling time (unknown phase)
        nu = np.array([[0.65, 225.0, 0.0, 0.0]])
        for _ in range(2):
            _, _, (i, w, th) = _sim_core(p, nu, np.full(NSTEP, 12.0))
            nu = np.array([[i[0], w[0], th[0], 0.0]])
        extra = int(self.rng.integers(0, 40))
        if extra:
            _, _, (i, w, th) = _sim_core(p, nu, np.full(extra * DEC, 12.0), nstep=extra * DEC)
            nu = np.array([[i[0], w[0], th[0], 0.0]])
        nu[0, 3] = self.rng.uniform(0, 2 * np.pi)
        clean = self.simulate(fam, theta[None, :], nu, action)[0]
        noise = self.rng.normal(size=clean.shape) * SIG[None, :]
        return clean + noise


def rotor_hz_nominal():
    w = MotorWorld({}, [], 0).steady((), np.zeros(0))[1]
    return w / (2 * np.pi)


def quad_coefficient(extra_torque=0.004):
    w = MotorWorld({}, [], 0).steady((), np.zeros(0))[1]
    return extra_torque / (w * w)


FIXTURES = {
    # id: truth parameters, candidate families, available actions, correct outcome
    "A1": dict(truth={"R": 2.0}, cands=[["R"], ["load"], ["ibias"]], actions=ORDER, correct=("SELECT", "R")),
    "D1": dict(truth={"tx": 0.004}, cands=[["load"], ["ibias"]], actions=[a for a in ORDER if a != "cal_speed"],
               correct=("ABSTAIN", "ibias|load")),
    "D2": dict(truth={"tx": 0.004}, cands=[["load"], ["ibias"]], actions=ORDER, correct=("SELECT", "load")),
    "B1": dict(truth={"m": 0.02}, cands=[["imb"], ["pickup"]], actions=ORDER, correct=("SELECT", "imb")),
    "B2": dict(truth="pickup", cands=[["imb"], ["pickup"]], actions=ORDER, correct=("SELECT", "pickup")),
    "C1": dict(truth="quad", cands=[["load"], ["ibias"]], actions=ORDER, correct=("SELECT", "quad")),
    "C2": dict(truth={"ks": 0.1}, cands=[["load"], ["ibias"]], actions=ORDER, correct=("NONE", "")),
    "N1": dict(truth={}, cands=[[], ["R"], ["load"], ["ibias"]], actions=ORDER, correct=("SELECT", "nominal")),
}


def fixture_world(fid, seed, budget=16):
    fx = FIXTURES[fid]
    truth = fx["truth"]
    if truth == "pickup":
        truth = {"ap": 0.02, "fp": rotor_hz_nominal()}
    elif truth == "quad":
        truth = {"cq": quad_coefficient()}
    return MotorWorld(truth, fx["cands"], seed, actions=fx["actions"], budget=budget), fx["correct"]
