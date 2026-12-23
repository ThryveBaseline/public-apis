"""Receipt for SMOOTH (real17.smooths) as frozen: made-up fleets with known truth.
python3 -s -B dev/checks/smooth_truth.py > dev/checks/smooth_truth.txt

Each fleet: 40 subjects, 12 observations at random inputs in the tool's box, noise 0.1. A subject's window is 5 neighbours at
a random place, as in the spread cells. Truth: y = level_i + tanh(2 (x - 1.5)) + slope_i (x - 1.75) + a_i sin(2.5 x), with
level_i, slope_i and a_i normal around zero with the spreads of the case. The outcome is standardised by the fleet's window
values as in the harness. Error: root mean square against the noise-free truth at the 7 observations outside the window, in
units of the fleet's spread; mean over 5 fleets. The classical forms beside SMOOTH are the harness's own functions."""
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import real17 as R  # noqa: E402

CASES = [("nothing varies", 0.0, 0.0, 0.0), ("levels vary a little", 0.2, 0.0, 0.0), ("levels vary", 1.0, 0.0, 0.0), ("levels and slopes vary", 1.0, 0.5, 0.0),
         ("levels and shapes vary", 1.0, 0.0, 0.5), ("all three vary", 1.0, 0.5, 0.5)]

if __name__ == "__main__":
    n, P, N = 40, 12, 5
    print(f"{'case':<26}{'SMOOTH':>8}{'MEAN':>8}{'SCALE':>8}{'LINE':>8}   spreads SMOOTH chose (level, slope, shape), by fleet")
    for name, sl, ss, sw in CASES:
        err = {k: [] for k in ("SMOOTH", "MEAN", "SCALE", "LINE")}; picks = []
        for seed in range(5):
            rng = np.random.default_rng([1717, seed]); x = np.sort(rng.uniform(0.5, 3.0, (n, P)), 1); lev = rng.normal(0, 1, (n, 1)) * sl; slo = rng.normal(0, 1, (n, 1)) * ss; wig = rng.normal(0, 1, (n, 1)) * sw
            clean = lev + np.tanh(2 * (x - 1.5)) + slo * (x - 1.75) + wig * np.sin(2.5 * x); y = clean + 0.1 * rng.normal(size=(n, P)); st = rng.integers(0, P - N + 1, n)
            inw = (np.arange(P)[None, :] >= st[:, None]) & (np.arange(P)[None, :] < st[:, None] + N)
            Xtr = x[inw].reshape(n, N, 1); ytr = y[inw].reshape(n, N); Xte = x[~inw].reshape(n, P - N, 1); cte = clean[~inw].reshape(n, P - N); m, sd = ytr.mean(), ytr.std(); z = (ytr - m) / sd
            rm = lambda p: float(np.sqrt((((m + sd * p) - cte) ** 2).mean())) / sd
            p, r = R.smooths(Xtr, z, Xte); err["SMOOTH"].append(rm(p)); picks.append(tuple(r))
            err["MEAN"].append(rm(R.pooled_curve(Xtr, z, Xte, False, False))); err["SCALE"].append(rm(R.pooled_curve(Xtr, z, Xte, True, False))); err["LINE"].append(rm(R.straight(Xtr, z, Xte)))
        print(f"{name:<26}" + "".join(f"{np.mean(err[k]):>8.3f}" for k in ("SMOOTH", "MEAN", "SCALE", "LINE")) + "   " + " ".join("(" + ", ".join(f"{v:g}" for v in t) + ")" for t in picks), flush=True)
