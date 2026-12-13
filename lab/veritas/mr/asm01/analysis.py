"""ASM-01: the decision procedure of sections 9.1 and 9.2, as one module.

DRAFT. Not frozen, not registered, and never run on a real read. No
benchmark, unit or reader exists. It was written so that the procedure the
design describes and the procedure the synthetic checks run are the same
code; rule_sim3.py runs the checks of section 9.3 on this module.

What it contains, by the section that declares it
  9.1  the score of H1; the verdict against delta (supported, refuted,
       unresolved); the sign line; both levels (5% and a nominal 2.5% in
       each tail) and the label that goes with them; the headline rule.
  9.2  resampling of units within program and within core or extension,
       with every choice made from data re-derived inside each resample;
       the percentile interval; the exact interval for a score declared
       two-valued; the bound for nearly constant scores, with its switch at
       five units; the pack checks (each pack left out in turn, and packs
       resampled within program where there are at least eight).

Units a participant did not read (9.1, agreed by both labs 2026-12-13).
A draw that does not exist is nan. A participant has read a unit when both
of its draws exist; a unit it has not read is missing for it and is never
scored as "not convicted". A unit's score is the mean over the pairs whose
two members both read it, the stronger member of a pair being chosen on the
units of the other programs that both read; every unit has the same weight.
Where that leaves something undefined the module says "unresolved" and why,
and does not choose another way:
  - on the reads as they are (a unit no pair read; a pair with no common
    unit in the other programs): no interval is computed;
  - with a pack left out: that pack is named and its verdict counts as
    unresolved;
  - inside a resample: the resample is counted at the worst value for each
    end of the interval (the lowest possible score for the lower end, the
    highest for the upper), and the number of such resamples is reported.
A pack must lie inside one program and inside one half.

What it does not contain, and refuses rather than guesses
  - Fewer than two programs: "the other programs" would be empty.
  - The secondary description over all ordered pairs (9.1, last line).
  - Anything at the first or third level of section 9.2. Every interval
    here is at the second level and carries that level's conditions.

"Two-valued" is a property of how a score is defined (an indicator, for
example), declared by the caller. It is not inferred from a sample that
happens to show two values.

Ties. Section 9.1 names "the member with the higher recall on the other
programs" and does not say what happens when the two recalls are equal,
which analysis_cases.py finds in one comparison in twenty-one to one in
eleven outside the pure-rank world.
The caller must therefore say: ties="mean" scores a tied pair as the mean
of the two ways round, so that the order in which participants are listed
cannot matter; ties="first" gives the tie to the member listed first, which
is what rule_sim2.py did without saying so. Both labs adopted "mean" on
2026-12-13; "first" is kept only to reproduce earlier outputs. The two
recalls are sums of halves over the same units, so the comparison is exact.

Registered shares (an option; proposed by the other lab 2026-12-13, not the
default, so that every earlier output can still be made by this file).
pack_weights() repeats the units of each pack drawn, and boot() divides by
the number of units the resample holds. Where packs differ in size, a
stratum's share of the resample then moves from one resample to the next,
though the sample fixes it. With strata given, boot() rescales each row so
that every stratum carries the number of units it has in the sample, in the
statistic and in the choice of the stronger member alike. The two recalls
are then sums of fractions, and they are compared exactly, in whole numbers,
after multiplying through by the resampled sizes of the strata involved.
"""
import itertools
import math

import numpy as np

LEVELS = (0.05, 0.025)        # error allowed to each tail: the level, and the sensitivity check
SWITCH = 5                    # fewer than this many units off the commonest score: the bound applies
MIN_PACKS_TO_RESAMPLE = 8


# ---------- exact pieces ----------
def binom_cdf(m, n, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(m + 1))


def cp_upper(m, n, alpha):
    """Largest p with P(Bin(n, p) <= m) >= alpha."""
    if m >= n:
        return 1.0
    a, b = m / n, 1.0
    for _ in range(60):
        mid = (a + b) / 2
        if binom_cdf(m, n, mid) > alpha:
            a = mid
        else:
            b = mid
    return b


def exact_share_interval(k, n, alpha, a=0.0, b=1.0):
    """k of n units score b and the rest score a, with a < b. Each end at alpha."""
    return a + (b - a) * (1.0 - cp_upper(n - k, n, alpha)), a + (b - a) * cp_upper(k, n, alpha)


