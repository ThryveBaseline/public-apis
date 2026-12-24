"""fleet18: the fleet learner rebuilt on the classical base that real data called for (ARC-17), keeping its search.

Every system i has N training points: inputs X (n, N, d), an order value for each point (time, or the single input), and
an outcome y. One model for the whole fleet:

    y_i = Z_i th + A_i b_i + D_i d_i + e_i,    b_i ~ N(0, S),    d_i ~ N(0, t1 Q1 + t2 Q2),    e_i ~ N(0, s2 I)

  Z th    the fleet's mean, of one KIND: a straight line in the inputs; or a penalised curve of one ARGUMENT plus a
          straight line in the inputs; or a penalised curve of every input (additive)
  A b_i   the system's own level and slopes, with a full covariance S learned from the fleet
  D d_i   the system's own drift along the order value, in two parts (see drift): a random walk about its level and a
          smooth deviation with level and slope taken out
  e_i     noise

th, S, the drift variances, s2 and each curve's smoothness are fitted by restricted maximum likelihood (see fit). An
ARGUMENT is one input, the sum or difference of two standardised inputs, or the logarithm of the ratio or product of two
positive inputs. What the learner
adds to the classical model is the choice of kind and argument: every candidate is fitted with each fold of systems left
out in turn and weighed by the evidence of the left-out systems (a scale mixture of normal densities, as in the earlier
learner, so that one odd system cannot decide). The criterion has more than one optimum on small fleets, and two kinds
fitted from the same start can end at different ones; the left-out evidence then differs for that reason alone. So every
candidate is fitted from two starts, the plain one and the straight line's fitted variances, and keeps the better (see
tool). The straight line is kept unless a candidate beats it by a margin. A
candidate whose fit fails is left out and recorded. Predictions are the best linear unbiased ones under the chosen kind
fitted on the whole fleet. The model has no term in the order value other than the drift: where the order value is not
among the inputs, a system's own straight trend along it is not carried beyond its window.

numpy only; nothing is imported from the earlier learners."""
import itertools
import math

import numpy as np

KAP = 2.0 ** np.arange(0, 15); LW = np.log(np.array([0.5] + [0.5 / 14] * 14))  # the scale mixture of the earlier learner
KNOTS, FOLDS, CYCLES, TOL_LL, WIDE, PRIOR = 16, 4, 400, 1e-4, 50.0, 0.01
FLOOR = 1e-6  # the noise variance is not taken below this: a thousandth of the fleet's spread as a standard deviation
TINY, AMAX = 1e-12, 64.0  # a drift variance under TINY is set to nothing; the longest extrapolation, in plain steps
MODE = 0.5  # two fits of one model whose criteria differ by more than this are taken to be at different optima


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


def reduce(Z, Ze, blocks):
    """blocks: (first column, last column + 1, penalty matrix) for every penalised curve in Z. Every basis sums to one and
    holds a straight line of its argument, so the additive kind, and a curve of a combined argument beside the straight-line
    columns, have directions that are nothing at every training and test row and carry no penalty. They are taken out:
    returns Z Q, Ze Q and the penalties Q' Om Q as full matrices, Q an orthonormal basis of the directions kept."""
    q = Z.shape[-1]; Oms = []
    for lo, hi, Om in blocks:
        P = np.zeros((q, q)); P[lo:hi, lo:hi] = Om; Oms.append(P)
    M = Z.reshape(-1, q).T @ Z.reshape(-1, q) + Ze.reshape(-1, q).T @ Ze.reshape(-1, q) + sum(Oms, np.zeros((q, q))); w, U = np.linalg.eigh(M); Q = U[:, w > 1e-10 * w.max()]
    return Z @ Q, Ze @ Q, [Q.T @ P @ Q for P in Oms]


