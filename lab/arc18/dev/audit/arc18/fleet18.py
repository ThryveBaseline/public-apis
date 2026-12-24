"""fleet18: the fleet learner rebuilt on the classical base that real data called for (ARC-17), keeping its search.

Every system i has N training points: inputs X (n, N, d), an order value for each point (time, or the single input), and
an outcome y. One model for the whole fleet:

    y_i = Z_i th + A_i b_i + D_i d_i + e_i,    b_i ~ N(0, S),    d_i ~ N(0, t2 Q),    e_i ~ N(0, s2 I)

  Z th    the fleet's mean, of one KIND: a straight line in the inputs; or a penalised curve of one ARGUMENT plus a
          straight line in the inputs; or a penalised curve of every input (additive)
  A b_i   the system's own level and slopes, with a full covariance S learned from the fleet
  D d_i   the system's own smooth drift along the order value (a penalised curve; Q is the generalised inverse of the penalty)
  e_i     noise

th, S, the drift variances, s2 and each curve's smoothness are fitted by restricted maximum likelihood (see fit). An ARGUMENT is one input, the sum or
difference of two standardised inputs, or the logarithm of the ratio or product of two positive inputs. What the learner
adds to the classical model is the choice of kind and argument: every candidate is fitted with each fold of systems left
out in turn and weighed by the evidence of the left-out systems (a scale mixture of normal densities, as in the earlier
learner, so that one odd system cannot decide). The straight line is kept unless a candidate beats it by a margin.
Predictions are the best linear unbiased ones under the chosen kind fitted on the whole fleet.

numpy only; nothing is imported from the earlier learners."""
import itertools
import math

import numpy as np

KAP = 2.0 ** np.arange(0, 15); LW = np.log(np.array([0.5] + [0.5 / 14] * 14))  # the scale mixture of the earlier learner
KNOTS, FOLDS, ITERS, TOL_LL, WIDE, PRIOR = 16, 4, 500, 1e-3, 50.0, 0.01
FLOOR = 1e-6  # the noise variance is not taken below this: a thousandth of the fleet's spread as a standard deviation


def lse(a, axis):
    m = a.max(axis, keepdims=True); m = np.where(np.isfinite(m), m, 0.0)
    return (m + np.log(np.exp(a - m).sum(axis, keepdims=True))).squeeze(axis)


def mixk(q, ld, N):
    return lse(LW - 0.5 * (q[..., None] / KAP + ld[..., None] + N * np.log(KAP) + N * np.log(2 * np.pi)), -1)


def hat(u, knots):
    """piecewise-linear basis"""
    u = np.clip(u, knots[0], knots[-1]); j = np.clip(np.searchsorted(knots, u, side="right") - 1, 0, len(knots) - 2)
    w = (u - knots[j]) / (knots[j + 1] - knots[j]); out = np.zeros(u.shape + (len(knots),))
    np.put_along_axis(out, j[..., None], (1 - w)[..., None], -1); np.put_along_axis(out, (j + 1)[..., None], w[..., None], -1)
    return out


def pen(K):
    D = np.diff(np.eye(K), 2, axis=0)
    return D.T @ D


def basis(u, ue, K=KNOTS):
    """equally spaced knots over the range of the argument at the training and the test points together (the penalty then
    continues a curve as a straight line where no training point lies); None if the argument does not vary in training"""
    if not float(u.max()) - float(u.min()) > 1e-9 * max(1.0, float(np.abs(u).max())):
        return None
    lo, hi = min(float(u.min()), float(ue.min())), max(float(u.max()), float(ue.max()))
    knots = np.linspace(lo, hi, K)
    return hat(u, knots), hat(ue, knots)


def coords(X, Xte):
    """each input on a log scale if it is positive and spans a factor of WIDE or more, then standardised on the training points"""
    allx = np.concatenate([X.reshape(-1, X.shape[-1]), Xte.reshape(-1, X.shape[-1])]); d = X.shape[-1]; logs = [bool(allx[:, j].min() > 0 and allx[:, j].max() / allx[:, j].min() >= WIDE) for j in range(d)]
    with np.errstate(divide="ignore", invalid="ignore"):
        C = np.stack([np.log(X[..., j]) if logs[j] else X[..., j] for j in range(d)], -1); Ce = np.stack([np.log(Xte[..., j]) if logs[j] else Xte[..., j] for j in range(d)], -1)
    mu = C.reshape(-1, d).mean(0); sd = C.reshape(-1, d).std(0); sd = np.where(sd > 0, sd, 1.0)
    return (C - mu) / sd, (Ce - mu) / sd, logs, [bool(allx[:, j].min() > 0) for j in range(d)]