def nearly_constant(d, L, U, alpha, lo, hi):
    """Each end is the more cautious of the percentile and the bound, where
    fewer than SWITCH units differ from the commonest score."""
    vals, counts = np.unique(np.round(d, 9), return_counts=True)
    c = vals[np.argmax(counts)]
    m = d.size - counts.max()
    if m >= SWITCH:
        return L, U
    q = cp_upper(m, d.size, alpha)
    return min(L, c - (c - lo) * q), max(U, c + (hi - c) * q)


def verdict(L, U, delta):
    return 1 if L > delta else (-1 if U < delta else 0)


def sign(L, U):
    return 1 if L > 0 else (-1 if U < 0 else 0)


VERDICT = {1: "supported", -1: "refuted", 0: "unresolved"}
HALF = {0: "core", 1: "extension"}
SIGN = {1: "above the floor", -1: "below the floor", 0: "sign unresolved"}


# ---------- statistics ----------
class H1:
    """Section 9.1. X[participant, draw, unit] is 1 where that draw convicted
    that unit, 0 where it did not, and nan where the draw does not exist; two
    draws. A participant has read a unit when both draws exist.

    For a pair from different vendors, s is the member with the higher recall
    on the units of the other programs that both members read, and w the
    other. On a unit both read, the pair's score is the share of draw pairs in
    which w convicts and s does not, less half the indicator that s's two
    draws differ. A unit's score is the mean over the pairs that both read it;
    the statistic is the plain mean of the unit scores. Where every
    participant read every unit that is the mean over pairs and units.
    ties: see the note at the top of this file."""
    lo, hi = -0.5, 1.0
    two_valued = None

    def __init__(self, X, vendor, prog, ties):
        if ties not in ("mean", "first"):
            raise ValueError("ties must be 'mean' or 'first'")
        self.ties = ties
        X = np.asarray(X, dtype=float)
        if X.ndim != 3 or X.shape[1] != 2:
            raise ValueError("X must be participants x two draws x units")
        there = ~np.isnan(X)
        if not np.isin(X[there], (0.0, 1.0)).all():
            raise ValueError("a draw is 0, 1 or missing (nan)")
        self.read = there.all(axis=1)                      # participant x unit: both draws exist
        self.one_draw_only = there.any(axis=1) & ~self.read
        X = np.where(self.read[:, None, :], X, 0.0)        # a placeholder; every use below is masked
        self.prog = np.asarray(prog)
        self.programs = list(np.unique(self.prog))
        if len(self.programs) < 2:
            raise ValueError("H1 needs at least two programs")
        F, n = X.shape[0], X.shape[2]
        self.pairs = [(a, b) for a, b in itertools.combinations(range(F), 2) if vendor[a] != vendor[b]]
        if not self.pairs:
            raise ValueError("no pair of participants from different vendors")
        self.common = {k: self.read[k[0]] & self.read[k[1]] for k in self.pairs}
        self.eligible = np.sum([self.common[k] for k in self.pairs], axis=0)       # pairs behind each unit
        share = np.divide(float(len(self.pairs)), self.eligible, out=np.zeros(n), where=self.eligible > 0)
        # q is exactly 1 where every pair read the unit, so the arithmetic below is then the mean over pairs
        self.q = {k: self.common[k] * share for k in self.pairs}
        self.partial = not bool(self.read.all())
        if self.partial and ties != "mean":
            raise ValueError("with unread units only ties='mean' is defined; 'first' reproduces earlier outputs")
        self.rec = X.mean(axis=1)
        self.e = {}
        for s in range(F):
            floor = 0.5 * np.abs(X[s, 0] - X[s, 1])
            for w in range(F):
                if w != s:
                    self.e[(s, w)] = (X[w][:, None, :] * (1 - X[s][None, :, :])).mean(axis=(0, 1)) - floor

    def problems(self, keep=None):
        """Why the statistic is undefined on the kept units. Empty if it is defined."""
        keep = np.ones(self.prog.size, bool) if keep is None else keep
        out = []
        none = keep & (self.eligible == 0)
        if none.any():
            out.append(f"{int(none.sum())} unit(s) that no pair from different vendors read")
        for a, b in self.pairs:
            cm = self.common[(a, b)] & keep
            for p in self.programs:
                te = self.prog == p
                if (cm & te).any() and not (cm & ~te).any():
                    out.append(f"participants {a} and {b} both read units of program {p} "
                               f"and no unit of any other program")
        return out

    def scores_of_pair(self, pair, keep=None):
        """One pair's score on each unit, meaningful where both read it. For
        description and for checks; scores() does not call it."""
        a, b = pair
        keep = np.ones(self.prog.size, bool) if keep is None else keep
        d = np.full(self.prog.size, np.nan)
        for p in self.programs:
            te = self.prog == p
            tr = ~te & keep & self.common[pair]
            if not tr.any():
                continue
            ra, rb = self.rec[a, tr].sum(), self.rec[b, tr].sum()
            d[te] = (self.e[(a, b)][te] + self.e[(b, a)][te]) / 2 if ra == rb else self.e[(a, b) if ra > rb else (b, a)][te]
        return d

    def scores(self, keep=None):
        """Unit scores, with the stronger member chosen on the kept units.
        nan where a score is undefined (see problems)."""
        n = self.prog.size
        keep = np.ones(n, bool) if keep is None else keep
        d = np.zeros(n)
        undefined = self.eligible == 0
        for a, b in self.pairs:
            cm, q = self.common[(a, b)], self.q[(a, b)]
            for p in self.programs:
                te = self.prog == p
                tr = ~te & keep & cm
                if not tr.any():
                    undefined = undefined | (te & cm)
                    continue
                ra, rb = self.rec[a, tr].sum(), self.rec[b, tr].sum()      # sums of halves: exact
                if ra == rb and self.ties == "mean":
                    d[te] += (self.e[(a, b)][te] + self.e[(b, a)][te]) / 2 * q[te]
                else:
                    s, w = (a, b) if ra >= rb else (b, a)
                    d[te] += self.e[(s, w)][te] * q[te]
        d = d / len(self.pairs)
        if undefined.any():
            d[undefined] = np.nan
        return d

    def boot(self, W, part=None, strata=None):
        """The statistic under each row of weights, the choice re-derived in
        each row from every unit the row holds. part: give the mean over these
        units only (the choice still uses them all). nan marks a row in which
        the statistic is undefined. strata: registered shares, see
        boot_registered()."""
        if strata is not None:
            return self.boot_registered(W, np.asarray(strata), part)
        inp = {p: self.prog == p for p in self.programs}
        Wp = {p: W[:, m] for p, m in inp.items()}                 # every unit of the program: the choice
        if part is None:
            part = np.ones(self.prog.size, bool)
            sel, Ws = inp, Wp                                     # the units scored
        else:
            sel = {p: m & part for p, m in inp.items()}
            Ws = {p: W[:, m] for p, m in sel.items()}
        sums = {}
        tot = np.zeros(W.shape[0])
        bad = W[:, part & (self.eligible == 0)].sum(axis=1) > 0
        for a, b in self.pairs:
            cm, q = self.common[(a, b)], self.q[(a, b)]
            key = cm.tobytes()
            if key not in sums:                # pairs that read the same units share these sums
                full = bool(cm.all())
                R = {p: (Wp[p] if full else Wp[p] * cm[inp[p]]) @ self.rec[:, inp[p]].T for p in self.programs}
                N = {p: Wp[p] @ cm[inp[p]].astype(float) for p in self.programs}       # weight on common units
                S = {p: Ws[p] @ cm[sel[p]].astype(float) for p in self.programs}       # and on those scored
                sums[key] = (R, sum(R.values()), N, sum(N.values()), S)
            R, Rall, N, Nall, S = sums[key]
            for p in self.programs:
                train = Rall - R[p]
                m = sel[p]
                ab, ba = Ws[p] @ (self.e[(a, b)][m] * q[m]), Ws[p] @ (self.e[(b, a)][m] * q[m])
                bad |= (S[p] > 0) & (Nall - N[p] == 0)
                if self.ties == "mean":
                    tot += np.where(train[:, a] > train[:, b], ab, np.where(train[:, a] == train[:, b], (ab + ba) / 2, ba))
                else:
                    tot += np.where(train[:, a] >= train[:, b], ab, ba)
        est = tot / len(self.pairs) / W[:, part].sum(axis=1)
        if bad.any():
            est[bad] = np.nan
        return est

    def boot_registered(self, W, strata, part=None):
        """boot() with registered shares. W holds whole counts: how many times
        each unit is in the resample. In every row the weights of a stratum
        are rescaled so that the stratum carries the number of units it has
        in the sample. The statistic is then the stratum means combined with
        the shares the sample fixed, and the stronger member is chosen on
        recalls weighted the same way. A stratum lies inside one program.

        The comparison of two recalls is exact. With r_h the count-weighted
        recall of a member on the common units of stratum h, N_h the units of
        h in the sample and n_h the units of h in the resample, the weighted
        recall is the sum over h of N_h r_h / n_h. Multiplied by the product
        of the n_h of every stratum outside the program scored, and by two,
        that is a whole number for each member, and the two are compared as
        whole numbers.

        Bound on that claim (the other lab, 2026-12-13). The counts enter as
        floating point and are cast to 64-bit integers before the products
        are formed. The comparison is exact where every count of W, every
        row's count in a stratum, and twice every weighted sum of recalls is
        a whole number below 2**53. Python's own integers then protect the
        products, which is where the size grows. Counts beyond 2**53 are
        not supported and are not checked for."""
        W = np.asarray(W, dtype=float)
        if (W < 0).any() or not np.array_equal(W, np.round(W)):
            raise ValueError("registered shares need whole counts")
        if self.ties != "mean":
            raise ValueError("registered shares are defined with ties='mean' only")
        n = self.prog.size
        part = np.ones(n, bool) if part is None else part
        hs = list(np.unique(strata))
        mask = {h: strata == h for h in hs}
        for h in hs:
            if np.unique(self.prog[mask[h]]).size != 1:
                raise ValueError("a stratum spans two programs")
        where = {h: self.prog[mask[h]][0] for h in hs}
        size = {h: int(mask[h].sum()) for h in hs}
        got = {h: W[:, mask[h]].sum(axis=1) for h in hs}
        if any((got[h] == 0).any() for h in hs):
            raise ValueError("a row holds no unit of a stratum, which cannot then carry its share")
        Ws = W.copy()
        for h in hs:
            Ws[:, mask[h]] *= (size[h] / got[h])[:, None]
        outside = {p: [h for h in hs if where[h] != p] for p in self.programs}
        sel = {p: (self.prog == p) & part for p in self.programs}
        sums = {}
        tot = np.zeros(W.shape[0])
        bad = W[:, part & (self.eligible == 0)].sum(axis=1) > 0
        for a, b in self.pairs:
            cm, q = self.common[(a, b)], self.q[(a, b)]
            key = cm.tobytes()
            if key not in sums:
                R2 = {h: np.rint(2 * ((W[:, mask[h]] * cm[mask[h]]) @ self.rec[:, mask[h]].T)) for h in hs}
                N = {h: W[:, mask[h]] @ cm[mask[h]].astype(float) for h in hs}
                S = {p: W[:, sel[p]] @ cm[sel[p]].astype(float) for p in self.programs}
                num = {}
                for p in self.programs:
                    # the largest whole number that can arise, in Python's own integers
                    top = sum(size[h] * int(R2[h].max()) * math.prod(int(got[g].max()) for g in outside[p] if g != h)
                              for h in outside[p])
                    kind = np.int64 if top < WHOLE_LIMIT else object
                    acc = np.zeros(R2[hs[0]].shape, dtype=kind)
                    for h in outside[p]:
                        mult = np.full(W.shape[0], size[h], dtype=kind)
                        for g in outside[p]:
                            if g != h:
                                mult = mult * got[g].astype(np.int64).astype(kind)
                        acc = acc + mult[:, None] * R2[h].astype(np.int64).astype(kind)
                    num[p] = acc
                sums[key] = (num, N, S)
            num, N, S = sums[key]
            for p in self.programs:
                m = sel[p]
                ab, ba = Ws[:, m] @ (self.e[(a, b)][m] * q[m]), Ws[:, m] @ (self.e[(b, a)][m] * q[m])
                bad |= (S[p] > 0) & (sum(N[h] for h in outside[p]) == 0)
                more, same = (num[p][:, a] > num[p][:, b]).astype(bool), (num[p][:, a] == num[p][:, b]).astype(bool)
                tot += np.where(more, ab, np.where(same, (ab + ba) / 2, ba))
        est = tot / len(self.pairs) / Ws[:, part].sum(axis=1)
        if bad.any():
            est[bad] = np.nan
        return est

    def coverage(self, half):
        """Who read what, for the report: per participant the units read in
        each half; per half its share of the units, which is its weight in the
        pooled figure, and the fewest and the most pairs behind one unit."""
        half = np.asarray(half)
        hs = list(np.unique(half))
        return dict(
            partial=self.partial,
            participants=[{HALF.get(h, str(h)): [int(self.read[f, half == h].sum()), int((half == h).sum())] for h in hs}
                          for f in range(self.read.shape[0])],
            units_with_one_draw_only=int(self.one_draw_only.sum()),
            halves={HALF.get(h, str(h)): dict(units=int((half == h).sum()), weight=float((half == h).mean()),
                                              fewest_pairs=int(self.eligible[half == h].min()),
                                              most_pairs=int(self.eligible[half == h].max())) for h in hs},
            pairs_in_all=len(self.pairs))


