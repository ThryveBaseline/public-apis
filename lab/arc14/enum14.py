"""ARC-14 candidate terms: every short expression in the blind brief's own operators, as a table over (x, y, u).

Atoms are x, y, u and the constants 1 to 7. Operators are + - * ** % // and the comparisons >=, > and ==
(a comparison is 1 or 0). Enumerated: every expression with at most two operators; where(c, e1, e2) with c a
comparison of two atoms and e1, e2 each an atom or a sum or difference of two atoms; and such a comparison times
any one-operator expression. Two expressions are the same candidate when their tables (mod 7) differ by a
multiple and by k1 x + k2 u + k3; the shortest expression names the candidate."""
import itertools
import time

import numpy as np

M = 7
X, Y, U = [v.ravel() for v in np.meshgrid(np.arange(M), np.arange(M), np.arange(M), indexing="ij")]
INV = {1: 1, 2: 4, 3: 5, 4: 2, 5: 3, 6: 6}
P0, PX, PU = 0, 49, 1                                   # cells (0,0,0), (1,0,0), (0,0,1) in the raveled table


def canon(tb):
    """Reduce mod 7, remove the affine part in x and u, scale so the first non-zero entry is 1. None if nothing is left."""
    h = tb % M; v0 = h[P0]; h = (h - v0 - (h[PX] - v0) * X - (h[PU] - v0) * U) % M
    nz = np.flatnonzero(h)
    if not len(nz):
        return None
    return ((h * INV[int(h[nz[0]])]) % M).astype(np.int8)


def atoms():
    out = [(X.copy(), "x", 1), (Y.copy(), "y", 1), (U.copy(), "u", 1)]
    return out + [(np.full(M ** 3, k), str(k), 1) for k in range(1, 8)]


def combine(A, B, ops="+-*^%/gG="):
    """All binary results of A (op) B. Each entry is (table, text, size)."""
    (a, sa, na), (b, sb, nb) = A, B; out = []; n = na + nb + 1
    if "+" in ops and sa <= sb:
        out.append((a + b, f"({sa}+{sb})", n))
    if "-" in ops:
        out.append((a - b, f"({sa}-{sb})", n))
    if "*" in ops and sa <= sb:
        out.append((a * b, f"({sa}*{sb})", n))
    if "^" in ops and b.min() >= 0 and b.max() <= 7 and np.abs(a).max() <= 60 and not (b == b[0]).all() | (b[0] <= 1) & (b == b[0]).all():
        out.append((a ** b, f"({sa}**{sb})", n))
    elif "^" in ops and (b == b[0]).all() and 2 <= b[0] <= 6 and np.abs(a).max() <= 60:
        out.append((a ** b, f"({sa}**{sb})", n))
    if b.min() >= 1 and b.max() <= 50 and not (b == 1).all():
        if "%" in ops:
            out.append((a % b, f"({sa}%{sb})", n))
        if "/" in ops:
            out.append((a // b, f"({sa}//{sb})", n))
    if "g" in ops:
        out.append(((a >= b).astype(np.int64), f"({sa}>={sb})", n))
    if "G" in ops:
        out.append(((a > b).astype(np.int64), f"({sa}>{sb})", n))
    if "=" in ops and sa <= sb:
        out.append(((a == b).astype(np.int64), f"({sa}=={sb})", n))
    return [(t, s, k) for t, s, k in out if np.abs(t).max() <= 10 ** 6]


def dedupe(items, seen):
    out = []
    for t, s, n in items:
        k = t.tobytes()
        if k not in seen:
            seen[k] = (s, n); out.append((t, s, n))
    return out


def levels(verbose=True):
    t0 = time.time(); seen = {}
    L1 = dedupe(atoms(), seen)
    L2 = dedupe([r for A in L1 for B in L1 for r in combine(A, B)], seen)
    L3 = dedupe([r for A in L2 for B in L1 for r in combine(A, B) + combine(B, A)], seen)
    if verbose:
        print(f"raw tables: atoms {len(L1)}, size 3: {len(L2)}, size 5: {len(L3)}  ({time.time() - t0:.1f} s)", flush=True)
    return L1, L2, L3, seen


def gated(L1, L2, seen):
    """where(c, e1, e2) with c a comparison of two atoms and e1, e2 atoms or sums and differences of atoms;
    and an indicator of that kind times any size-3 expression."""
    conds = [r for A in L1 for B in L1 for r in combine(A, B, "gG=") if not (r[0] == r[0][0]).all()]
    cs = {}
    for t, s, n in conds:
        cs.setdefault(t.tobytes(), (t, s, n))
    conds = list(cs.values())
    small = L1 + [r for A in L1 for B in L1 for r in combine(A, B, "+-") if not (r[0] == r[0][0]).all()]
    sm = {}
    for t, s, n in small:
        sm.setdefault(t.tobytes(), (t, s, n))
    small = list(sm.values()); out = []
    for c, sc, nc in conds:
        for (a, sa, na), (b, sb, nb) in itertools.permutations(small, 2):
            out.append((np.where(c == 1, a, b), f"where({sc},{sa},{sb})", nc + na + nb + 1))
        for e, se, ne in L2:
            out.append((c * e, f"({sc}*{se})", nc + ne + 1))
    return dedupe(out, seen), len(conds), len(small)


def directions(items):
    """Distinct candidates, shortest expression first. Returns tables (K, 343) int8, texts, sizes, uses-y flags."""
    best = {}
    for t, s, n in sorted(items, key=lambda r: (r[2], len(r[1]), r[1])):
        h = canon(t)
        if h is not None:
            best.setdefault(h.tobytes(), (h, s, n))
    H = np.array([v[0] for v in best.values()]); txt = [v[1] for v in best.values()]; size = np.array([v[2] for v in best.values()])
    h3 = H.reshape(-1, M, M, M); uses_y = (h3 != h3[:, :, :1, :]).any((1, 2, 3))
    return H, txt, size, uses_y


def build():
    """The registered candidate set: every expression of size 5 or less, and the gated forms."""
    L1, L2, L3, seen = levels(verbose=False); G, _, _ = gated(L1, L2, seen)
    return directions(L1 + L2 + L3 + G)


if __name__ == "__main__":
    import hashlib
    H, txt, size, uy = build()
    print(len(H), "candidates;", int((~uy).sum()), "do not use y; by size", {int(k): int((size == k).sum()) for k in np.unique(size)})
    print("sha256 of the tables", hashlib.sha256(H.tobytes()).hexdigest())
