#!/usr/bin/env python3
"""ASM-01: what the missing answers could do. The range of H1 over every way of filling in the reads that are missing.

SYNTHETIC in "run"; the functions take any table of reads. No benchmark, no
reader and no result of any study is used. analysis.py is a draft and is not
frozen. Nothing here is adopted.

Why this exists. The module's rule for a missing read (an unread unit is
never scored as a miss, section 36) is right if the reads that are missing
are like the reads that are there. It cannot know that. The other lab
proposed (2026-12-14) the check that needs no such assumption: for the
reads observed, let each unknown conviction be 0 or 1, recompute H1 with
the choice of the stronger member redone each time, and report whether
opposite conclusions remain possible. That is a range of identification and
not an interval of confidence: it says what the data cannot rule out,
whatever the sample size. The idea is the worst-case bound of the
literature on partial identification (Manski 1989; Horowitz and Manski
2000; cited from memory, not re-read for this file).

What is computed, for a table X[participant, draw, unit] with nan where a
read is missing:
  exact(X)   every filling, for at most 12 missing reads: the least and
             greatest value of the statistic.
  bound(X)   for any number. H1 scores a unit from that unit's reads alone
             once it is settled, for each pair and program, which member is
             the stronger. So for each program: over every way of settling
             that which the recalls could allow, the best filling unit by
             unit, summed. This can only overstate the range, because it
             does not ask that one filling produce the settlement it used.
             It returns the outer range, and the two fillings it found with
             the statistic recomputed on each in full, which is an inner
             range that some filling really attains. Where the two agree the
             range is exact.
  exact2(X)  the exact range when there are two programs, as in this
             design, with a filling that attains each end. Which member of
             a pair is the stronger on one program's units depends on the
             other program's reads only through how many convictions each
             participant has there. So for each program the best total is
             tabulated for every count it could end with and every order
             the other program's counts could give, and the best pair of
             end states that agree with each other is taken. Where the
             tables would be too large it is not used and the relaxation's
             range stands, marked as such.
  The side of the margin is called settled when the whole range lies on one
  side of it. That is a statement about the sample's statistic, true for
  every filling; it is not a verdict, which also needs an interval.
  The conclusion is called
     held        the unit rule gives the same verdict on the fillings at
                 the two ends as the module's rule gave on the reads
                 observed (a filling between the ends is not examined, so
                 "held" is evidence and not a proof);
     opposite    one filling is supported and the other refuted;
     open        anything else: some filling leaves it unresolved or the
                 module's rule could not decide.

    envelope.py check                         exact against bound on small tables
    envelope.py run [reps=500] [B=1000] [seed=20270102] [jobs=4]
        Output: envelope_F4.json.

Worlds for "run": three bases, four participants, 84 units, one unit to a
call. Missing unit by unit as in void_sim.py (each participant loses both
reads of a unit with probability 0.005, 0.02, 0.05), and "on its misses":
with probability 0.10 or 0.30 a participant's reads of a unit are missing
when it convicted the unit in neither read, and never otherwise. The second
is the case section 36 named as outside its worlds.

Expected, written before any run of this script (2026-12-14). S follows
from the definitions; P is a prediction.
  N1 S  check: the outer range holds the exact range on every small table,
        and the inner range lies inside the exact one.
  N2 P  check: outer, inner and exact agree on at least 90% of small tables.
  N3 P  run, unit by unit: the mean width of the range is at least 0.03 at
        0.02, at most 0.02 at 0.005, and at 0.05 at least twice its width
        at 0.02, on every base.
  N4 P  run, base with no complementarity, 0.05: fewer than half of the
        refutations under the module's rule are "held".
  N5 P  run, same base, 0.005: at least 80% of them are "held".
  N6 S  run: the statistic of the complete table (which the simulation
        knows) lies inside the outer range in every sample.
  N7 P  run, missing on its misses, 0.30: on at least one base the module's
        rule is wrong about the value with nothing missing in more than 5%
        of samples; and over those two worlds at most 10% of its wrong
        claims are "held".

Seen before this file was hashed, and what was changed because of it
(2026-12-14). N1-N7 above were written before any run. Then:
  - check, 60 small tables with the run's seed, relaxation only: outer held
    the exact range on 60, inner inside on 60, all three agreed on 8. N2 is
    therefore known to fail and is kept as written.
  - on another seed, 40 samples a world: the relaxation's outer range was
    close to twice as wide as its inner one. A bracket that loose is a poor
    instrument, so exact2 was written.
  - exact2 on another seed: equal to the every-filling range on 150 of 150
    small tables, its fillings attaining it on 150; and on 12 samples a
    world its mean width was about 0.010, 0.031 and 0.08 at 0.005, 0.02 and
    0.05 on two bases and 0.006, 0.016, 0.07 on the nested base, the
    relaxation being about a fifth wider. N3 as written is therefore
    expected to fail on the nested base at 0.02.
  No verdict was computed in any of this: N4, N5 and N7 are unseen, with
  the fillings now those at the ends of the exact range where it is used.
Added at the same time, after the looks above and before any verdict:
  X1 S  check: exact2 equals the every-filling range on every small table
        and its fillings attain it. (Seen to hold on another seed.)
  X2 S  run: wherever exact2 is used, its fillings attain its range when
        the statistic is recomputed in full, the relaxation contains it,
        and the complete table's statistic lies inside it.
  X3 P  unit by unit at 0.02: the side of the margin is settled in at least
        80% of samples on the base with no complementarity, and in fewer
        than 20% on the 25% base (whose value with nothing missing lies
        just under the margin).
  X4 P  unit by unit at 0.005, no complementarity: settled in at least 95%.
  X5 P  exact2 is used in at least 95% of the samples of every world.
        (One of 12 was too large in one world on another seed.)
  If X1 or X2 fails the exact method is wrong and only the relaxation is
  reported.

  What follows, fixed now. If N1 and N6 hold the range is sound and this
  lab puts it to the other lab as the report that goes beside every claim
  made with reads missing: a claim that is not "held" is reported as not
  identified, with the count of reads that would have to be read again. If
  N3's first part holds, the bound on voids proposed in section 36 (1 in
  100) is too loose to be judged by error rates alone, and the range takes
  its place as the test of whether a given experiment's missing reads
  matter. If N1 or N6 fails the code is wrong and nothing is concluded.
"""
import itertools
import json
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import one_unit_sim as ou  # noqa: E402
import rule_sim2 as old  # noqa: E402

