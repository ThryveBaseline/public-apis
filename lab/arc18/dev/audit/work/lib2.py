"""the learner's model with the exactly redundant directions of the mean removed (same model, full rank): criterion, steps, fit, evaluate"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "arc18")); sys.path.insert(1, os.path.join(HERE, "..", "arc17"))
import fleet18 as F

def reduce(Z, Ze, blocks):
    """drop the directions v with Z v = 0 at every training and test row and Om v = 0: returns Z Q, Ze Q, [Q' Om_j Q], number dropped"""
    q = Z.shape[-1]; Oms = []
    for lo, hi, Om in blocks:
        P = np.zeros((q, q)); P[lo:hi, lo:hi] = Om; Oms.append(P)
    M = Z.reshape(-1, q).T @ Z.reshape(-1, q) + Ze.reshape(-1, q).T @ Ze.reshape(-1, q) + sum(Oms, np.zeros((q, q))); w, U = np.linalg.eigh(M); keep = w > 1e-10 * w.max(); Q = U[:, keep]
    return Z @ Q, Ze @ Q, [Q.T @ P @ Q for P in Oms], int((~keep).sum())

def crit2(Z, Oms, rk, A, Gs, y, S, s2, ts, c2, ridge=0.0):
    n, N, k = A.shape; q = Z.shape[-1]; I = np.eye(N); C = A @ S @ A.transpose(0, 2, 1) + s2 * I
    for G, t in zip(Gs, ts):
        C = C + t * G
    Ci = np.linalg.inv(C); ZtCi = np.einsum("niq,nij->nqj", Z, Ci); P = sum((Om / c for Om, c in zip(Oms, c2)), np.zeros((q, q)))
    H = np.einsum("nqj,njr->qr", ZtCi, Z) + P + ridge * np.eye(q); Vth = np.linalg.inv(H); th = Vth @ np.einsum("nqj,nj->q", ZtCi, y); r = y - Z @ th; a = np.einsum("nij,nj->ni", Ci, r)
    J = float(-0.5 * ((r * a).sum() + th @ P @ th + np.linalg.slogdet(C)[1].sum() + np.linalg.slogdet(H)[1] + sum(r_ * math.log(c) for r_, c in zip(rk, c2))))
    return J, dict(Ci=Ci, ZtCi=ZtCi, Vth=Vth, th=th, a=a)

def step2(Z, Oms, rk, A, Gs, y, S, s2, ts, c2, w):
    n, N, k = A.shape; Ci, ZtCi, Vth, th, a = w["Ci"], w["ZtCi"], w["Vth"], w["th"], w["a"]
    W = ZtCi @ A; SAt = S @ A.transpose(0, 2, 1); b = np.einsum("nki,ni->nk", SAt, a)
    S1 = (np.einsum("nk,nl->kl", b, b) + n * S - S @ (A.transpose(0, 2, 1) @ Ci @ A).sum(0) @ S + S @ np.einsum("nqk,nql->kl", W, Vth @ W) @ S) / n
    s2n = max(float(s2 * math.sqrt((a * a).sum() / max(float(np.trace(Ci, axis1=1, axis2=2).sum() - (Vth * np.einsum("nqj,nrj->qr", ZtCi, ZtCi)).sum()), 1e-12))), F.FLOOR)
    tsn = [float(t * math.sqrt(max(float(np.einsum("ni,nij,nj->", a, G, a)), 0.0) / max(float(np.einsum("nij,nji->", Ci, G) - (Vth * np.einsum("nqj,nrj->qr", ZtCi @ G, ZtCi)).sum()), 1e-12))) for G, t in zip(Gs, ts)]
    c2n = [max(float((th @ Om @ th + np.trace(Om @ Vth)) / r_), 1e-8) for Om, r_ in zip(Oms, rk)]
    return (S1 + S1.T) / 2 + 1e-10 * np.eye(k), s2n, tsn, c2n

def fit2(Z, Oms, rk, A, Gs, y, iters=F.ITERS, tol=F.TOL_LL, keepgoing=False):
    n, N, k = A.shape; S, s2, ts, c2 = np.eye(k), 0.1, [0.01] * len(Gs), [1.0] * len(Oms); last = -np.inf; best = None; hist = []
    for it in range(iters):
        J, w = crit2(Z, Oms, rk, A, Gs, y, S, s2, ts, c2); hist.append(J)
        if best is None or J > best["J"]:
            best = dict(th=w["th"], S=S, s2=s2, ts=list(ts), c2=list(c2), J=J)
        best["iters"] = it + 1; best["gain"] = J - last
        if (abs(J - last) < tol) if keepgoing else (J - last < tol):
            break
        last = J; S, s2, ts, c2 = step2(Z, Oms, rk, A, Gs, y, S, s2, ts, c2, w)
    best["hist"] = hist
    return best

def tool2(X, y, Xte, order, order_te, seed=0, combined=True, parts=(1, 2), iters=F.ITERS, tol=F.TOL_LL, keepgoing=False, only=None):
    """fleet18.tool on the full-rank form of every kind"""
    n, N, d = X.shape; cand, A, Ae, logs = F.kinds(X, Xte, combined); fold = np.random.default_rng([seed, 18]).permutation(n) % min(F.FOLDS, n); Gs, Ges = F.drift(order, order_te, parts); ev = {}; red = {}; its = {}
    if only is not None:
        cand = [c for c in cand if c[0] == only]
    for name, Z, Ze, blocks in cand:
        rk = [int(np.linalg.matrix_rank(Om)) for _, _, Om in blocks]; Zr, Zer, Oms, dropped = reduce(Z, Ze, blocks); red[name] = (Zr, Zer, Oms, rk, dropped)
        if len(cand) > 1:
            lm = np.zeros(n); its[name] = []
            for f in range(int(fold.max()) + 1):
                te = fold == f; tr = ~te; p = fit2(Zr[tr], Oms, rk, A[tr], [G[tr] for G in Gs], y[tr], iters, tol, keepgoing); lm[te] = F.evaluate(p, Zr[te], A[te], [G[te] for G in Gs], y[te])[0]; its[name].append((p["iters"], p["gain"]))
            ev[name] = float(lm.sum())
    margin = math.log(max(len(cand) - 1, 1) / F.PRIOR); pick = cand[0][0]
    if len(cand) > 1:
        best = max(ev, key=ev.get); pick = best if best != "line" and ev[best] - ev["line"] > margin else "line"
    Zr, Zer, Oms, rk, dropped = red[pick]; p = fit2(Zr, Oms, rk, A, Gs, y, iters, tol, keepgoing); pred = F.evaluate(p, Zr, A, Gs, y, Zer, Ae, Ges)[1]
    return pred, {"kind": pick, "evidence": {k: round(v - ev.get("line", 0.0), 2) for k, v in ev.items()}, "dropped": {k: v[4] for k, v in red.items()}, "iters": p["iters"], "gain": p["gain"], "fold_fits": its}