def climb(crit, step, pack, unpack, state, cycles=CYCLES, tol=TOL_LL, trace=None):
    """Climbs a criterion with a fixed-point step that is slow on plateaus. One cycle: two plain steps, then one
    extrapolation through them in the packed parameters (the squared extrapolation of Varadhan and Roland, 2008), kept only
    if the criterion there is a number and no lower than after the two plain steps. Stops after two cycles in a row that
    gain less than tol, or after cycles cycles. Returns the best (criterion, state, working values) met, the number of
    evaluations, the last cycle's gain and whether the cap was reached. (A plain version that stopped at the first step
    gaining less than 0.001 stopped on a plateau eleven log units under the optimum in one development fit; left-out
    evidence then differed by more than the margin where there was nothing to find.)"""
    J, aux = crit(state); best = (J, state, aux); evals = 1; low = 0; gain = math.inf; cyc = 0
    for cyc in range(cycles):
        s1 = step(state, aux); J1, a1 = crit(s1); s2 = step(s1, a1); J2, a2 = crit(s2); evals += 2; new = (J2, s2, a2)
        if J1 > best[0]:
            best = (J1, s1, a1)
        u0, u1, u2 = pack(state), pack(s1), pack(s2); r = u1 - u0; v = u2 - u1 - r; nr, nv = float(np.linalg.norm(r)), float(np.linalg.norm(v))
        if nr > 0 and nr > nv:  # an extrapolation longer than the two plain steps
            al = -min(nr / max(nv, 1e-300), AMAX); sx = unpack(u0 - 2 * al * r + al * al * v)
            try:
                Jx, ax = crit(sx); evals += 1
                if Jx >= J2:
                    new = (Jx, sx, ax)
            except (np.linalg.LinAlgError, FloatingPointError):
                pass
        gain = new[0] - J; J, state, aux = new
        if trace is not None:
            trace.append((evals, J, gain))
        if J > best[0]:
            best = new
        low = low + 1 if gain < tol else 0
        if low >= 2:
            break
    return best, evals, gain, bool(cyc + 1 >= cycles and low < 2)