N, F, DELTA = ou.N, ou.F, ou.DELTA
EXACT_LIMIT = 12
EXACT2_LIMIT = 6_000_000
EXACT2_BYTES = 1 << 30                                                       # working memory the grids of one program may take


def value(X, vendor, prog):
    return float(analysis.H1(X, vendor, prog, "mean").scores().mean())


def exact(X, vendor, prog):
    miss = np.argwhere(np.isnan(X))
    if len(miss) > EXACT_LIMIT:
        raise ValueError("too many missing reads to list every filling")
    lo, hi, Y = np.inf, -np.inf, X.copy()
    for bits in itertools.product((0.0, 1.0), repeat=len(miss)):
        for (f, d, u), b in zip(miss, bits):
            Y[f, d, u] = b
        v = value(Y, vendor, prog)
        lo, hi = min(lo, v), max(hi, v)
    return lo, hi


def _pair_score(col, s, w):
    """The score of one pair on one unit, s the stronger: col[participant, draw]."""
    return (col[w][:, None] * (1 - col[s][None, :])).mean() - 0.5 * abs(col[s][0] - col[s][1])


def bound(X, vendor, prog):
    """Outer range, and the two fillings found. Returns (lo, hi, X_lo, X_hi)."""
    X = np.asarray(X, float)
    prog = np.asarray(prog)
    miss = np.isnan(X)
    nF = X.shape[0]
    pairs = [(a, b) for a, b in itertools.combinations(range(nF), 2) if vendor[a] != vendor[b]]
    ordered = [(s, w) for s in range(nF) for w in range(nF) if s != w and vendor[s] != vendor[w]]      # (stronger, other)
    place = {sw: i for i, sw in enumerate(ordered)}
    rec_lo, rec_hi = np.where(miss, 0.0, X).mean(axis=1), np.where(miss, 1.0, X).mean(axis=1)
    zero = analysis.H1(np.where(miss, 0.0, X), vendor, prog, "mean")        # its e is right on units with nothing missing
    holes = miss.any(axis=(0, 1))
    total = {1: 0.0, -1: 0.0}
    Y = {1: X.copy(), -1: X.copy()}
    for p in np.unique(prog):
        te, tr = prog == p, prog != p
        options = []
        for a, b in pairs:
            o = []
            if rec_hi[a, tr].sum() >= rec_lo[b, tr].sum():
                o.append(place[(a, b)])                                      # a can be the stronger, or tie
            if rec_hi[b, tr].sum() >= rec_lo[a, tr].sum():
                o.append(place[(b, a)])
            options.append(o)
        pats = np.array(list(itertools.product(*options)))                   # every settlement the recalls could allow
        clean = te & ~holes
        base = np.array([zero.e[sw][clean].sum() for sw in ordered])
        tot = {1: base[pats].sum(axis=1), -1: base[pats].sum(axis=1)}
        tables = {}
        for u in np.flatnonzero(te & holes):
            cells = np.argwhere(miss[:, :, u])
            fills = list(itertools.product((0.0, 1.0), repeat=len(cells)))
            arr, col = np.empty((len(fills), len(ordered))), X[:, :, u].copy()
            for i, bits in enumerate(fills):
                for (f, d), bb in zip(cells, bits):
                    col[f, d] = bb
                arr[i] = [_pair_score(col, s, w) for s, w in ordered]
            v = arr[:, pats].sum(axis=2)                                     # filling x settlement
            tables[u] = (cells, fills, v)
            tot[1] += v.max(axis=0)
            tot[-1] += v.min(axis=0)
        for sense in (1, -1):
            k = int(np.argmax(sense * tot[sense]))
            total[sense] += float(tot[sense][k])
            for u, (cells, fills, v) in tables.items():
                for (f, d), bb in zip(cells, fills[int(np.argmax(sense * v[:, k]))]):
                    Y[sense][f, d, u] = bb
    scale = len(pairs) * X.shape[2]
    return total[-1] / scale, total[1] / scale, Y[-1], Y[1]


