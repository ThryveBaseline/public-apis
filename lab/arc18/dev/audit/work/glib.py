"""audit helpers: a replica of real18.gamm with a trace, free stopping and free start; and a dense brute-force REML for it"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "arc18")); sys.path.insert(1, os.path.join(HERE, "..", "arc17"))
import fleet18 as F
import real18 as R

def setup(Z, o, Ze, oe, K=None, parts=(2,)):
    n, N, d = Z.shape; K = K or R.GK[d]; M = Ze.shape[1]
    def tens(U):
        B = np.ones(U.shape[:2] + (1,))
        for j in range(d):
            lo, hi = min(float(Z[..., j].min()), float(Ze[..., j].min())), max(float(Z[..., j].max()), float(Ze[..., j].max())); H = F.hat(U[..., j], np.linspace(lo, hi if hi > lo else lo + 1.0, K)); B = (B[..., :, None] * H[..., None, :]).reshape(U.shape[:2] + (-1,))
        return B
    X, Xe = tens(Z), tens(Ze); q = X.shape[-1]; D = np.diff(np.eye(K), 2, axis=0); P1 = D.T @ D; Ss = []
    for j in range(d):
        m = np.ones((1, 1))
        for i in range(d):
            m = np.kron(m, P1 if i == j else np.eye(K))
        Ss.append(m)
    lo, hi = min(float(o.min()), float(oe.min())), max(float(o.max()), float(oe.max())); kn = np.linspace(lo, hi if hi > lo else lo + 1.0, 16); Bo, Boe = F.hat(o, kn), F.hat(oe, kn); Gs, Ges = [], []
    for p in parts:
        Do = np.diff(np.eye(16), p, axis=0); Q = np.linalg.pinv(Do.T @ Do); Gs.append(Bo @ Q @ Bo.transpose(0, 2, 1)); Ges.append(Boe @ Q @ Bo.transpose(0, 2, 1))
    A = np.concatenate([np.ones((n, N, 1)), Z], -1); Ae = np.concatenate([np.ones((n, M, 1)), Ze], -1)
    return dict(X=X, Xe=Xe, Ss=Ss, Gs=Gs, Ges=Ges, A=A, Ae=Ae, q=q, d=d, n=n, N=N, rank=q - 2 ** d)

def gcrit(m, y, S, s2, ts, lam):
    X, A, Ss, q, N = m["X"], m["A"], m["Ss"], m["q"], m["N"]; I = np.eye(N)
    C = A @ S @ A.transpose(0, 2, 1) + s2 * I
    for G, t in zip(m["Gs"], ts):
        C = C + t * G
    Ci = np.linalg.inv(C); XtCi = np.einsum("niq,nij->nqj", X, Ci); Sl = sum(l * mm for l, mm in zip(lam, Ss)); H = np.einsum("nqj,njr->qr", XtCi, X) + Sl
    V = np.linalg.inv(H + 1e-8 * np.eye(q)); beta = V @ np.einsum("nqj,nj->q", XtCi, y); r = y - X @ beta; a = np.einsum("nij,nj->ni", Ci, r); ev = np.linalg.eigvalsh(Sl)[::-1][:m["rank"]]
    ll = float(-0.5 * ((r * a).sum() + beta @ Sl @ beta + np.linalg.slogdet(C)[1].sum() + np.linalg.slogdet(H + 1e-8 * np.eye(q))[1] - np.log(np.maximum(ev, 1e-300)).sum()))
    return ll, dict(C=C, Ci=Ci, XtCi=XtCi, Sl=Sl, H=H, V=V, beta=beta, r=r, a=a)

def gstep(m, y, S, s2, ts, lam, w, which=("S", "s2", "ts", "lam"), lam_bounds=(1e-6, 1e8)):
    X, A, Ss, n = m["X"], m["A"], m["Ss"], m["n"]; Ci, XtCi, Sl, V, beta, a = w["Ci"], w["XtCi"], w["Sl"], w["V"], w["beta"], w["a"]; k = A.shape[-1]
    Slp = np.linalg.pinv(Sl); lamn = [float(min(max(l * max(np.trace(Slp @ mm) - np.trace(V @ mm), 1e-8) / max(float(beta @ mm @ beta), 1e-12), lam_bounds[0]), lam_bounds[1])) for l, mm in zip(lam, Ss)]
    W = XtCi @ A; SAt = S @ A.transpose(0, 2, 1); b = np.einsum("nki,ni->nk", SAt, a); AtCiA = (A.transpose(0, 2, 1) @ Ci @ A).sum(0)
    S1 = (np.einsum("nk,nl->kl", b, b) + n * S - S @ AtCiA @ S + S @ np.einsum("nqk,nql->kl", W, V @ W) @ S) / n
    trP = float(np.trace(Ci, axis1=1, axis2=2).sum() - (V * np.einsum("nqj,nrj->qr", XtCi, XtCi)).sum())
    s2n = max(float(s2 * math.sqrt((a * a).sum() / max(trP, 1e-12))), 1e-6)
    tsn = [float(t * math.sqrt(max(float(np.einsum("ni,nij,nj->", a, G, a)), 0.0) / max(float(np.einsum("nij,nji->", Ci, G) - (V * np.einsum("nqj,nrj->qr", XtCi @ G, XtCi)).sum()), 1e-12))) for G, t in zip(m["Gs"], ts)]
    Sn = (S1 + S1.T) / 2 + 1e-10 * np.eye(k)
    return (Sn if "S" in which else S), (s2n if "s2" in which else s2), (tsn if "ts" in which else list(ts)), (lamn if "lam" in which else list(lam))

def grun(m, y, iters=600, tol=1e-3, init=None, mode="coded", lam_bounds=(1e-6, 1e8), which=("S", "s2", "ts", "lam")):
    """mode coded: real18.gamm's rule (stop at a decrease or at a gain under tol). mode long: go on through decreases, keep the best"""
    k = m["A"].shape[-1]; S, s2, ts, lam = init or (np.eye(k), 0.1, [0.01] * len(m["Gs"]), [1.0] * m["d"]); last = -np.inf; keep = None; hist = []
    for it in range(iters):
        ll, w = gcrit(m, y, S, s2, ts, lam); hist.append(ll)
        if mode == "coded":
            if ll < last:
                break
            keep = dict(beta=w["beta"], S=S, s2=s2, ts=list(ts), lam=list(lam), a=w["a"], steps=it + 1, ll=ll)
            if ll - last < tol:
                break
        else:
            if keep is None or ll > keep["ll"]:
                keep = dict(beta=w["beta"], S=S, s2=s2, ts=list(ts), lam=list(lam), a=w["a"], steps=it + 1, ll=ll)
            if abs(ll - last) < tol:
                break
        last = ll; S, s2, ts, lam = gstep(m, y, S, s2, ts, lam, w, which, lam_bounds)
    keep["hist"] = hist; keep["last_gain"] = hist[-1] - (hist[-2] if len(hist) > 1 else -np.inf)
    return keep