class Fixed:
    """A score that is a fixed property of the unit and involves no choice
    made from data: one capability's conviction, a team's conviction."""

    def __init__(self, y, lo, hi, two_valued=None):
        self.y = np.asarray(y, dtype=float)
        self.lo, self.hi, self.two_valued = lo, hi, two_valued
        if two_valued is not None:
            a, b = two_valued
            if not (a < b and np.isin(self.y, (a, b)).all()):
                raise ValueError("a score declared two-valued shows another value")

    def scores(self, keep=None):
        return self.y

    def boot(self, W, part=None, strata=None):
        if strata is not None:
            W = registered(W, np.asarray(strata))
        if part is None:
            return (W @ self.y) / W.sum(axis=1)
        return (W[:, part] @ self.y[part]) / W[:, part].sum(axis=1)


# ---------- resampling ----------
def unit_weights(rng, strata, B, keep):
    W = np.zeros((B, strata.size))
    for s in np.unique(strata[keep]):
        idx = np.where((strata == s) & keep)[0]
        W[:, idx] = rng.multinomial(idx.size, np.full(idx.size, 1 / idx.size), size=B)
    return W


# boot_registered() keeps its whole numbers in 64-bit integers while the largest
# that can arise stays below this, and in Python's own integers, which have no
# limit, from there on.
WHOLE_LIMIT = 2 ** 62