def _states(X, vendor, prog):
    """For each program, how many end states _sides would lay out. Counts only: nothing of that size is built."""
    miss = np.isnan(X)
    nF = X.shape[0]
    seen = np.where(miss, 0.0, X)
    out = []
    for p in np.unique(prog):
        te = prog == p
        m = miss[:, :, te].sum(axis=(1, 2)).astype(int)
        count = seen[:, :, te].sum(axis=(1, 2))
        follow = [any(vendor[f] != vendor[g] and count[f] <= count[g] + m[g] and count[g] <= count[f] + m[f] for g in range(nF) if g != f) for f in range(nF)]
        n = 1
        for f in range(nF):
            n *= int(m[f]) + 1 if follow[f] else 1
        out.append(n)
    return out


def _sides(X, vendor, prog):
    """What exact2 needs of each of the two programs. Call _states first: this lays out a grid of that size."""
    miss = np.isnan(X)
    nF = X.shape[0]
    pairs = [(a, b) for a, b in itertools.combinations(range(nF), 2) if vendor[a] != vendor[b]]
    ordered = [(s, w) for s in range(nF) for w in range(nF) if s != w and vendor[s] != vendor[w]]
    place = {sw: i for i, sw in enumerate(ordered)}
    seen = np.where(miss, 0.0, X)
    zero = analysis.H1(seen, vendor, prog, "mean")                          # its e is right on units with nothing missing
    holes = miss.any(axis=(0, 1))
    out = []
    for p in np.unique(prog):
        te = prog == p
        m = miss[:, :, te].sum(axis=(1, 2)).astype(int)
        count = seen[:, :, te].sum(axis=(1, 2))
        # a participant whose count cannot reach or pass anyone else's need not be followed: the order is settled without it
        follow = np.array([any(vendor[f] != vendor[g] and count[f] <= count[g] + m[g] and count[g] <= count[f] + m[f]
                               for g in range(nF) if g != f) for f in range(nF)])
        m = np.where(follow, m, 0)
        grid = np.meshgrid(*[np.arange(k + 1) for k in m], indexing="ij")
        lab = np.zeros(tuple(m + 1), int)
        for i, (a, b) in enumerate(pairs):                                  # who convicted more, pair by pair, in every state
            lab += (np.sign((count[a] + grid[a]) - (count[b] + grid[b])).astype(int) + 1) * 3 ** i
        codes, inv = np.unique(lab.ravel(), return_inverse=True)
        W = np.zeros((len(codes), len(ordered)))                            # the weights these states give the OTHER program's pairs
        for r, code in enumerate(codes):
            for i, (a, b) in enumerate(pairs):
                sg = int(code) // 3 ** i % 3                                # 0 b ahead, 1 level, 2 a ahead
                W[r, place[(a, b)]], W[r, place[(b, a)]] = (0.0, 0.5, 1.0)[sg], (1.0, 0.5, 0.0)[sg]
        units = []
        for u in np.flatnonzero(te & holes):
            cells = np.argwhere(miss[:, :, u])
            fills = list(itertools.product((0.0, 1.0), repeat=len(cells)))
            arr, inc, col = np.empty((len(fills), len(ordered))), np.zeros((len(fills), nF), int), X[:, :, u].copy()
            for i, bits in enumerate(fills):
                for (f, d), bb in zip(cells, bits):
                    col[f, d] = bb
                    inc[i, f] += int(bb) * int(follow[f])
                arr[i] = [_pair_score(col, s, w) for s, w in ordered]
            units.append((int(u), cells, fills, arr, inc))
        base = np.array([zero.e[sw][te & ~holes].sum() for sw in ordered])
        out.append(dict(m=m, label=inv.reshape(-1), W=W, units=units, base=base))
    return out, len(pairs)