def gpred(m, p):
    K = m["Ae"] @ p["S"] @ m["A"].transpose(0, 2, 1)
    for Ge, t in zip(m["Ges"], p["ts"]):
        K = K + t * Ge
    return m["Xe"] @ p["beta"] + np.einsum("nti,ni->nt", K, p["a"])

def gbrute(m, y, S, s2, ts, lam):
    X, A, Ss, q, N, n = m["X"], m["A"], m["Ss"], m["q"], m["N"], m["n"]; Xs = X.reshape(n * N, q); ys = y.reshape(-1); Om_ = np.zeros((n * N, n * N))
    for i in range(n):
        C = A[i] @ S @ A[i].T + s2 * np.eye(N)
        for G, t in zip(m["Gs"], ts):
            C = C + t * G[i]
        Om_[i * N:(i + 1) * N, i * N:(i + 1) * N] = C
    Sl = sum(l * mm for l, mm in zip(lam, Ss)); w, U = np.linalg.eigh(Sl); idx = np.argsort(w)[::-1]; w, U = w[idx], U[:, idx]; r = m["rank"]; Up, U0 = U[:, :r], U[:, r:]
    Om_ = Om_ + Xs @ Up @ np.diag(1 / w[:r]) @ Up.T @ Xs.T; Xf = Xs @ U0; u, sv, vt = np.linalg.svd(Xf, full_matrices=False); Xf = u[:, sv > 1e-9 * sv.max()]
    Oi = np.linalg.inv(Om_); XtOi = Xf.T @ Oi; M = XtOi @ Xf; bh = np.linalg.solve(M, XtOi @ ys); rr = ys - Xf @ bh
    return float(-0.5 * (np.linalg.slogdet(Om_)[1] + np.linalg.slogdet(M)[1] + rr @ Oi @ rr))
