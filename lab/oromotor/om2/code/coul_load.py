# Post-hoc witness: is "coul" (tc*tanh(w/5)) distinguishable from "load" (constant tx) under any action?
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import motor as M
rng = np.random.default_rng(0)
worst = {}
for t in (0.003, 0.0045, 0.006):
    for trial in range(4):
        nu = np.array([[0.65 + 0.05 * rng.standard_normal(), 225 + 3 * rng.standard_normal(), rng.uniform(0, 6), 0.0]])
        for a in M.ACTIONS:
            vt = M.volts(a)
            i1, w1, _ = M._sim_core({"tx": np.array([t])}, nu, vt)
            i2, w2, _ = M._sim_core({"tc": np.array([t])}, nu, vt)
            di = np.max(np.abs(i1 - i2)); dw = np.max(np.abs(w1 - w2))
            wmin = min(w1.min(), w2.min())
            k = a
            o = worst.get(k, (0, 0, 1e9))
            worst[k] = (max(o[0], di), max(o[1], dw), min(o[2], wmin))
print("noise sd: current %.3g A, speed %.3g rad/s" % tuple(M.SIG))
for a, (di, dw, wmin) in worst.items():
    print("%-9s max|d current| %.2e A   max|d speed| %.2e rad/s   lowest speed %.1f rad/s" % (a, di, dw, wmin))