def _table(side, Wo, sense, keep=False):
    """Best total over this program's units for every end state and every row of weights. Wo: rows x ordered pairs."""
    shape = tuple(int(k) + 1 for k in side["m"])
    T = np.full(shape + (len(Wo),), -np.inf)
    T[(0,) * len(shape)] = 0.0
    hist = [T]
    for u, cells, fills, arr, inc in side["units"]:
        sc = sense * (arr @ Wo.T)
        new = np.full_like(T, -np.inf)
        for i in range(len(fills)):
            dst = tuple(slice(int(k), None) for k in inc[i])
            src = tuple(slice(0, s - int(k)) for s, k in zip(shape, inc[i]))
            np.maximum(new[dst], T[src] + sc[i], out=new[dst])
        T = new
        if keep:
            hist.append(T)
    return (T, hist) if keep else T + sense * (side["base"] @ Wo.T)


def _trace(side, w, sense, state, Y):
    """Write into Y a filling of this program's units that attains the best total for weights w and end state."""
    _, hist = _table(side, w[None, :], sense, keep=True)
    c = np.array(state)
    for step in range(len(side["units"]) - 1, -1, -1):
        u, cells, fills, arr, inc = side["units"][step]
        sc, cur = sense * (arr @ w), hist[step + 1][tuple(c)][0]
        for i in range(len(fills)):
            prev = c - inc[i]
            if (prev >= 0).all() and abs(hist[step][tuple(prev)][0] + sc[i] - cur) < 1e-9:
                for (f, d), bb in zip(cells, fills[i]):
                    Y[f, d, u] = bb
                c = prev
                break
        else:
            raise RuntimeError("no way back: the table is wrong")


def exact2(X, vendor, prog, limit=EXACT2_LIMIT):
    """The exact range when there are two programs, with a filling that attains each end.

    Which member of a pair is the stronger on one program's units depends on the other program's reads only
    through how many convictions each participant has there. So: for each program, the best total over its
    units for every such count it could end with and every order the other program's counts could give
    (one pass over its units with missing reads); then the best pair of end states that agree with each
    other. Returns (lo, hi, X_lo, X_hi), or None where there are not two programs or the tables would
    exceed the limit.
    """
    X = np.asarray(X, float)
    prog = np.asarray(prog)
    if len(np.unique(prog)) != 2:
        return None
    # Refuse before anything large is built (the other lab's review of fcb80a3c: the limit used to be tested after the grids
    # existed). Each table has at least as many entries as its program has end states, so a table that passes the test
    # below the grids also passes this one: no input that was answered before is refused now.
    states = _states(X, vendor, prog)
    if sum(states) > limit or max(states) * 8 * (X.shape[0] + 3) > EXACT2_BYTES:
        return None
    (s0, s1), npairs = _sides(X, vendor, prog)
    if len(s0["label"]) * len(s1["W"]) + len(s1["label"]) * len(s0["W"]) > limit:
        return None
    ends, fill = {}, {}
    for sense in (1, -1):
        F0 = _table(s0, s1["W"], sense).reshape(-1, len(s1["W"]))           # program 0: its end state x the order program 1 gives it
        F1 = _table(s1, s0["W"], sense).reshape(-1, len(s0["W"]))
        A, at0 = np.full((len(s0["W"]), len(s1["W"])), -np.inf), np.zeros((len(s0["W"]), len(s1["W"])), int)
        for j in range(len(s0["W"])):
            rows = np.flatnonzero(s0["label"] == j)
            A[j], at0[j] = F0[rows].max(axis=0), rows[F0[rows].argmax(axis=0)]
        Bm, at1 = np.full((len(s1["W"]), len(s0["W"])), -np.inf), np.zeros((len(s1["W"]), len(s0["W"])), int)
        for k in range(len(s1["W"])):
            rows = np.flatnonzero(s1["label"] == k)
            Bm[k], at1[k] = F1[rows].max(axis=0), rows[F1[rows].argmax(axis=0)]
        tot = A + Bm.T
        j, k = np.unravel_index(int(np.argmax(tot)), tot.shape)
        ends[sense] = sense * float(tot[j, k]) / (npairs * X.shape[2])
        Y = X.copy()
        _trace(s0, s1["W"][k], sense, np.unravel_index(int(at0[j, k]), tuple(int(v) + 1 for v in s0["m"])), Y)
        _trace(s1, s0["W"][j], sense, np.unravel_index(int(at1[k, j]), tuple(int(v) + 1 for v in s1["m"])), Y)
        fill[sense] = Y
    return ends[-1], ends[1], fill[-1], fill[1]