def pack_strata(prog, half=None):
    """The strata whole packs are resampled within: the programs, or program
    and half."""
    prog = np.asarray(prog)
    if half is None:
        return prog
    _, s = np.unique(np.stack([prog, half]), axis=1, return_inverse=True)
    return np.asarray(s).ravel()


def registered(W, strata):
    """Rows of counts rescaled so that each stratum carries, in every row,
    the number of units it has in the sample."""
    W = np.array(W, dtype=float)
    for h in np.unique(strata):
        m = strata == h
        got = W[:, m].sum(axis=1, keepdims=True)
        if (got == 0).any():
            raise ValueError("a row holds no unit of a stratum, which cannot then carry its share")
        W[:, m] *= m.sum() / got
    return W


def pack_weights(rng, prog, pack, B, half=None):
    """Whole packs resampled within program (9.2). half: resample within
    program and half instead; a candidate that section 9.2 does not adopt.
    The result holds whole counts: how many times each unit was drawn."""
    W = np.zeros((B, prog.size))
    prog = pack_strata(prog, half)
    for p in np.unique(prog):
        ids = np.unique(pack[prog == p])
        cnt = rng.multinomial(ids.size, np.full(ids.size, 1 / ids.size), size=B)
        for j, g in enumerate(ids):
            W[:, pack == g] = cnt[:, [j]]
    return W


