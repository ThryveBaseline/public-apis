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

What it does not contain, and refuses rather than guesses
  - A pair whose two members did not read the same units. Section 4.5 lets
    a participant skip the extension, and section 9.1 does not yet say how
    pairs with different unit sets are averaged. Every participant passed
    to H1 must have read every unit passed.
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
is what rule_sim2.py did without saying so. "mean" is this lab's proposal
and is not yet agreed.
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
SIGN = {1: "above the floor", -1: "below the floor", 0: "sign unresolved"}


# ---------- statistics ----------
class H1:
    """Section 9.1. X[participant, draw, unit] is 1 where that draw convicted
    that unit; two draws. For a pair from different vendors, s is the member
    with the higher recall on the other programs and w the other. A unit's
    score is the share of draw pairs in which w convicts and s does not, less
    half the indicator that s's two draws differ. The statistic is the mean
    over pairs and units. ties: see the note at the top of this file."""
    lo, hi = -0.5, 1.0
    two_valued = None

    def __init__(self, X, vendor, prog, ties):
        if ties not in ("mean", "first"):
            raise ValueError("ties must be 'mean' or 'first'")
        self.ties = ties
        X = np.asarray(X, dtype=float)
        if X.ndim != 3 or X.shape[1] != 2:
            raise ValueError("X must be participants x two draws x units")
        if not np.isin(X, (0.0, 1.0)).all():
            raise ValueError("every participant must have read every unit: X holds 0 or 1 only")
        self.prog = np.asarray(prog)
        self.programs = list(np.unique(self.prog))
        if len(self.programs) < 2:
            raise ValueError("H1 needs at least two programs")
        F = X.shape[0]
        self.pairs = [(a, b) for a, b in itertools.combinations(range(F), 2) if vendor[a] != vendor[b]]
        if not self.pairs:
            raise ValueError("no pair of participants from different vendors")
        self.rec = X.mean(axis=1)
        self.e = {}
        for s in range(F):
            floor = 0.5 * np.abs(X[s, 0] - X[s, 1])
            for w in range(F):
                if w != s:
                    self.e[(s, w)] = (X[w][:, None, :] * (1 - X[s][None, :, :])).mean(axis=(0, 1)) - floor

    def scores(self, keep=None):
        """Unit scores, with the stronger member chosen on the kept units."""
        n = self.prog.size
        keep = np.ones(n, bool) if keep is None else keep
        d = np.zeros(n)
        for a, b in self.pairs:
            for p in self.programs:
                te = self.prog == p
                tr = ~te & keep
                ra, rb = self.rec[a, tr].sum(), self.rec[b, tr].sum()      # sums of halves: exact
                if ra == rb and self.ties == "mean":
                    d[te] += (self.e[(a, b)][te] + self.e[(b, a)][te]) / 2
                else:
                    s, w = (a, b) if ra >= rb else (b, a)
                    d[te] += self.e[(s, w)][te]
        return d / len(self.pairs)

    def boot(self, W):
        """The statistic under each row of weights, the choice re-derived in each."""
        R = {p: W[:, self.prog == p] @ self.rec[:, self.prog == p].T for p in self.programs}
        Rall = sum(R.values())
        tot = np.zeros(W.shape[0])
        for a, b in self.pairs:
            for p in self.programs:
                train = Rall - R[p]
                m = self.prog == p
                ab, ba = W[:, m] @ self.e[(a, b)][m], W[:, m] @ self.e[(b, a)][m]
                if self.ties == "mean":
                    tot += np.where(train[:, a] > train[:, b], ab, np.where(train[:, a] == train[:, b], (ab + ba) / 2, ba))
                else:
                    tot += np.where(train[:, a] >= train[:, b], ab, ba)
        return tot / len(self.pairs) / W.sum(axis=1)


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

    def boot(self, W):
        return (W @ self.y) / W.sum(axis=1)


# ---------- resampling ----------
def unit_weights(rng, strata, B, keep):
    W = np.zeros((B, strata.size))
    for s in np.unique(strata[keep]):
        idx = np.where((strata == s) & keep)[0]
        W[:, idx] = rng.multinomial(idx.size, np.full(idx.size, 1 / idx.size), size=B)
    return W