def conclusion(X, vendor, prog, rng, B):
    """The module's verdict on the reads observed, the range, and what the two fillings at its ends say."""
    lead, everything = analysis.LEVELS[0], np.ones(X.shape[2], bool)

    def verdict(Y):
        st = analysis.H1(Y, vendor, prog, "mean")
        if st.problems():
            return None, None
        L, U = analysis.unit_intervals(st, prog, rng, B, everything, (lead,))[lead]
        return int(analysis.verdict(L, U, DELTA)), float(st.scores().mean())
    vm, sm = verdict(X)
    rlo, rhi, Xlo, Xhi = bound(X, vendor, prog)
    ex = exact2(X, vendor, prog)
    lo, hi = rlo, rhi
    if ex is not None:
        lo, hi, Xlo, Xhi = ex
    (vlo, slo), (vhi, shi) = verdict(Xlo), verdict(Xhi)
    if vlo == vhi == vm and vm is not None:
        word = "held"
    elif {vlo, vhi} == {1, -1}:
        word = "opposite"
    else:
        word = "open"
    side = 1 if lo > DELTA else -1 if hi < DELTA else 0                     # is the side of the margin settled, whatever the missing reads were
    return dict(module_verdict=vm, module_value=sm, relaxed=(rlo, rhi), range=(lo, hi), exact=ex is not None, attained=(slo, shi),
                verdict_low=vlo, verdict_high=vhi, conclusion=word, side=side)


def check(seed=20270102, tables=400):
    rng = np.random.default_rng([seed, 999])
    vendor = [0, 1, 2, 3]
    c = dict(tables=tables, outer_holds_exact=0, inner_inside_exact=0, all_three_agree=0, two_program_equals_every_filling=0,
             two_program_fillings_attain=0)
    worst = 0.0
    for t in range(tables):
        n = int(rng.choice((6, 8, 12)))
        prog = np.arange(n) % 2
        rate = rng.random(4) * 0.8 + 0.1
        X = (rng.random((4, 2, n)) < rate[:, None, None]).astype(float)
        k = int(rng.integers(1, 9))
        idx = rng.choice(4 * 2 * n, size=k, replace=False)
        X.reshape(-1)[idx] = np.nan
        elo, ehi = exact(X, vendor, prog)
        lo, hi, Xlo, Xhi = bound(X, vendor, prog)
        ilo, ihi = value(Xlo, vendor, prog), value(Xhi, vendor, prog)
        c["outer_holds_exact"] += bool(lo <= elo + 1e-12 and hi >= ehi - 1e-12)
        c["inner_inside_exact"] += bool(ilo >= elo - 1e-12 and ihi <= ehi + 1e-12)
        c["all_three_agree"] += bool(abs(lo - elo) < 1e-12 and abs(hi - ehi) < 1e-12 and abs(ilo - elo) < 1e-12 and abs(ihi - ehi) < 1e-12)
        worst = max(worst, elo - lo, hi - ehi)
        tlo, thi, Ylo, Yhi = exact2(X, vendor, prog)
        c["two_program_equals_every_filling"] += bool(abs(tlo - elo) < 1e-9 and abs(thi - ehi) < 1e-9)
        c["two_program_fillings_attain"] += bool(abs(value(Ylo, vendor, prog) - tlo) < 1e-9 and abs(value(Yhi, vendor, prog) - thi) < 1e-9
                                                 and not np.isnan(Ylo).any() and not np.isnan(Yhi).any())
    c["largest_overstatement_of_the_relaxation"] = round(float(worst), 6)
    return c