NO_COMMON_UNIT = "a pair with units to score in one program and no unit in common in any other"


def ends(est, al, lo, hi):
    """Percentile ends. A resample in which the statistic is undefined (nan)
    is counted at the worst value for each end: lo for the lower end, hi for
    the upper. Every resample is kept with its weight; none is dropped or
    drawn again. The result is an envelope: no way of filling in the
    undefined resamples with scores between lo and hi gives a lower end
    below this one or an upper end above it. It is not a statement about how
    often the interval covers the truth."""
    bad = np.isnan(est)
    if not bad.any():
        return float(np.quantile(est, al)), float(np.quantile(est, 1 - al))
    return float(np.quantile(np.where(bad, lo, est), al)), float(np.quantile(np.where(bad, hi, est), 1 - al))


def unit_intervals(stat, strata, rng, B, keep, levels, more=None):
    """The interval of 9.2 at each level, for the units kept. more: a dict
    that receives the weights drawn and the number of undefined resamples."""
    d = stat.scores(keep)[keep]
    if stat.two_valued is not None:
        a, b = stat.two_valued
        k = int(np.isclose(d, b).sum())
        return {al: exact_share_interval(k, d.size, al, a, b) for al in levels}
    W = unit_weights(rng, strata, B, keep)
    est = stat.boot(W)
    if more is not None:
        more.update(W=W, undefined=int(np.isnan(est).sum()))
    return {al: nearly_constant(d, *ends(est, al, stat.lo, stat.hi), al, stat.lo, stat.hi) for al in levels}


