"""ARC-18 post-hoc 1: the rival with cubic regression spline marginals (an outside reviewer's suspect).

The frozen rival (real18.gamm) builds its tensor-product smooth from piecewise-linear marginal bases on evenly spaced
knots, with a second-difference penalty on the coefficients. The software the rival is named after builds it by default
from cubic regression spline marginals with a curvature penalty. An outside reviewer named that as the single
difference most likely to still favour the learner. This file makes two variants of the frozen rival and changes
nothing else in it: the function's own source text is read from the frozen file and three pieces of it are replaced,
each asserted to occur exactly once.

  GAMMC  cubic regression spline marginals (the cardinal natural cubic spline basis: the coefficients are the values
         at the knots) with the integrated squared second derivative as each margin's penalty, on the frozen rival's
         own knots (evenly spaced over the range of the input, the same number). This isolates the basis.
  GAMMQ  the same basis with the knots at evenly spaced ranks of the distinct training values of the input, the end
         knots at the ends of the range. As far as I know this is how the named software places them by default; it
         was not checked against that software here. A margin with fewer distinct values than knots keeps the evenly
         spaced knots.

The null space of each margin's penalty is the straight lines, as with the frozen penalty, so the rank the frozen
criterion uses is unchanged. Neither variant is the named software.
"""
import inspect
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "..", "arc17"))
import fleet18 as F  # noqa: E402,F401  (the transformed source refers to it)
import real18 as R  # noqa: E402


def crmat(kn):
    """for knots kn: the map from the values at the knots to the second derivatives there (natural ends), and the penalty"""
    K = len(kn); h = np.diff(kn); D = np.zeros((K - 2, K)); B = np.zeros((K - 2, K - 2))
    for i in range(K - 2):
        D[i, i] = 1.0 / h[i]; D[i, i + 1] = -1.0 / h[i] - 1.0 / h[i + 1]; D[i, i + 2] = 1.0 / h[i + 1]; B[i, i] = (h[i] + h[i + 1]) / 3.0
        if i < K - 3:
            B[i, i + 1] = B[i + 1, i] = h[i + 1] / 6.0
    BiD = np.linalg.solve(B, D); Fm = np.zeros((K, K)); Fm[1:-1] = BiD
    return Fm, D.T @ BiD


def crb(u, kn):
    """cubic regression spline basis at u: one column for each knot, the value of the spline that is 1 there and 0 at the others"""
    Fm, _ = crmat(kn); u = np.clip(u, kn[0], kn[-1]); j = np.clip(np.searchsorted(kn, u, side="right") - 1, 0, len(kn) - 2); h = kn[j + 1] - kn[j]
    am, ap = (kn[j + 1] - u) / h, (u - kn[j]) / h; cm, cp = ((kn[j + 1] - u) ** 3 / h - h * (kn[j + 1] - u)) / 6.0, ((u - kn[j]) ** 3 / h - h * (u - kn[j])) / 6.0
    out = cm[..., None] * Fm[j] + cp[..., None] * Fm[j + 1]
    np.put_along_axis(out, j[..., None], np.take_along_axis(out, j[..., None], -1) + am[..., None], -1); np.put_along_axis(out, (j + 1)[..., None], np.take_along_axis(out, (j + 1)[..., None], -1) + ap[..., None], -1)
    return out


def even(x, lo, hi, K):
    """the frozen rival's knots"""
    return np.linspace(lo, hi if hi > lo else lo + 1.0, K)


def ranks(x, lo, hi, K):
    """knots at evenly spaced ranks of the distinct training values, the ends at the ends of the range"""
    v = np.unique(np.asarray(x, float).ravel()); n = len(v)
    if n < K or not hi > lo:
        return even(x, lo, hi, K)
    pos = (n - 1) / (K - 1) * np.arange(K); i = np.minimum(np.floor(pos).astype(int), n - 2); kn = v[i] + (pos - i) * (v[i + 1] - v[i]); kn[0], kn[-1] = lo, hi
    return kn if np.all(np.diff(kn) > 1e-9 * (hi - lo)) else even(x, lo, hi, K)


EDITS = [
    ("H = F.hat(U[..., j], np.linspace(lo, hi if hi > lo else lo + 1.0, K))", "H = CRB(U[..., j], KNOTS(Z[..., j], lo, hi, K))"),
    ("D = np.diff(np.eye(K), 2, axis=0); P1 = D.T @ D; Ss = []",
     "Ss = []; PJ = [CRMAT(KNOTS(Z[..., j], min(float(Z[..., j].min()), float(Ze[..., j].min())), max(float(Z[..., j].max()), float(Ze[..., j].max())), K))[1] for j in range(d)]"),
    ("m = np.kron(m, P1 if i == j else np.eye(K))", "m = np.kron(m, PJ[i] if i == j else np.eye(K))"),
]


def variant(knots):
    src = inspect.getsource(R.gamm)
    for a, b in EDITS:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    ns = dict(vars(R)); ns.update(CRB=crb, CRMAT=crmat, KNOTS=knots); exec(compile(src, "real18.gamm with cubic marginals", "exec"), ns)
    return ns["gamm"]


gammc, gammq = variant(even), variant(ranks)
FORMS = {"GAMMC": gammc, "GAMMQ": gammq}