def pack_weights(rng, prog, pack, B):
    W = np.zeros((B, prog.size))
    for p in np.unique(prog):
        ids = np.unique(pack[prog == p])
        cnt = rng.multinomial(ids.size, np.full(ids.size, 1 / ids.size), size=B)
        for j, g in enumerate(ids):
            W[:, pack == g] = cnt[:, [j]]
    return W


def unit_intervals(stat, strata, rng, B, keep, levels):
    """The interval of 9.2 at each level, for the units kept."""
    d = stat.scores(keep)[keep]
    if stat.two_valued is not None:
        a, b = stat.two_valued
        k = int(np.isclose(d, b).sum())
        return {al: exact_share_interval(k, d.size, al, a, b) for al in levels}
    est = stat.boot(unit_weights(rng, strata, B, keep))
    return {al: nearly_constant(d, float(np.quantile(est, al)), float(np.quantile(est, 1 - al)),
                                al, stat.lo, stat.hi) for al in levels}


# ---------- the procedure ----------
def decide(stat, prog, half, pack, rng, delta, B=10000, B_pack=None, B_left_out=None):
    """One contrast, start to finish. prog, half and pack label the units:
    program, core or extension, and the call a unit was read in. Packs are
    taken to lie inside one program."""
    prog, half, pack = np.asarray(prog), np.asarray(half), np.asarray(pack)
    n = prog.size
    B_pack = B if B_pack is None else B_pack
    B_left_out = B if B_left_out is None else B_left_out
    for g in np.unique(pack):
        if np.unique(prog[pack == g]).size != 1:
            raise ValueError("a pack spans two programs")
    _, strata = np.unique(np.stack([prog, half]), axis=1, return_inverse=True)
    strata = np.asarray(strata).ravel()
    everything = np.ones(n, bool)
    lead, check = LEVELS

    iv = unit_intervals(stat, strata, rng, B, everything, LEVELS)
    v = {al: verdict(*iv[al], delta) for al in LEVELS}
    sg = {al: sign(*iv[al]) for al in LEVELS}
    if v[lead] == 0:
        label = "unresolved"
    elif v[check] == v[lead]:
        label = "survives the nominal-2.5% sensitivity"
    else:
        label = "at 5% only"

    packs = [g for g in np.unique(pack)]
    disagree, sign_disagree = [], []
    for g in packs:
        keep = pack != g
        L, U = unit_intervals(stat, strata, rng, B_left_out, keep, (lead,))[lead]
        if verdict(L, U, delta) != v[lead]:
            disagree.append(g)
        if sign(L, U) != sg[lead]:
            sign_disagree.append(g)
    pack_iv = pack_v = pack_s = None
    if len(packs) >= MIN_PACKS_TO_RESAMPLE:
        est = stat.boot(pack_weights(rng, prog, pack, B_pack))
        pack_iv = (float(np.quantile(est, lead)), float(np.quantile(est, 1 - lead)))
        pack_v, pack_s = verdict(*pack_iv, delta), sign(*pack_iv)
    packs_agree = not disagree and (pack_v is None or pack_v == v[lead])
    signs_agree = not sign_disagree and (pack_s is None or pack_s == sg[lead])

    return dict(
        estimate=float(stat.scores()[everything].mean()), units=int(n), packs=len(packs),
        interval={al: iv[al] for al in LEVELS},
        unit_verdict={al: v[al] for al in LEVELS}, unit_sign={al: sg[al] for al in LEVELS},
        label=label,
        packs_left_out_that_change_the_verdict=disagree,
        packs_left_out_that_change_the_sign=sign_disagree,
        pack_resampled_interval=pack_iv, pack_resampled_verdict=pack_v, pack_resampled_sign=pack_s,
        headline=v[lead] if packs_agree else 0,
        headline_sign=sg[lead] if signs_agree else 0,
        exact_interval_used=stat.two_valued is not None,
    )


def report(r):
    """The lines a report would carry for one contrast. A verdict or a sign
    that the packs removed is shown with the pack named, each on its own
    lines: the sign can be removed while the verdict stands."""
    lead, check = LEVELS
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
    return out