def by_half(stat, half, W, level):
    """Each half beside the pooled figure: the mean of its unit scores, and an
    interval at the lead level from the same resamples. Descriptive: no
    verdict is attached to a half."""
    d = stat.scores()
    out = {}
    for h in np.unique(half):
        m = half == h
        if stat.two_valued is not None:
            a, b = stat.two_valued
            iv = exact_share_interval(int(np.isclose(d[m], b).sum()), int(m.sum()), level, a, b)
        else:
            iv = nearly_constant(d[m], *ends(stat.boot(W, part=m), level, stat.lo, stat.hi), level, stat.lo, stat.hi)
        out[HALF.get(h, str(h))] = dict(estimate=float(d[m].mean()), interval=iv, units=int(m.sum()),
                                        weight=float(m.mean()))
    return out


# ---------- the procedure ----------
def decide(stat, prog, half, pack, rng, delta, B=10000, B_pack=None, B_left_out=None, also_packs_within_half=False,
           registered_shares=False):
    """One contrast, start to finish. prog, half and pack label the units:
    program, core or extension, and the call a unit was read in. A pack lies
    inside one program and inside one half. also_packs_within_half: after
    everything else, resample packs within program and half as well and say
    what the headline would then be. A candidate for comparison; it changes
    nothing in the result proper. registered_shares: say also what the same
    resamples of packs give when each stratum keeps its registered share
    (see boot_registered). It draws nothing new and changes nothing else."""
    prog, half, pack = np.asarray(prog), np.asarray(half), np.asarray(pack)
    n = prog.size
    B_pack = B if B_pack is None else B_pack
    B_left_out = B if B_left_out is None else B_left_out
    for g in np.unique(pack):
        if np.unique(prog[pack == g]).size != 1:
            raise ValueError("a pack spans two programs")
        if np.unique(half[pack == g]).size != 1:
            raise ValueError("a pack spans core and extension")
    _, strata = np.unique(np.stack([prog, half]), axis=1, return_inverse=True)
    strata = np.asarray(strata).ravel()
    everything = np.ones(n, bool)
    lead, check = LEVELS
    packs = [g for g in np.unique(pack)]
    cover = stat.coverage(half) if hasattr(stat, "coverage") else None
    problems = stat.problems if hasattr(stat, "problems") else (lambda keep=None: [])

    why = problems()
    if why:
        # Undefined on the reads as they are. Nothing is dropped and nothing is chosen another way.
        return dict(
            estimate=None, units=int(n), packs=len(packs), interval=None,
            unit_verdict={al: 0 for al in LEVELS}, unit_sign={al: 0 for al in LEVELS}, label="unresolved",
            packs_left_out_that_change_the_verdict=[], packs_left_out_that_change_the_sign=[],
            packs_left_out_that_leave_it_undefined=[], why_undefined_without={},
            pack_resampled_interval=None, pack_resampled_verdict=None, pack_resampled_sign=None,
            headline=0, headline_sign=0, exact_interval_used=False,
            undefined=why, undefined_resamples=0, pack_resamples_undefined=0, resamples=int(B),
            pack_resamples=int(B_pack), by_half=None, coverage=cover, candidate_packs_resampled_within_half=None,
            with_registered_shares=None)

    more = {}
    iv = unit_intervals(stat, strata, rng, B, everything, LEVELS, more)
    v = {al: verdict(*iv[al], delta) for al in LEVELS}
    sg = {al: sign(*iv[al]) for al in LEVELS}
    if v[lead] == 0:
        label = "unresolved"
    elif v[check] == v[lead]:
        label = "survives the nominal-2.5% sensitivity"
    else:
        label = "at 5% only"

    disagree, sign_disagree, undefined_without, why_without = [], [], [], {}
    for g in packs:
        keep = pack != g
        why_g = problems(keep)
        if why_g:
            # Undefined without this pack: neither the verdict nor the sign survives it, and the reason is kept.
            undefined_without.append(g)
            why_without[g] = why_g
            vg, sgn = 0, 0
        else:
            L, U = unit_intervals(stat, strata, rng, B_left_out, keep, (lead,))[lead]
            vg, sgn = verdict(L, U, delta), sign(L, U)
        if vg != v[lead]:
            disagree.append(g)
        if sgn != sg[lead]:
            sign_disagree.append(g)
    pack_iv = pack_v = pack_s = None
    pack_undefined = 0
    Wp = Wc = None
    if len(packs) >= MIN_PACKS_TO_RESAMPLE:
        Wp = pack_weights(rng, prog, pack, B_pack)
        est = stat.boot(Wp)
        pack_undefined = int(np.isnan(est).sum())
        pack_iv = ends(est, lead, stat.lo, stat.hi)
        pack_v, pack_s = verdict(*pack_iv, delta), sign(*pack_iv)
    packs_agree = not disagree and (pack_v is None or pack_v == v[lead])
    signs_agree = not sign_disagree and (pack_s is None or pack_s == sg[lead])

    halves = None
    if np.unique(half).size > 1:
        W = more["W"] if "W" in more else None
        halves = by_half(stat, half, W, lead)

    candidate = None
    if also_packs_within_half and len(packs) >= MIN_PACKS_TO_RESAMPLE:
        Wc = pack_weights(rng, prog, pack, B_pack, half)
        est = stat.boot(Wc)
        c_iv = ends(est, lead, stat.lo, stat.hi)
        c_v, c_s = verdict(*c_iv, delta), sign(*c_iv)
        candidate = dict(interval=c_iv, verdict=c_v, sign=c_s, undefined=int(np.isnan(est).sum()),
                         headline=v[lead] if not disagree and c_v == v[lead] else 0,
                         headline_sign=sg[lead] if not sign_disagree and c_s == sg[lead] else 0)

    reg = None
    if registered_shares and Wp is not None:
        reg = {}
        for name, Wx, st in (("packs_within_program", Wp, pack_strata(prog)),
                             ("packs_within_program_and_half", Wc, pack_strata(prog, half))):
            if Wx is None:
                continue
            est = stat.boot(Wx, strata=st)
            r_iv = ends(est, lead, stat.lo, stat.hi)
            r_v, r_s = verdict(*r_iv, delta), sign(*r_iv)
            reg[name] = dict(interval=r_iv, verdict=r_v, sign=r_s, undefined=int(np.isnan(est).sum()),
                             headline=v[lead] if not disagree and r_v == v[lead] else 0,
                             headline_sign=sg[lead] if not sign_disagree and r_s == sg[lead] else 0)

    return dict(
        estimate=float(stat.scores()[everything].mean()), units=int(n), packs=len(packs),
        interval={al: iv[al] for al in LEVELS},
        unit_verdict={al: v[al] for al in LEVELS}, unit_sign={al: sg[al] for al in LEVELS},
        label=label,
        packs_left_out_that_change_the_verdict=disagree,
        packs_left_out_that_change_the_sign=sign_disagree,
        packs_left_out_that_leave_it_undefined=undefined_without, why_undefined_without=why_without,
        pack_resampled_interval=pack_iv, pack_resampled_verdict=pack_v, pack_resampled_sign=pack_s,
        headline=v[lead] if packs_agree else 0,
        headline_sign=sg[lead] if signs_agree else 0,
        exact_interval_used=stat.two_valued is not None,
        undefined=[], undefined_resamples=int(more.get("undefined", 0)), pack_resamples_undefined=pack_undefined,
        resamples=int(B), pack_resamples=int(B_pack), by_half=halves, coverage=cover,
        candidate_packs_resampled_within_half=candidate, with_registered_shares=reg,
    )