def sample(rng, sc, mech, rate):
    X, prog, _ = old.gen(rng, N, F, ou.P, ou.K, sc)
    if mech == "unit":
        gone = rng.random((F, N)) < rate
    else:                                                # on its misses
        gone = (X.sum(axis=1) == 0) & (rng.random((F, N)) < rate)
    return X, prog, np.broadcast_to(gone[:, None, :], X.shape)


def world(job):
    w, key, base, mech, rate, none, reps, B, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    c = dict(samples=reps, undefined=0, claims=0, refuted=0, supported=0, wrong_about_nothing_missing=0, held=0, opposite=0, open=0,
             refuted_held=0, wrong_held=0, complete_inside_relaxed=0, complete_inside_range=0, two_program_method_used=0,
             fillings_attain_range=0, relaxed_contains_range=0, side_settled=0, claims_side_settled=0, wrong_side_settled=0)
    width, wide, reads, cells = [], [], 0.0, 0.0
    for _ in range(reps):
        X, prog, gone = sample(rng, dict(old.BASE[base]), mech, rate)
        reads += gone.mean()
        cells += gone.sum()
        Xo = np.where(gone, np.nan, X)
        r = conclusion(Xo, vendor, prog, rng, B)
        full = value(X, vendor, prog)
        (lo, hi), (rlo, rhi) = r["range"], r["relaxed"]
        c["complete_inside_relaxed"] += bool(rlo - 1e-12 <= full <= rhi + 1e-12)
        c["complete_inside_range"] += bool(lo - 1e-9 <= full <= hi + 1e-9)
        c["two_program_method_used"] += bool(r["exact"])
        c["fillings_attain_range"] += bool(r["exact"] and abs(r["attained"][0] - lo) < 1e-9 and abs(r["attained"][1] - hi) < 1e-9)
        c["relaxed_contains_range"] += bool(rlo <= lo + 1e-9 and rhi >= hi - 1e-9)
        c["side_settled"] += r["side"] != 0
        width.append(hi - lo)
        wide.append(rhi - rlo)
        v = r["module_verdict"]
        if v is None:
            c["undefined"] += 1
            continue
        c[r["conclusion"]] += 1
        if v != 0:
            wrong = bool((v == 1 and none < DELTA) or (v == -1 and none > DELTA))
            c["claims"] += 1
            c["refuted"] += v == -1
            c["supported"] += v == 1
            c["refuted_held"] += bool(v == -1 and r["conclusion"] == "held")
            c["wrong_about_nothing_missing"] += wrong
            c["wrong_held"] += bool(wrong and r["conclusion"] == "held")
            c["claims_side_settled"] += bool(r["side"] == v)
            c["wrong_side_settled"] += bool(wrong and r["side"] == v)
    return w, key, dict(base=base, kind=mech, rate=rate, value_with_nothing_missing=none, share_of_reads_missing=round(reads / reps, 5),
                        mean_reads_missing=round(cells / reps, 2), mean_width=round(float(np.mean(width)), 5),
                        mean_width_relaxed=round(float(np.mean(wide)), 5), **{k: int(v) for k, v in c.items()})