def fit(Z, Oms, A, Gs, y, start=None, cycles=CYCLES, tol=TOL_LL, trace=None):
    """Oms: a penalty matrix (q, q) for every penalised curve in Z, as reduce returns them. Gs: G = D Q D' (n, N, N) for
    every part of the drift. The criterion is the restricted log likelihood of the windows (the mean's coefficients
    integrated out, the penalised ones under their penalty). One step: th by penalised generalised least squares; the
    noise and drift variances by the minorise-maximise step for variance components (each multiplied by the root of
    fitted over expected); S and the curves' smoothness by the expectation-maximisation step. The steps are taken together
    and driven by climb, which returns the best parameters met. start: another fit of the same fleet, whose S, noise and
    drift variances are the starting point (a drift variance at nothing is lifted, or the step could never move it)."""
    n, N, k = A.shape; q = Z.shape[-1]; I = np.eye(N); At = A.transpose(0, 2, 1); rk = [int(np.linalg.matrix_rank(Om)) for Om in Oms]; nt = len(Gs); iu = np.triu_indices(k)

    def crit(st):
        S, s2, ts, c2 = st; C = A @ S @ At + s2 * I
        for G, t in zip(Gs, ts):
            C = C + t * G
        Ci = np.linalg.inv(C); ZtCi = np.einsum("niq,nij->nqj", Z, Ci); P = sum((Om / c for Om, c in zip(Oms, c2)), np.zeros((q, q)))
        H = np.einsum("nqj,njr->qr", ZtCi, Z) + P + 1e-8 * np.eye(q); Vth = np.linalg.inv(H); th = Vth @ np.einsum("nqj,nj->q", ZtCi, y); r = y - Z @ th; a = np.einsum("nij,nj->ni", Ci, r)
        J = float(-0.5 * ((r * a).sum() + th @ P @ th + np.linalg.slogdet(C)[1].sum() + np.linalg.slogdet(H)[1] + sum(r_ * math.log(c) for r_, c in zip(rk, c2))))
        if not math.isfinite(J):
            raise FloatingPointError("the criterion is not a number")
        return J, (Ci, ZtCi, Vth, th, a)

    def step(st, aux):
        S, s2, ts, c2 = st; Ci, ZtCi, Vth, th, a = aux; W = ZtCi @ A; b = np.einsum("nki,ni->nk", S @ At, a)
        S1 = (np.einsum("nk,nl->kl", b, b) + n * S - S @ (At @ Ci @ A).sum(0) @ S + S @ np.einsum("nqk,nql->kl", W, Vth @ W) @ S) / n
        s2n = max(float(s2 * math.sqrt((a * a).sum() / max(float(np.trace(Ci, axis1=1, axis2=2).sum() - (Vth * np.einsum("nqj,nrj->qr", ZtCi, ZtCi)).sum()), 1e-12))), FLOOR)
        tsn = [float(t * math.sqrt(max(float(np.einsum("ni,nij,nj->", a, G, a)), 0.0) / max(float(np.einsum("nij,nji->", Ci, G) - (Vth * np.einsum("nqj,nrj->qr", ZtCi @ G, ZtCi)).sum()), 1e-12))) for G, t in zip(Gs, ts)]
        c2n = [max(float((th @ Om @ th + np.trace(Om @ Vth)) / r_), 1e-8) for Om, r_ in zip(Oms, rk)]
        return (S1 + S1.T) / 2 + 1e-10 * np.eye(k), s2n, [t if t > TINY else 0.0 for t in tsn], c2n

    def pack(st):  # the logarithm of S as a matrix, and the logarithms of the variances
        S, s2, ts, c2 = st; w, U = np.linalg.eigh(S); L = (U * np.log(np.maximum(w, 1e-30))) @ U.T
        return np.concatenate([L[iu], np.log([s2] + [max(t, 1e-30) for t in ts] + list(c2))])

    def unpack(u):
        L = np.zeros((k, k)); L[iu] = u[:len(iu[0])]; L = L + L.T - np.diag(np.diag(L)); w, U = np.linalg.eigh(L); S = (U * np.exp(np.clip(w, -60.0, 30.0))) @ U.T; e = np.exp(np.clip(u[len(iu[0]):], -70.0, 30.0))
        return (S + S.T) / 2 + 1e-10 * np.eye(k), max(float(e[0]), FLOOR), [float(t) if t > TINY else 0.0 for t in e[1:1 + nt]], [max(float(c), 1e-8) for c in e[1 + nt:]]

    st0 = (np.eye(k), 0.1, [0.01] * nt, [1.0] * len(Oms)) if start is None else (np.array(start["S"]), max(float(start["s2"]), FLOOR), [max(float(t), 1e-6) for t in start["ts"]], [1.0] * len(Oms))
    (J, (S, s2, ts, c2), aux), evals, gain, capped = climb(crit, step, pack, unpack, st0, cycles, tol, trace)
    return {"th": aux[3], "S": S, "s2": s2, "ts": list(ts), "c2": list(c2), "J": J, "iters": evals, "gain": gain, "capped": capped, "start": "plain" if start is None else "given"}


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
    """the parts of a system's own drift along the order value, each a penalised curve on KNOTS knots whose covariance is the
    generalised inverse of its penalty: 1 first differences (a random walk about the system's level; the level itself is
    left to A), 2 second differences (a smooth deviation with its level and slope taken out). Neither carries a straight
    trend along the order value: that is in the model only where the order value is among the inputs."""
    mo, so = float(order.mean()), float(order.std()) or 1.0; bo = basis((order - mo) / so, (order_te - mo) / so); Gs, Ges = [], []
    if bo is not None:
        K = bo[0].shape[-1]
        for o in parts:
            D = np.diff(np.eye(K), o, axis=0); Q = np.linalg.pinv(D.T @ D); Gs.append(bo[0] @ Q @ bo[0].transpose(0, 2, 1)); Ges.append(bo[1] @ Q @ bo[0].transpose(0, 2, 1))
    return Gs, Ges