def arguments(X, Xte, Zc, Zce, pos, combined=True):
    d = X.shape[-1]; out = [(f"x{j + 1}", Zc[..., j], Zce[..., j], (j,)) for j in range(d)]
    if combined:
        for a, b in itertools.combinations(range(d), 2):
            out.append((f"z{a + 1}+z{b + 1}", Zc[..., a] + Zc[..., b], Zce[..., a] + Zce[..., b], (a, b))); out.append((f"z{a + 1}-z{b + 1}", Zc[..., a] - Zc[..., b], Zce[..., a] - Zce[..., b], (a, b)))
            if pos[a] and pos[b]:
                la, lb, lae, lbe = np.log(X[..., a]), np.log(X[..., b]), np.log(Xte[..., a]), np.log(Xte[..., b])
                out.append((f"log(x{a + 1}/x{b + 1})", la - lb, lae - lbe, (a, b))); out.append((f"log(x{a + 1}*x{b + 1})", la + lb, lae + lbe, (a, b)))
    return out


def fit(Z, blocks, A, Gs, y, iters=ITERS, tol=TOL_LL, trace=None):
    """blocks: (first column, last column + 1, penalty matrix) for every penalised curve in Z. Gs: G = D Q D' (n, N, N) for
    every part of the drift. The criterion is the restricted log likelihood of the windows (the mean's coefficients
    integrated out, the penalised ones under their penalty). One step: th by penalised generalised least squares; the
    noise and drift variances by the minorise-maximise step for variance components (each multiplied by the root of
    fitted over expected); S and the curves' smoothness by the expectation-maximisation step. The steps are taken together,
    which is not certain to climb: the best parameters met are returned, and the fit stops at the first step that gains
    less than tol, or after iters steps."""
    n, N, k = A.shape; q = Z.shape[-1]; S = np.eye(k); I = np.eye(N); s2 = 0.1; ts = [0.01] * len(Gs); c2 = [1.0] * len(blocks); rk = [int(np.linalg.matrix_rank(Om)) for _, _, Om in blocks]; last = -np.inf; best = None
    for it in range(iters):
        C = A @ S @ A.transpose(0, 2, 1) + s2 * I
        for G, t in zip(Gs, ts):
            C = C + t * G
        Ci = np.linalg.inv(C); ZtCi = np.einsum("niq,nij->nqj", Z, Ci); P = np.zeros((q, q))
        for (lo, hi, Om), c in zip(blocks, c2):
            P[lo:hi, lo:hi] = Om / c
        H = np.einsum("nqj,njr->qr", ZtCi, Z) + P + 1e-8 * np.eye(q); Vth = np.linalg.inv(H); th = Vth @ np.einsum("nqj,nj->q", ZtCi, y); r = y - Z @ th; a = np.einsum("nij,nj->ni", Ci, r)
        J = float(-0.5 * ((r * a).sum() + th @ P @ th + np.linalg.slogdet(C)[1].sum() + np.linalg.slogdet(H)[1] + sum(r_ * math.log(c) for r_, c in zip(rk, c2))))
        if trace is not None:
            trace.append((it, J, s2, list(ts), np.diag(S).tolist(), list(c2)))
        if best is None or J > best["J"]:
            best = {"th": th, "S": S, "s2": s2, "ts": list(ts), "c2": list(c2), "J": J}
        best["iters"] = it + 1; best["gain"] = J - last
        if J - last < tol:
            break
        last = J; W = ZtCi @ A; SAt = S @ A.transpose(0, 2, 1); b = np.einsum("nki,ni->nk", SAt, a)
        S1 = (np.einsum("nk,nl->kl", b, b) + n * S - S @ (A.transpose(0, 2, 1) @ Ci @ A).sum(0) @ S + S @ np.einsum("nqk,nql->kl", W, Vth @ W) @ S) / n
        s2 = max(float(s2 * math.sqrt((a * a).sum() / max(float(np.trace(Ci, axis1=1, axis2=2).sum() - (Vth * np.einsum("nqj,nrj->qr", ZtCi, ZtCi)).sum()), 1e-12))), FLOOR)
        ts = [float(t * math.sqrt(max(float(np.einsum("ni,nij,nj->", a, G, a)), 0.0) / max(float(np.einsum("nij,nji->", Ci, G) - (Vth * np.einsum("nqj,nrj->qr", ZtCi @ G, ZtCi)).sum()), 1e-12))) for G, t in zip(Gs, ts)]
        c2 = [max(float((th[lo:hi] @ Om @ th[lo:hi] + np.trace(Om @ Vth[lo:hi, lo:hi])) / r_), 1e-8) for (lo, hi, Om), r_ in zip(blocks, rk)]; S = (S1 + S1.T) / 2 + 1e-10 * np.eye(k)
    return best


def evaluate(p, Z, A, Gs, y, Ze=None, Ae=None, Ges=None):
    n, N, _ = A.shape; C = A @ p["S"] @ A.transpose(0, 2, 1) + p["s2"] * np.eye(N)
    for G, t in zip(Gs, p["ts"]):
        C = C + t * G
    Ci = np.linalg.inv(C); r = y - Z @ p["th"]; a = np.einsum("nij,nj->ni", Ci, r); lm = mixk((r * a).sum(-1)[:, None], np.linalg.slogdet(C)[1][:, None], N)[:, 0]
    if Ze is None:
        return lm, None
    K = Ae @ p["S"] @ A.transpose(0, 2, 1)
    for Ge, t in zip(Ges, p["ts"]):
        K = K + t * Ge
    return lm, Ze @ p["th"] + np.einsum("nti,ni->nt", K, a)