def run(a):
    reps = int(a[0]) if a else 500
    B = int(a[1]) if len(a) > 1 else 1000
    seed = int(a[2]) if len(a) > 2 else 20270102
    jobs = int(a[3]) if len(a) > 3 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    V = json.load(open(os.path.join(here, "target_check_F4.json")))["value_with_no_loss"]
    bases = ("null, re-run noise only", "pure rank, nested", "25% family-specific")
    todo = [(f"{b} | unit | {r}", b, "unit", r) for b in bases for r in (0.005, 0.02, 0.05)]
    todo += [(f"{b} | on its misses | {r}", b, "misses", r) for b in bases for r in (0.10, 0.30)]
    todo = [(w, k, b, m, r, V[b], reps, B, seed) for w, (k, b, m, r) in enumerate(todo)]
    chk = check(seed)
    print("check:", json.dumps(chk), flush=True)
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(world, todo)):
            out[key] = row
            print(f"{key:44s} missing {row['share_of_reads_missing']:.4f} width {row['mean_width']:.4f} (relaxed {row['mean_width_relaxed']:.4f})"
                  f" | claims {row['claims']:4d} held {row['held']:4d} opposite {row['opposite']:3d} open {row['open']:4d}"
                  f" | wrong {row['wrong_about_nothing_missing']:3d} (held {row['wrong_held']}) | side settled {row['side_settled']:4d}"
                  f" | two-program {row['two_program_method_used']} attain {row['fillings_attain_range']} inside {row['complete_inside_range']}", flush=True)
    wr = lambda b, r: out[f"{b} | unit | {r}"]["mean_width_relaxed"]
    wd = lambda b, r: out[f"{b} | unit | {r}"]["mean_width"]
    null, mid = bases[0], bases[2]
    m30 = [out[f"{b} | on its misses | 0.3"] for b in bases]
    wrong30, held30 = sum(r["wrong_about_nothing_missing"] for r in m30), sum(r["wrong_held"] for r in m30)
    n3 = lambda f: bool(all(f(b, 0.02) >= 0.03 and f(b, 0.005) <= 0.02 and f(b, 0.05) >= 2 * f(b, 0.02) for b in bases))
    expected = {
        "N1 S check: outer holds the exact range and inner lies inside it, on every small table": bool(chk["outer_holds_exact"] == chk["tables"] == chk["inner_inside_exact"]),
        "N2 P check: outer, inner and exact agree on at least 90% of small tables [known to fail before the freeze]": bool(chk["all_three_agree"] >= 0.9 * chk["tables"]),
        "N3 P unit by unit: mean width at least 0.03 at 0.02, at most 0.02 at 0.005, and at 0.05 at least twice that at 0.02, on every base (the relaxation's range, as written) [expected to fail before the freeze]": n3(wr),
        "N3 the same on the exact range": n3(wd),
        "N4 P no complementarity, 0.05: fewer than half of the module's refutations are held":
            bool(out[f"{null} | unit | 0.05"]["refuted_held"] < 0.5 * out[f"{null} | unit | 0.05"]["refuted"]),
        "N5 P no complementarity, 0.005: at least 80% of the module's refutations are held":
            bool(out[f"{null} | unit | 0.005"]["refuted_held"] >= 0.8 * out[f"{null} | unit | 0.005"]["refuted"]),
        "N6 S the complete table's statistic lies inside the relaxation's range in every sample": bool(all(r["complete_inside_relaxed"] == reps for r in out.values())),
        "N7 P on its misses, 0.30: wrong in more than 5% of samples on some base, and at most 10% of those wrong claims are held":
            bool(max(r["wrong_about_nothing_missing"] for r in m30) > 0.05 * reps and held30 <= 0.1 * wrong30),
        "X1 S check: the two-program method equals the every-filling range on every small table, and its fillings attain it":
            bool(chk["two_program_equals_every_filling"] == chk["tables"] == chk["two_program_fillings_attain"]),
        "X2 S run: wherever the two-program method is used its fillings attain its range, the relaxation contains it, and the complete table lies inside it":
            bool(all(r["fillings_attain_range"] == r["two_program_method_used"] and r["relaxed_contains_range"] == reps
                     and r["complete_inside_range"] == reps for r in out.values())),
        "X3 P unit by unit at 0.02: the side of the margin is settled in at least 80% of samples with no complementarity and in fewer than 20% on the 25% base":
            bool(out[f"{null} | unit | 0.02"]["side_settled"] >= 0.8 * reps and out[f"{mid} | unit | 0.02"]["side_settled"] < 0.2 * reps),
        "X4 P unit by unit at 0.005, no complementarity: the side is settled in at least 95% of samples":
            bool(out[f"{null} | unit | 0.005"]["side_settled"] >= 0.95 * reps),
        "X5 P the two-program method is used in at least 95% of samples of every world": bool(all(r["two_program_method_used"] >= 0.95 * reps for r in out.values())),
    }
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, n=N, delta=DELTA, reps=reps, B=B, seed=seed, check=chk, expectations_written_before_the_run=expected, results=out),
              open(os.path.join(here, "envelope_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "check":
        print(json.dumps(check(), indent=1))
    else:
        sys.exit(__doc__)
