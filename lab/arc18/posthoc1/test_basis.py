"""ARC-18 post-hoc 1: checks of the basis and penalty of gammc18 (no fleet is fitted here).

  python3 -s -B test_basis.py
"""
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gammc18 as G  # noqa: E402

g = np.random.default_rng(5)
for kn in (np.linspace(-2.0, 3.0, 6), np.linspace(0.0, 1.0, 7), np.sort(np.r_[-1.0, g.uniform(-1, 4, 4), 4.0])):
    u = g.uniform(kn[0], kn[-1], (3, 200)); B = G.crb(u, kn); Fm, S = G.crmat(kn)
    print("knots", np.round(kn, 3))
    print("   rows sum to 1:", bool(np.allclose(B.sum(-1), 1)), "| a straight line is held exactly:", bool(np.allclose(B @ (2.0 - 0.7 * kn), 2.0 - 0.7 * u)), "| value 1 at its knot, 0 at the others:", bool(np.allclose(G.crb(kn, kn), np.eye(len(kn)))))
    w = np.linalg.eigvalsh(S); print("   penalty: symmetric", bool(np.allclose(S, S.T)), "| eigenvalues", np.round(w, 4), "| null space", int((w < 1e-9 * w.max()).sum()), "(straight lines:", bool(np.allclose(S @ np.c_[np.ones(len(kn)), kn], 0, atol=1e-9)), ")")
    # the penalty is the integral of the squared second derivative: check by a fine sum on a random spline
    b = g.normal(size=len(kn)); x = np.linspace(kn[0], kn[-1], 200001); f = G.crb(x, kn) @ b; d2 = np.gradient(np.gradient(f, x), x); print("   b'Sb", round(float(b @ S @ b), 4), "| integral of f''^2 by a fine sum", round(float(np.sum(d2[2:-2] ** 2) * (x[1] - x[0])), 4))
    # how well 6 knots hold a smooth curve, cubic against piecewise-linear (least squares, no penalty)
    t = (u - kn[0]) / (kn[-1] - kn[0]); y = np.sin(2.5 * t) + 0.5 * t ** 2; H = G.F.hat(u, kn)
    for nm, M in (("piecewise-linear", H), ("cubic", B)):
        c = np.linalg.lstsq(M.reshape(-1, len(kn)), y.ravel(), rcond=None)[0]; print(f"   {nm}: worst error of the best fit to a smooth curve {float(np.abs(M @ c - y).max()):.5f}")
x = g.normal(size=(40, 9)); print("rank knots on 360 normal values, K=6:", np.round(G.ranks(x, float(x.min()), float(x.max()), 6), 3)); xb = (g.random((40, 9)) < 0.3) * 1.0; print("rank knots on a 0/1 input fall back to even:", G.ranks(xb, 0.0, 1.0, 6))