def tool(X, y, Xte, order, order_te, seed=0, combined=True, additive=True, curves=True, parts=(1, 2), folds=FOLDS, only=None):
    """the chosen kind's predictions and a record of the choice. only: fit this kind and skip the choice.

    The choice, with each fold of systems left out in turn: the straight line is fitted to the others from the plain
    start. Every other candidate is fitted twice, from the plain start and from the straight line's fitted variances, and
    keeps the fit with the higher criterion. Where a candidate's plain start ends more than MODE higher than its other
    start it has found another optimum: the straight line is then tried from that candidate's variances and, if that
    raises its own criterion by more than MODE, moves there, and every candidate is tried once more from the line's new
    variances. Each kind is then weighed by the evidence of the left-out systems under its fit.
    A candidate other than the straight line whose fit fails, or whose evidence is not a number, is left out and recorded;
    the margin stays that of the number of candidates tried. The chosen kind is fitted to the whole fleet from the same two
    starts; if that fails the straight line is used."""
    n, N, d = X.shape; cand, A, Ae, logs = kinds(X, Xte, combined, additive, curves); fold = np.random.default_rng([seed, 18]).permutation(n) % min(folds, n); Gs, Ges = drift(order, order_te, parts); line = reduce(*cand[0][1:])
    if only is not None:
        cand = [c for c in cand if c[0] == only]
    cand = [(name,) + reduce(Z, Ze, blocks) for name, Z, Ze, blocks in cand]; ev = {}; failed = []; moves = 0

    def two(Z, Oms, rows, pl):  # the better of the plain start and a start at the straight line's variances
        G = [g[rows] for g in Gs]; a, b = fit(Z[rows], Oms, A[rows], G, y[rows]), fit(Z[rows], Oms, A[rows], G, y[rows], start=pl)
        return (a if a["J"] > b["J"] else b), a["J"] > b["J"] + MODE
    if len(cand) > 1:
        lm = {c[0]: np.zeros(n) for c in cand}
        for f in range(int(fold.max()) + 1):
            te = fold == f; tr = ~te if te.sum() < n else te; G = [g[tr] for g in Gs]; Ge = [g[te] for g in Gs]; pl = fit(line[0][tr], [], A[tr], G, y[tr]); got = {}; moved = False
            for name, Z, Ze, Oms in cand[1:]:
                if name in failed:
                    continue
                try:
                    got[name], other = two(Z, Oms, tr, pl)
                    if other:  # another optimum: the straight line is tried from there
                        p2 = fit(line[0][tr], [], A[tr], G, y[tr], start=got[name])
                        if p2["J"] > pl["J"] + MODE:
                            pl = p2; moved = True
                except (np.linalg.LinAlgError, FloatingPointError):
                    failed.append(name)
            moves += moved; lm["line"][te] = evaluate(pl, line[0][te], A[te], Ge, y[te])[0]
            for name, Z, Ze, Oms in cand[1:]:
                if name in failed:
                    continue
                try:
                    if moved:
                        p3 = fit(Z[tr], Oms, A[tr], G, y[tr], start=pl); got[name] = p3 if p3["J"] > got[name]["J"] else got[name]
                    lm[name][te] = evaluate(got[name], Z[te], A[te], Ge, y[te])[0]
                    if not np.isfinite(lm[name][te]).all():
                        raise FloatingPointError("the evidence is not a number")
                except (np.linalg.LinAlgError, FloatingPointError):
                    failed.append(name)
        ev = {name: float(v.sum()) for name, v in lm.items() if name not in failed}
    margin = math.log(max(len(cand) - 1, 1) / PRIOR); pick = cand[0][0]
    if len(cand) > 1:
        best = max(ev, key=ev.get); pick = best if best != "line" and ev[best] - ev["line"] > margin else "line"
    rows = np.ones(n, bool)

    def final(kind):
        if kind == "line":
            Z, Ze, Oms = line; p = fit(Z, Oms, A, Gs, y)
        else:
            name, Z, Ze, Oms = next(c for c in cand if c[0] == kind); p = two(Z, Oms, rows, fit(line[0], [], A, Gs, y))[0]
        pred = evaluate(p, Z, A, Gs, y, Ze, Ae, Ges)[1]
        if not np.isfinite(pred).all():
            raise FloatingPointError("a prediction is not a number")
        return p, pred
    try:
        p, pred = final(pick)
    except (np.linalg.LinAlgError, FloatingPointError):
        if pick == "line" or only is not None:
            raise
        failed.append(pick + " (on the whole fleet)"); pick = "line"; p, pred = final(pick)
    return pred, {"kind": pick, "evidence": {k: round(v - ev.get("line", 0.0), 2) for k, v in ev.items()}, "margin": round(margin, 2), "candidates": len(cand), "failed": failed, "line_moved_in_folds": int(moves), "log_inputs": logs, "noise": round(math.sqrt(p["s2"]), 4),
                  "drift": [round(math.sqrt(t), 5) for t in p["ts"]], "spread": np.round(np.sqrt(np.diag(p["S"])), 4).tolist(), "smoothness": [round(math.sqrt(c), 5) for c in p["c2"]], "iters": p["iters"], "gain": float(f"{p['gain']:.2g}"), "capped": p["capped"], "start": p["start"]}
