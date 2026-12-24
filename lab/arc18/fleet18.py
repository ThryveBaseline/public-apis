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
positive inputs. What the learner adds to the classical model is the choice of kind and argument: every candidate is
fitted with each fold of systems left out in turn and weighed by the evidence of the left-out systems (a scale mixture
of normal densities, as in the earlier learner, so that one odd left-out system cannot decide). The criterion has more
than one optimum on small fleets, and two kinds fitted from the same start can end at different ones; the left-out
evidence then differs for that reason alone. So the straight line is fitted from five starts and every candidate from
three, one of them the straight line's own fit, and each keeps the fit with the highest criterion (see both). The
straight line is kept unless a candidate beats it by a margin. A candidate whose fit fails is left out and recorded.
Predictions are the best linear unbiased ones under the chosen kind fitted on the whole fleet. The same fits also give
a second choice, by the evidence with every left-out system's own level left free (tool, level_free): a variant, kept
beside the learner because a curve can gain evidence by taking up a system whose level stands out. The model has no
term in the order value other than the drift: where the order value is not among the inputs, a system's own straight
trend along it is not carried beyond its window.

numpy only; nothing is imported from the earlier learners."""
import itertools
import math

import numpy as np

KAP = 2.0 ** np.arange(0, 15); LW = np.log(np.array([0.5] + [0.5 / 14] * 14))  # the scale mixture of the earlier learner
KNOTS, FOLDS, CYCLES, TOL_LL, WIDE, PRIOR = 16, 4, 400, 1e-4, 50.0, 0.01
FLOOR = 1e-6  # the noise variance is not taken below this: a thousandth of the fleet's spread as a standard deviation
TINY, AMAX = 1e-12, 64.0  # a drift variance under TINY is set to nothing; the longest extrapolation, in plain steps
MODE = 0.5  # two fits of one model whose criteria differ by more than this are taken to be at different optima
FLAT = 1e-4  # a curve's starting variance when a fit starts at the straight line's own fit
FAIL = (np.linalg.LinAlgError, ArithmeticError)  # what a fit may raise: a matrix that cannot be factored, a number that is not one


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
            except FAIL:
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


def fit(Z, Oms, A, Gs, y, start=None, flat=False, cycles=CYCLES, tol=TOL_LL, trace=None):
    """Oms: a penalty matrix (q, q) for every penalised curve in Z, as reduce returns them. Gs: G = D Q D' (n, N, N) for
    every part of the drift. The criterion is the restricted log likelihood of the windows (the mean's coefficients
    integrated out, the penalised ones under their penalty). One step: th by penalised generalised least squares; the
    noise and drift variances by the minorise-maximise step for variance components (each multiplied by the root of
    fitted over expected); S and the curves' smoothness by the expectation-maximisation step. The steps are taken together
    and driven by climb, which returns the best parameters met. start: another fit of the same fleet, whose S, noise and
    drift variances are the starting point (a drift variance at nothing is lifted, or the step could never move it).
    flat: the curves then start with a variance of FLAT in place of 1, which is nearly the straight line: with the straight
    line's fit as the start, the fit begins where the straight line ended."""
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

    st0 = (np.eye(k), 0.1, [0.01] * nt, [1.0] * len(Oms)) if start is None else (np.array(start["S"]), max(float(start["s2"]), FLOOR), [max(float(t), 1e-6) for t in start["ts"]], [FLAT if flat else 1.0] * len(Oms))
    (J, (S, s2, ts, c2), aux), evals, gain, capped = climb(crit, step, pack, unpack, st0, cycles, tol, trace)
    return {"th": aux[3], "S": S, "s2": s2, "ts": list(ts), "c2": list(c2), "J": J, "iters": evals, "gain": gain, "capped": capped, "start": "plain" if start is None else "given"}


def evaluate(p, Z, A, Gs, y, Ze=None, Ae=None, Ges=None, free=False):
    """the evidence of every system's window under the fit p, and the predictions at Ze. free: the system's own level is
    given a flat prior, so the evidence is the density of the window's N - 1 contrasts and says nothing of levels."""
    n, N, _ = A.shape; C = A @ p["S"] @ A.transpose(0, 2, 1) + p["s2"] * np.eye(N)
    for G, t in zip(Gs, p["ts"]):
        C = C + t * G
    Ci = np.linalg.inv(C); r = y - Z @ p["th"]; a = np.einsum("nij,nj->ni", Ci, r)
    if free:
        w = Ci.sum(-1); den = w.sum(-1); lm = mixk(((r * a).sum(-1) - (w * r).sum(-1) ** 2 / den)[:, None], (np.linalg.slogdet(C)[1] + np.log(den))[:, None], N - 1)[:, 0]
    else:
        lm = mixk((r * a).sum(-1)[:, None], np.linalg.slogdet(C)[1][:, None], N)[:, 0]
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