def coverage_lines(c):
    out = []
    if c is None or not c["partial"]:
        return out
    for f, row in enumerate(c["participants"]):
        out.append(f"participant {f} read " + ", ".join(f"{k} of {t} {h} units" for h, (k, t) in row.items()))
    for h, x in c["halves"].items():
        pairs = str(x["fewest_pairs"]) if x["fewest_pairs"] == x["most_pairs"] else f"{x['fewest_pairs']} to {x['most_pairs']}"
        out.append(f"{h}: {pairs} of {c['pairs_in_all']} pairs behind a unit")
    if c["units_with_one_draw_only"]:
        out.append(f"{c['units_with_one_draw_only']} participant-unit read(s) with one draw only, counted as unread")
    return out


def report(r):
    """The lines a report would carry for one contrast. A verdict or a sign
    that the packs removed is shown with the pack named, each on its own
    lines: the sign can be removed while the verdict stands."""
    lead, check = LEVELS
    if r["undefined"]:
        return (["headline: unresolved (sign unresolved), in these reads",
                 "the statistic is undefined on these reads: " + "; ".join(r["undefined"])]
                + coverage_lines(r["coverage"]))
    L, U = r["interval"][lead]
    L2, U2 = r["interval"][check]
    uv, us = r["unit_verdict"][lead], r["unit_sign"][lead]
    out = [f"headline: {VERDICT[r['headline']]} ({SIGN[r['headline_sign']]}), in these reads",
           f"unit rule at 5%: {VERDICT[uv]} ({SIGN[us]}), interval {L:+.3f} to {U:+.3f}; {r['label']}",
           f"nominal 2.5%: {VERDICT[r['unit_verdict'][check]]} ({SIGN[r['unit_sign'][check]]}), "
           f"interval {L2:+.3f} to {U2:+.3f}",
           f"estimate {r['estimate']:+.3f} on {r['units']} units in {r['packs']} packs"]
    if r["packs_left_out_that_change_the_verdict"]:
        out.append("packs whose removal changes the verdict: "
                   + ", ".join(str(g) for g in r["packs_left_out_that_change_the_verdict"]))
    if r["pack_resampled_verdict"] is not None and r["pack_resampled_verdict"] != uv:
        out.append(f"resampled packs give: {VERDICT[r['pack_resampled_verdict']]}")
    if r["packs_left_out_that_change_the_sign"]:
        out.append("packs whose removal changes the sign: "
                   + ", ".join(str(g) for g in r["packs_left_out_that_change_the_sign"]))
    if r["pack_resampled_sign"] is not None and r["pack_resampled_sign"] != us:
        out.append(f"resampled packs give for the sign: {SIGN[r['pack_resampled_sign']]}")
    if r["packs_left_out_that_leave_it_undefined"]:
        out.append("packs whose removal leaves the statistic undefined, so that neither the verdict nor the sign "
                   "is given: "
                   + "; ".join(f"{g} ({', '.join(r['why_undefined_without'][g])})"
                               for g in r["packs_left_out_that_leave_it_undefined"]))
    for key, total, kind in (("undefined_resamples", "resamples", "units"), ("pack_resamples_undefined", "pack_resamples", "packs")):
        if r[key]:
            out.append(f"{r[key]} of {r[total]} resamples of {kind} left the statistic undefined ({NO_COMMON_UNIT}); "
                       f"each was kept and counted at the lowest possible score for the lower end and the highest "
                       f"for the upper")
    cover = coverage_lines(r["coverage"])
    if r["by_half"] and cover:
        for h, x in r["by_half"].items():
            out.append(f"{h}: estimate {x['estimate']:+.3f}, interval {x['interval'][0]:+.3f} to {x['interval'][1]:+.3f} "
                       f"at 5%, {x['units']} units, weight {x['weight']:.2f} in the pooled figure")
        out += cover
        out.append("the pooled figure describes the pairs the budget allowed, not the full roster on every unit")
    return out
