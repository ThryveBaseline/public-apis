"""audit helpers: a replica of fleet18.fit's criterion and step with free starting values, and a brute-force REML"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "arc18")); sys.path.insert(1, os.path.join(HERE, "..", "arc17"))
import fleet18 as F

def crit(Z, blocks, A, Gs, y, S, s2, ts, c2, ridge=1e-8):
    n, N, k = A.shape; q = Z.shape[-1]; I = np.eye(N); rk = [int(np.linalg.matrix_rank(Om)) for _, _, Om in blocks]
    C = A @ S @ A.transpose(0, 2, 1) + s2 * I
    for G, t in zip(Gs, ts):
        C = C + t * G
    Ci = np.linalg.inv(C); ZtCi = np.einsum("niq,nij->nqj", Z, Ci); P = np.zeros((q, q))
    for (lo, hi, Om), c in zip(blocks, c2):
        P[lo:hi, lo:hi] = Om / c
    H = np.einsum("nqj,njr->qr", ZtCi, Z) + P + ridge * np.eye(q); Vth = np.linalg.inv(H); th = Vth @ np.einsum("nqj,nj->q", ZtCi, y); r = y - Z @ th; a = np.einsum("nij,nj->ni", Ci, r)
    J = float(-0.5 * ((r * a).sum() + th @ P @ th + np.linalg.slogdet(C)[1].sum() + np.linalg.slogdet(H)[1] + sum(r_ * math.log(c) for r_, c in zip(rk, c2))))
    return J, dict(C=C, Ci=Ci, ZtCi=ZtCi, P=P, H=H, Vth=Vth, th=th, r=r, a=a, rk=rk)

def step(Z, blocks, A, Gs, y, S, s2, ts, c2, w, which=("S", "s2", "ts", "c2")):
    n, N, k = A.shape; Ci, ZtCi, Vth, th, a, rk = w["Ci"], w["ZtCi"], w["Vth"], w["th"], w["a"], w["rk"]
    W = ZtCi @ A; SAt = S @ A.transpose(0, 2, 1); b = np.einsum("nki,ni->nk", SAt, a)
    S1 = (np.einsum("nk,nl->kl", b, b) + n * S - S @ (A.transpose(0, 2, 1) @ Ci @ A).sum(0) @ S + S @ np.einsum("nqk,nql->kl", W, Vth @ W) @ S) / n
    s2n = max(float(s2 * math.sqrt((a * a).sum() / max(float(np.trace(Ci, axis1=1, axis2=2).sum() - (Vth * np.einsum("nqj,nrj->qr", ZtCi, ZtCi)).sum()), 1e-12))), F.FLOOR)
    tsn = [float(t * math.sqrt(max(float(np.einsum("ni,nij,nj->", a, G, a)), 0.0) / max(float(np.einsum("nij,nji->", Ci, G) - (Vth * np.einsum("nqj,nrj->qr", ZtCi @ G, ZtCi)).sum()), 1e-12))) for G, t in zip(Gs, ts)]
    c2n = [max(float((th[lo:hi] @ Om @ th[lo:hi] + np.trace(Om @ Vth[lo:hi, lo:hi])) / r_), 1e-8) for (lo, hi, Om), r_ in zip(blocks, rk)]; Sn = (S1 + S1.T) / 2 + 1e-10 * np.eye(k)
    return (Sn if "S" in which else S), (s2n if "s2" in which else s2), (tsn if "ts" in which else list(ts)), (c2n if "c2" in which else list(c2))

def brute(Z, blocks, A, Gs, y, S, s2, ts, c2):
    """REML by the dense marginal: penalised coefficients integrated under N(0, c2 Om^+) on the range of Om, flat on its null space and on unpenalised columns"""
    n, N, k = A.shape; q = Z.shape[-1]; Zs = Z.reshape(n * N, q); ys = y.reshape(-1); Om_ = np.zeros((n * N, n * N))
    for i in range(n):
        C = A[i] @ S @ A[i].T + s2 * np.eye(N)
        for G, t in zip(Gs, ts):
            C = C + t * G[i]
        Om_[i * N:(i + 1) * N, i * N:(i + 1) * N] = C
    pen = np.zeros(q, bool); Xcols = []
    for (lo, hi, Om), c in zip(blocks, c2):
        pen[lo:hi] = True; w, U = np.linalg.eigh(Om); pos = w > 1e-9 * w.max(); Up = U[:, pos]; U0 = U[:, ~pos]
        Om_ = Om_ + Zs[:, lo:hi] @ Up @ np.diag(c / w[pos]) @ Up.T @ Zs[:, lo:hi].T; Xcols.append(Zs[:, lo:hi] @ U0)
    Xcols.append(Zs[:, ~pen]); X = np.concatenate(Xcols, 1)
    # drop exactly collinear fixed columns
    u, sv, vt = np.linalg.svd(X, full_matrices=False); X = u[:, sv > 1e-9 * sv.max()]
    Oi = np.linalg.inv(Om_); XtOi = X.T @ Oi; M = XtOi @ X; bh = np.linalg.solve(M, XtOi @ ys); r = ys - X @ bh
    return float(-0.5 * (np.linalg.slogdet(Om_)[1] + np.linalg.slogdet(M)[1] + r @ Oi @ r)), X @ bh

def run(Z, blocks, A, Gs, y, iters=500, tol=1e-3, init=None, keepgoing=False, which=("S", "s2", "ts", "c2")):
    """fleet18.fit's loop with options: keepgoing ignores decreases (stops only on |gain| < tol or iters)"""
    n, N, k = A.shape; S, s2, ts, c2 = init or (np.eye(k), 0.1, [0.01] * len(Gs), [1.0] * len(blocks)); last = -np.inf; best = None; hist = []
    for it in range(iters):
        J, w = crit(Z, blocks, A, Gs, y, S, s2, ts, c2); hist.append(J)
        if best is None or J > best["J"]:
            best = dict(th=w["th"], S=S, s2=s2, ts=list(ts), c2=list(c2), J=J)
        best["iters"] = it + 1; best["gain"] = J - last
        if (abs(J - last) < tol) if keepgoing else (J - last < tol):
            break
        last = J; S, s2, ts, c2 = step(Z, blocks, A, Gs, y, S, s2, ts, c2, w, which)
    best["hist"] = hist
    return best
