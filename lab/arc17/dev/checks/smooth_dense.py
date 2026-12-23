"""Receipt for SMOOTH (real17.smooths) as frozen: the code against an independent dense implementation, on made-up fleets.
python3 -s -B dev/checks/smooth_dense.py > dev/checks/smooth_dense.txt

Model: y_i = B_i c + 1 a_i + u_i b_i + B_i d_i + e_i,  a_i ~ N(0, s v), b_i ~ N(0, r1 v), d_i ~ N(0, r2 v Q), e_i ~ N(0, v I),
Q the pseudo-inverse of the second-difference penalty, c penalised by lam*Om (+1e-6 I).

The three functions my_hat, my_pen and brute were written by the fresh instance that audited the staged files (dev/AUDIT.md)
and are copied here unchanged: its own hat basis (np.interp), its own penalty (loops), the whole fleet as ONE dense system,
predictions from Henderson's mixed-model equations, the likelihood from the dense nN x nN marginal covariance. They use
nothing of real17.smooths or fleet17. The driver under them is the author's: for each made-up fleet, the dense model is
evaluated at every point of the registered grid for the three spreads (729 points), its best point under the criterion the
code maximises is compared with the code's pick, and the two sets of predictions are compared."""
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import real17 as R  # noqa: E402

BOX = (0.5, 3.0)
def my_hat(x, K):
    kn = np.linspace(BOX[0], BOX[1], K); out = np.zeros(x.shape + (K,))
    for k in range(K):
        e = np.zeros(K); e[k] = 1.0; out[..., k] = np.interp(x, kn, e)
    return out
def my_pen(K):
    Om = np.zeros((K, K))
    for j in range(K - 2):
        d = np.zeros(K); d[j], d[j + 1], d[j + 2] = 1.0, -2.0, 1.0; Om += np.outer(d, d)
    return Om
def brute(Xtr, ytr, Xte, r1, r2, K=12, lam=1.0, s=1e4, variant="code"):
    n, N, _ = Xtr.shape; M = Xte.shape[1]; B = my_hat(Xtr[..., 0], K); Be = my_hat(Xte[..., 0], K); Om = my_pen(K); w, U = np.linalg.eigh(Om); pos = w > 1e-9 * w.max()
    assert pos.sum() == K - 2
    Qh = U[:, pos] / np.sqrt(w[pos])           # Q = Qh Qh'
    x0 = 0.5 * (BOX[0] + BOX[1]); P = lam * Om + 1e-6 * np.eye(K)
    # random-effect design of one subject: level, slope, K-2 shape coordinates; variances s, r1, r2
    var = np.array([s, r1] + [r2] * (K - 2)); use = var > 0; q = int(use.sum())
    Z = [np.concatenate([np.ones((N, 1)), (Xtr[i, :, 0] - x0)[:, None], B[i] @ Qh], 1)[:, use] for i in range(n)]
    Ze = [np.concatenate([np.ones((M, 1)), (Xte[i, :, 0] - x0)[:, None], Be[i] @ Qh], 1)[:, use] for i in range(n)]
    # Henderson: unknowns (c, g_1..g_n); minimise sum |y_i - B_i c - Z_i g_i|^2 + c'Pc + sum g_i' G^-1 g_i
    T = K + n * q; H = np.zeros((T, T)); rhs = np.zeros(T); H[:K, :K] = P
    for i in range(n):
        sl = slice(K + i * q, K + (i + 1) * q); W = np.concatenate([B[i], Z[i]], 1); idx = np.r_[np.arange(K), np.arange(sl.start, sl.stop)]
        H[np.ix_(idx, idx)] += W.T @ W; rhs[idx] += W.T @ ytr[i]; H[sl, sl] += np.diag(1.0 / var[use])
    sol = np.linalg.solve(H, rhs); c = sol[:K]; pred = np.stack([Be[i] @ c + Ze[i] @ sol[K + i * q: K + (i + 1) * q] for i in range(n)])
    # likelihood from the dense marginal covariance of the whole fleet
    V = np.zeros((n * N, n * N)); Ball = B.reshape(n * N, K); y = ytr.reshape(-1)
    for i in range(n):
        V[i * N:(i + 1) * N, i * N:(i + 1) * N] = np.eye(N) + (Z[i] * var[use]) @ Z[i].T
    e = y - Ball @ c; rss = float(e @ np.linalg.solve(V, e)); ld = float(np.linalg.slogdet(V)[1])
    ll_code = -0.5 * (n * N * math.log(rss / (n * N)) + ld)                                  # what real17.smooths maximises
    ll_pen = -0.5 * (n * N * math.log((rss + float(c @ P @ c)) / (n * N)) + ld)              # penalised profile likelihood (penalty kept in the criterion)
    Vf = V + Ball @ np.linalg.solve(P, Ball.T); ll_marg = -0.5 * (n * N * math.log(float(y @ np.linalg.solve(Vf, y)) / (n * N)) + float(np.linalg.slogdet(Vf)[1]))  # c integrated out as a random effect with precision P/v
    return pred, {"code": ll_code, "pen": ll_pen, "marg": ll_marg}


if __name__ == "__main__":
    rng = np.random.default_rng(1717); worst = 0.0; same = 0; total = 0
    sl = [0.0, 0.5, 0.0, 0.5, 2.0, 0.1, 0.3, 0.0]; wg = [0.0, 0.0, 0.4, 0.4, 0.0, 1.0, 0.2, 0.0]; lv = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.2, 0.0]
    for trial in range(8):
        n, N, M = (int(rng.integers(5, 9)), int(rng.integers(3, 6)), 6) if trial < 6 else (40, 5, 7)
        lo = rng.uniform(0.5, 2.0, (n, 1)); Xtr = np.sort(lo + rng.uniform(0, 1.0, (n, N)), 1)[..., None]; Xte = rng.uniform(0.5, 3.0, (n, M, 1))
        lev = rng.normal(0, lv[trial], (n, 1)); slo = rng.normal(0, sl[trial], (n, 1)); wig = rng.normal(0, wg[trial], (n, 1))
        ytr = np.sin(2 * Xtr[..., 0]) + 0.3 * Xtr[..., 0] + lev + slo * (Xtr[..., 0] - 1.75) + wig * np.cos(3 * Xtr[..., 0]) + 0.1 * rng.normal(size=(n, N))
        pc, rc = R.smooths(Xtr, ytr, Xte); best = None
        for s in R.RGRID:
            for r1 in R.RGRID:
                for r2 in R.RGRID:
                    p, ll = brute(Xtr, ytr, Xte, r1, r2, s=s)
                    if best is None or ll["code"] > best[0]:
                        best = (ll["code"], (s, r1, r2), p)
        d = float(np.abs(pc - best[2]).max()); worst = max(worst, d); total += 1; same += tuple(rc) == best[1]
        print(f"fleet {trial + 1}: {n} subjects, windows of {N}; spread of level {lv[trial]}, slope {sl[trial]}, shape {wg[trial]} | dense model picks (level, slope, shape) = {best[1]}, the code picks {tuple(rc)} | same {tuple(rc) == best[1]} | largest difference between the two sets of predictions {d:.1e}", flush=True)
    print(f"same pick in {same} of {total} fleets; largest difference between predictions {worst:.1e}")