def kinds(X, Xte, combined=True, additive=True, curves=True):
    """the candidate means: name, design on the training points, design on the test points, penalty blocks"""
    n, N, d = X.shape; M = Xte.shape[1]; Zc, Zce, logs, pos = coords(X, Xte); one, onee = np.ones((n, N, 1)), np.ones((n, M, 1)); A = np.concatenate([one, Zc], -1); Ae = np.concatenate([onee, Zce], -1)
    out = [("line", A, Ae, [])]; single = {}
    for name, u, ue, used in (arguments(X, Xte, Zc, Zce, pos, combined) if curves else []):
        with np.errstate(invalid="ignore"):
            if not (np.isfinite(u).all() and np.isfinite(ue).all()):
                continue
        bs = basis(u, ue)
        if bs is None:
            continue
        lin = [j for j in range(d) if not (len(used) == 1 and j == used[0])]  # a curve of one input replaces that input's straight line
        out.append((f"f({name})", np.concatenate([bs[0], Zc[..., lin]], -1), np.concatenate([bs[1], Zce[..., lin]], -1), [(0, bs[0].shape[-1], pen(bs[0].shape[-1]))]))
        if len(used) == 1:
            single[used[0]] = bs
    if additive and curves and d >= 2 and len(single) == d:
        Bs = [single[j][0] for j in range(d)]; Bes = [single[j][1] for j in range(d)]; blocks = []; lo = 0
        for B in Bs:
            blocks.append((lo, lo + B.shape[-1], pen(B.shape[-1]))); lo += B.shape[-1]
        out.append(("additive", np.concatenate(Bs, -1), np.concatenate(Bes, -1), blocks))
    return out, A, Ae, logs


def drift(order, order_te, parts):
    """the parts of a system's own drift along the order value: 1 a random walk (it holds its last level beyond the window),
    2 an integrated random walk (it continues its last slope)"""
    mo, so = float(order.mean()), float(order.std()) or 1.0; bo = basis((order - mo) / so, (order_te - mo) / so); Gs, Ges = [], []
    if bo is not None:
        K = bo[0].shape[-1]
        for o in parts:
            D = np.diff(np.eye(K), o, axis=0); Q = np.linalg.pinv(D.T @ D); Gs.append(bo[0] @ Q @ bo[0].transpose(0, 2, 1)); Ges.append(bo[1] @ Q @ bo[0].transpose(0, 2, 1))
    return Gs, Ges


def tool(X, y, Xte, order, order_te, seed=0, combined=True, additive=True, curves=True, parts=(1, 2), folds=FOLDS, only=None):
    """the chosen kind's predictions and a record of the choice. only: fit this kind and skip the choice"""
    n, N, d = X.shape; cand, A, Ae, logs = kinds(X, Xte, combined, additive, curves); fold = np.random.default_rng([seed, 18]).permutation(n) % min(folds, n); Gs, Ges = drift(order, order_te, parts)
    if only is not None:
        cand = [c for c in cand if c[0] == only]
    ev = {}
    for name, Z, Ze, blocks in (cand if len(cand) > 1 else []):
        lm = np.zeros(n)
        for f in range(int(fold.max()) + 1):
            te = fold == f; tr = ~te if te.sum() < n else te; lm[te] = evaluate(fit(Z[tr], blocks, A[tr], [G[tr] for G in Gs], y[tr]), Z[te], A[te], [G[te] for G in Gs], y[te])[0]
        ev[name] = float(lm.sum())
    margin = math.log(max(len(cand) - 1, 1) / PRIOR); pick = cand[0][0]
    if len(cand) > 1:
        best = max(ev, key=ev.get); pick = best if best != "line" and ev[best] - ev["line"] > margin else "line"
    name, Z, Ze, blocks = next(c for c in cand if c[0] == pick); p = fit(Z, blocks, A, Gs, y); pred = evaluate(p, Z, A, Gs, y, Ze, Ae, Ges)[1]
    return pred, {"kind": pick, "evidence": {k: round(v - ev.get("line", 0.0), 2) for k, v in ev.items()}, "margin": round(margin, 2), "candidates": len(cand), "log_inputs": logs, "noise": round(math.sqrt(p["s2"]), 4), "drift": [round(math.sqrt(t), 5) for t in p["ts"]],
                  "spread": np.round(np.sqrt(np.diag(p["S"])), 4).tolist(), "smoothness": [round(math.sqrt(c), 5) for c in p["c2"]], "iters": p["iters"], "gain": float(f"{p['gain']:.2g}")}
