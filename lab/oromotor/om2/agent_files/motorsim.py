"""Simulator of the motor family. This is the same physics the hidden motors follow,
for every mechanism in the library. It does not contain any hidden case.

Units: volts, amps, rad/s, N*m, seconds.

State: current i, speed w, rotor angle th. Readings are taken every 4 ms for 0.6 s
(150 samples): current always; speed only when the action includes the calibrated speed
reading. Readings carry Gaussian noise with standard deviation SIG (current, speed).

Mechanisms and their parameters (nominal value in brackets):
  R       winding resistance R                          [1.0 ohm]
  load    extra constant load torque tx                 [0]
  ibias   current-sensor offset bi (added to reading)   [0]
  imb     rotor imbalance m: torque m*sin(th)           [0]
  pickup  coherent pickup on the current reading:
          ap*sin(2*pi*fp*t + phase)                     [ap = 0; fp is free when present]
  quad    fan-like drag cq*w*|w|                        [0]
  visc    extra viscous drag db*w                       [0]
  coul    extra Coulomb friction tc*tanh(w/5)           [0]
"""
import numpy as np

NOM = dict(R=1.0, L=0.01, J=1e-4, Ke=0.05, Kt=0.05, b=1e-4, tau0=0.01)
DT = 2e-3
DEC = 2
DUR = 0.6
NSTEP = int(round(DUR / DT))
NSAMP = NSTEP // DEC
TOUT = np.arange(NSAMP) * DEC * DT
SIG = np.array([0.02, 0.5])

MECHANISMS = {"R": ["R"], "load": ["tx"], "ibias": ["bi"], "imb": ["m"], "pickup": ["ap", "fp"],
              "quad": ["cq"], "visc": ["db"], "coul": ["tc"]}

ACTIONS = {
    "hold12":    dict(cost=0, prof=[(0.0, 12.0)], speed=False),
    "step6":     dict(cost=2, prof=[(0.0, 12.0), (0.1, 6.0)], speed=False),
    "step18":    dict(cost=2, prof=[(0.0, 12.0), (0.1, 18.0)], speed=False),
    "step3":     dict(cost=2, prof=[(0.0, 12.0), (0.1, 3.0)], speed=False),
    "stair":     dict(cost=3, prof=[(0.0, 12.0), (0.1, 6.0), (0.35, 18.0)], speed=False),
    "cal_speed": dict(cost=5, prof=[(0.0, 12.0)], speed=True),
}


def volts(action):
    v = np.empty(NSTEP)
    for t0, val in ACTIONS[action]["prof"]:
        v[int(round(t0 / DT)):] = val
    return v


def _core(p, i, w, th, vt, nstep):
    R = p.get("R", NOM["R"]); L = NOM["L"]; J = NOM["J"]; Ke = NOM["Ke"]; Kt = NOM["Kt"]; b = NOM["b"]
    tau0 = NOM["tau0"] + p.get("tx", 0.0)
    m = p.get("m", 0.0); cq = p.get("cq", 0.0); db = p.get("db", 0.0); tc = p.get("tc", 0.0)

    def f(i, w, th, V):
        tau = tau0 + db * w + m * np.sin(th) + cq * w * np.abs(w) + tc * np.tanh(w / 5.0)
        return (V - R * i - Ke * w) / L, (Kt * i - b * w - tau) / J, w

    ns = nstep // DEC
    oi = np.empty(ns); ow = np.empty(ns)
    h = DT
    for n in range(nstep):
        if n % DEC == 0:
            oi[n // DEC] = i; ow[n // DEC] = w
        V = vt[n]
        a1, b1, c1 = f(i, w, th, V)
        a2, b2, c2 = f(i + 0.5 * h * a1, w + 0.5 * h * b1, th + 0.5 * h * c1, V)
        a3, b3, c3 = f(i + 0.5 * h * a2, w + 0.5 * h * b2, th + 0.5 * h * c2, V)
        a4, b4, c4 = f(i + h * a3, w + h * b3, th + h * c3, V)
        i = i + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        w = w + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        th = th + h / 6 * (c1 + 2 * c2 + 2 * c3 + c4)
    return oi, ow, (i, w, th)


def simulate(params, action, init):
    """Noise-free readings for one action.

    params: dict of parameter values (any of R, tx, bi, m, ap, fp, cq, db, tc; absent = nominal)
    action: an action name
    init:   (i0, w0, th0, phase) at the start of the episode; phase is the pickup phase
    Returns an array (150, 2): current, speed (speed is NaN unless the action reads it).
    """
    i0, w0, th0, ph = [float(x) for x in init]
    oi, ow, _ = _core(params, i0, w0, th0, volts(action), NSTEP)
    cur = oi + params.get("bi", 0.0)
    if params.get("ap", 0.0):
        cur = cur + params["ap"] * np.sin(2 * np.pi * params["fp"] * TOUT + ph)
    spd = ow if ACTIONS[action]["speed"] else np.full_like(ow, np.nan)
    return np.stack([cur, spd], -1)


def run_constant(params, volts_value, seconds, init):
    """Integrate at a constant voltage (for settling studies). Returns the final (i, w, th)."""
    n = int(round(seconds / DT))
    _, _, fin = _core(params, float(init[0]), float(init[1]), float(init[2]), np.full(n, float(volts_value)), n)
    return fin