def corners(k, nt):
    """four more starting points for the straight line's variances, away from the plain one: the noise at its floor with the
    random walk carrying the rest; little noise; the smooth part of the drift alone; wide levels and slopes under much noise"""
    return [dict(S=0.3 * np.eye(k), s2=FLOOR, ts=[0.1, 1e-6][:nt]), dict(S=0.3 * np.eye(k), s2=4e-4, ts=[0.01, 1e-6][:nt]), dict(S=0.3 * np.eye(k), s2=0.05, ts=[1e-6, 0.05][:nt]), dict(S=2.0 * np.eye(k), s2=0.5, ts=[1e-6, 1e-6][:nt])]


def named(p, label):
    p["start"] = label
    return p


def straight(Z, A, Gs, y):
    """a mean without penalised curves (the straight line) fitted from five starts, the plain one and the four corners; the
    fit with the highest criterion is kept. A corner start that fails is passed over; the plain start failing is a failure."""
    fits = [named(fit(Z, [], A, Gs, y), "plain")]
    for j, st in enumerate(corners(A.shape[-1], len(Gs))):
        try:
            fits.append(named(fit(Z, [], A, Gs, y, start=st), f"corner {j + 1}"))
        except FAIL:
            pass
    return max(fits, key=lambda q: q["J"])


def both(X, y, Xte, order, order_te, seed=0, combined=True, additive=True, curves=True, parts=(1, 2), folds=FOLDS, only=None):
    """the chosen kind's predictions and a record of the choice, twice: by the evidence of the left-out systems' windows, and
    by that evidence with every left-out system's own level left free (evaluate, free). Both come from the same fits.
    only: fit this kind and skip the choice.

    The choice, with each fold of systems left out in turn. The straight line is fitted to the others from the plain start
    and from four more (corners) and keeps the fit with the highest criterion. Every other candidate is fitted three
    times, from the plain start, from the straight line's fitted variances, and from the straight line's fit itself
    (its variances, the curves starting flat), and keeps the highest criterion; the third start makes the candidate climb
    from where the straight line ended, so that the two are not compared at unrelated optima. Where a candidate's plain
    start ends more than MODE above its other two it has found another optimum: the straight line is then tried from that
    candidate's variances and, if that raises its own criterion by more than MODE, moves there, and every candidate is
    tried once more from the line's new variances and fit. Each kind is then weighed by the evidence of the left-out
    systems under its fit. A candidate other than the straight line whose fit fails, or whose evidence is not a number, is
    left out and recorded; the margin stays that of the number of candidates tried. The chosen kind is fitted to the whole
    fleet from the same starts; if that fails the straight line is used."""
    n, N, d = X.shape; cand, A, Ae, logs = kinds(X, Xte, combined, additive, curves); fold = np.random.default_rng([seed, 18]).permutation(n) % min(folds, n); Gs, Ges = drift(order, order_te, parts); line = reduce(*cand[0][1:])
    if only is not None:
        cand = [c for c in cand if c[0] == only]
    cand = [(name,) + reduce(Z, Ze, blocks) for name, Z, Ze, blocks in cand]; ev = [{}, {}]; failed = []; moves = 0; kept = {}; capped = 0

    def best_line(rows):
        return straight(line[0][rows], A[rows], [g[rows] for g in Gs], y[rows])

    def from_line(Z, Oms, rows, pl, tag=""):  # from the straight line's variances, and from its fit
        G = [g[rows] for g in Gs]
        return [named(fit(Z[rows], Oms, A[rows], G, y[rows], start=pl), "the line's variances" + tag), named(fit(Z[rows], Oms, A[rows], G, y[rows], start=pl, flat=True), "the line's fit" + tag)]

    def three(Z, Oms, rows, pl):
        a = named(fit(Z[rows], Oms, A[rows], [g[rows] for g in Gs], y[rows]), "plain"); bc = from_line(Z, Oms, rows, pl)
        return max([a] + bc, key=lambda q: q["J"]), a["J"] > max(q["J"] for q in bc) + MODE
    if len(cand) > 1:
        lm = [{c[0]: np.zeros(n) for c in cand} for _ in ev]
        for f in range(int(fold.max()) + 1):
            te = fold == f; tr = ~te if te.sum() < n else te; G = [g[tr] for g in Gs]; Ge = [g[te] for g in Gs]; pl = best_line(tr); got = {}; moved = False
            for name, Z, Ze, Oms in cand[1:]:
                if name in failed:
                    continue
                try:
                    got[name], other = three(Z, Oms, tr, pl)
                except FAIL:
                    failed.append(name)
                    continue
                if other:  # another optimum: the straight line is tried from there; if that try fails the line stays
                    try:
                        p2 = named(fit(line[0][tr], [], A[tr], G, y[tr], start=got[name]), "a candidate's variances")
                        if p2["J"] > pl["J"] + MODE:
                            pl = p2; moved = True
                    except FAIL:
                        pass
            moves += moved; capped += pl["capped"]
            for e, free in zip(lm, (False, True)):
                e["line"][te] = evaluate(pl, line[0][te], A[te], Ge, y[te], free=free)[0]
            for name, Z, Ze, Oms in cand[1:]:
                if name in failed:
                    continue
                try:
                    if moved:
                        got[name] = max([got[name]] + from_line(Z, Oms, tr, pl, ", moved"), key=lambda q: q["J"])
                    for e, free in zip(lm, (False, True)):
                        e[name][te] = evaluate(got[name], Z[te], A[te], Ge, y[te], free=free)[0]
                        if not np.isfinite(e[name][te]).all():
                            raise FloatingPointError("the evidence is not a number")
                    kept[got[name]["start"]] = kept.get(got[name]["start"], 0) + 1; capped += got[name]["capped"]
                except FAIL:
                    failed.append(name)
        ev = [{name: float(v.sum()) for name, v in e.items() if name not in failed} for e in lm]
    margin = math.log(max(len(cand) - 1, 1) / PRIOR); picks = [cand[0][0], cand[0][0]]
    if len(cand) > 1:
        for j, e in enumerate(ev):
            best = max(e, key=e.get); picks[j] = best if best != "line" and e[best] - e["line"] > margin else "line"
    rows = np.ones(n, bool)

    def final(kind):
        if kind == "line":
            Z, Ze, Oms = line; p = best_line(rows)
        else:
            name, Z, Ze, Oms = next(c for c in cand if c[0] == kind); p = three(Z, Oms, rows, best_line(rows))[0]
        pred = evaluate(p, Z, A, Gs, y, Ze, Ae, Ges)[1]
        if not np.isfinite(pred).all():
            raise FloatingPointError("a prediction is not a number")
        return p, pred
    out = []; rel = [{name: round(v - e.get("line", 0.0), 2) for name, v in e.items()} for e in ev]
    for j, pick in enumerate(picks):
        if j == 1 and pick == picks[0]:  # the same kind by both evidences: the same fit
            out.append((out[0][0], dict(out[0][1], by="the evidence with the level left free"))); break
        lost = []
        try:
            p, pred = final(pick)
        except FAIL:
            if pick == "line" or only is not None:
                raise
            lost.append(pick + " (on the whole fleet)"); pick = "line"; p, pred = final(pick)
        out.append((pred, {"kind": pick, "by": ("the evidence", "the evidence with the level left free")[j], "evidence": rel[0], "evidence_level_free": rel[1], "kind_by_evidence": picks[0], "kind_by_level_free": picks[1], "margin": round(margin, 2),
                           "candidates": len(cand), "failed": failed + lost, "line_moved_in_folds": int(moves), "cross_fits_at_cap": int(capped), "cross_fits_kept_from": kept, "log_inputs": logs, "noise": round(math.sqrt(p["s2"]), 4),
                           "drift": [round(math.sqrt(t), 5) for t in p["ts"]], "spread": np.round(np.sqrt(np.diag(p["S"])), 4).tolist(), "smoothness": [round(math.sqrt(c), 5) for c in p["c2"]], "iters": p["iters"], "gain": float(f"{p['gain']:.2g}"),
                           "capped": p["capped"], "start": p["start"]}))
    return out


def tool(X, y, Xte, order, order_te, seed=0, level_free=False, **kw):
    """the learner: the chosen kind's predictions and the record of the choice (see both). level_free: the choice is made
    by the evidence with every left-out system's own level left free."""
    return both(X, y, Xte, order, order_te, seed, **kw)[1 if level_free else 0]
