#!/usr/bin/env python3
"""BPR-01: Budgeted Partial Resolution — the coverage curve (Fable, own initiative).

Both labs flagged the gap: a finite optimum above the caller's budget needs
its own verdict (Codex), and the unbounded arm needs an attainable-coverage
objective (Codex); ChatGPT's protocol freezes budgets pre-evidence. Nobody
has yet defined or computed what a sound instrument GUARANTEES below the
optimum. This file does.

THE OBJECT. For a finite fixed-reading fixture, a budgeted sound policy is
an adaptive tree whose every root-to-leaf path costs <= b, with two leaf
kinds: CERTIFY (allowed only when the surviving belief is target-unanimous;
never wrong) and ABSTAIN. Its coverage is the number of worlds reaching
CERTIFY leaves. The coverage curve:
    C_adapt(b) = max coverage over budgeted sound adaptive policies
    C_fixed(b) = max over menus of total cost <= b of the number of worlds
                 in target-unanimous signature groups.
Exact DP: Cov(X, b) = |X| if X unanimous, else max(0, max over tests t with
cost <= b and informative on X of sum over outcomes Cov(X_o, b - c_t)).
Proposed typed verdict for the instrument: OVER_BUDGET {optimum, budget,
max_coverage, roster_id, measure, an optimal policy and THAT POLICY'S
abstention set}. (roster_id + measure added per M-07 case 002: without
them, cross-roster or cross-convention verdicts are silently
incomparable — coverage here counts RAW WORLD ROWS, UNIFORMLY, over the
caller-declared roster; it is a count, not a probability.)
Scope-stamp from conviction F1: the abstention set is SELECTION-SENSITIVE
(FLX-01 at b=1 has A-first and B-first optima, both coverage 15, abstention
sets differing in 8 of 9 worlds); the intrinsic alternative — worlds
abstained by EVERY optimal policy — is a different, smaller object and a
verdict must say which it reports.

RESULTS ESTABLISHED BELOW. (Scope-stamps applied 2026-12-02 after the
M-07 claim-boundary audit convicted five undeclared boundaries in this
file's own claims — trials/M-07-bpr01-audit.md; corrections kept visible.)
1. The coverage curves of the four fixtures actually computed here:
   FLX-01, selector, one-fault parity-144, and the affine controls.
   (CORRECTION F0: an earlier docstring listed CG-SELECT-80 in this
   census; no such fixture is computed in this file.)
2. ALL-OR-NOTHING COROLLARY of the affine theorem, WITH ITS ROSTER
   HYPOTHESIS (scope-stamp from conviction F3): in a no-fault affine
   fixture WHOSE WORLD SET IS THE FULL SPACE (an affine coset), a path's
   leaf is unanimous iff its query set spans the target — value-independent
   — so C(b) = 0 for b < opt, jumping to N at opt, adaptive and fixed
   alike. The hypothesis is load-bearing: the 3-world sub-roster
   {000,001,010} with tests m3,m2 and target x&1 gives [0,1,3] through
   this file's own DP. Corrected contrapositive: partial resolvability
   witnesses non-affineness OR a proper sub-roster — never affineness of
   a full coset. Verified on two full-space menus and the sub-roster.
3. Adaptivity can buy coverage below the summit even where it cannot buy
   the full-resolution worst case: measured on the one-fault parity-144
   fixture (summit gap 7 vs 8 already known; the curves quantify the slope).
4. GREEDY IS NOT COVERAGE-OPTIMAL: a witness found by RANDOM FIRST-HIT
   search (7 worlds, budget 2). CORRECTION F4: the earlier wording claimed
   "a minimal witness" — a random sampler cannot license minimality, and
   the M-07 exhaustive sweep of this witness class finds the true minimum
   at 4 worlds (112 witnesses; none at any size for b=1).
"""
import itertools
import random
import sys
from functools import lru_cache

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


def make_cov(tests):
    """tests: list of (name, cost, reading_fn). Worlds are hashables; a
    world's reading under test i is tests[i][2](w)."""

    @lru_cache(maxsize=None)
    def cov(X, b):
        tg = {t for _, t in X}
        if len(tg) == 1:
            return len(X)
        best = 0
        for name, cost, fn in tests:
            if cost > b:
                continue
            parts = {}
            for w, t in X:
                parts.setdefault(fn(w), []).append((w, t))
            if len(parts) == 1:
                continue
            best = max(best, sum(cov(tuple(sorted(p)), b - cost)
                                 for p in parts.values()))
        return best

    return cov


def fixed_cov(worlds, tests, b):
    best = 0
    n = len(tests)
    for mask in range(1 << n):
        cost = sum(tests[i][1] for i in range(n) if mask >> i & 1)
        if cost > b:
            continue
        groups = {}
        for w, t in worlds:
            sig = tuple(tests[i][2](w) for i in range(n) if mask >> i & 1)
            groups.setdefault(sig, []).append(t)
        best = max(best, sum(len(g) for g in groups.values()
                             if len(set(g)) == 1))
    return best


def curve(worlds, tests, bmax):
    cov = make_cov(tests)
    X = tuple(sorted(worlds))
    return ([cov(X, b) for b in range(bmax + 1)],
            [fixed_cov(worlds, tests, b) for b in range(bmax + 1)])


# ---- fixture 1: FLX-01 ----
flx_worlds = []
for x in range(8):
    for bb in (-1, 0, 1):
        y = 7 - x
        flx_worlds.append(((x, bb),
                           f"C1={'T' if x > y else 'F'},C2={'T' if x >= 5 else 'F'}"))
flx_tests = [("A", 1, lambda w: w[0] + w[1]), ("B", 1, lambda w: 7 - w[0] + w[1]),
             ("CAL", 2, lambda w: w[1]), ("EXACT_A", 4, lambda w: w[0])]
ca, cf = curve(flx_worlds, flx_tests, 2)
flx_ca = list(ca)
print(f"FLX-01 (24 worlds, opt 2): adaptive {ca}  fixed {cf}")
ck("FLX-01 coverage at b=1 is 15 adaptive (the old '15/24 via A alone' is "
   "a coverage-curve point) and 15 fixed; both 24 at b=2",
   ca == [0, 15, 24] and cf == [0, 15, 24], f"{ca} {cf}")

# ---- fixture 2: selector (scope-stamp F2: the separation at b=2 is below
# the FIXED summit (3); b=2 is itself the ADAPTIVE summit — name the anchor) ----
sel_worlds = [((s, a, b2), str(a if s == 0 else b2))
              for s, a, b2 in itertools.product((0, 1), repeat=3)]
sel_tests = [("S", 1, lambda w: w[0]), ("A", 1, lambda w: w[1]),
             ("B", 1, lambda w: w[2])]
ca, cf = curve(sel_worlds, sel_tests, 3)
print(f"selector (8 worlds, adaptive opt 2, fixed opt 3): adaptive {ca}  fixed {cf}")
ck("selector curves: adaptive reaches 8 at b=2, fixed needs b=3; strict "
   "coverage separation at b=2",
   ca[2] == 8 and cf[2] < 8 and cf[3] == 8, f"{ca} {cf}")

# ---- fixture 3: one-fault parity-144 ----
pb = lambda v: bin(v).count("1") % 2
Q = (2, 3, 5, 6, 8, 10, 12, 13)
par_worlds = []
for x in range(16):
    for e in [0] + [1 << i for i in range(8)]:
        tr = sum(pb(x & q) << i for i, q in enumerate(Q)) ^ e
        par_worlds.append((tr, str(x & 1)))
par_tests = [(f"q{i}", 1, (lambda i: lambda w: (w >> i) & 1)(i)) for i in range(8)]
ca, cf = curve(par_worlds, par_tests, 8)
print(f"one-fault parity (144 worlds, adaptive opt 7, fixed opt 8):")
print(f"  adaptive {ca}")
print(f"  fixed    {cf}")
ck("parity-144: adaptive full coverage at 7, fixed only at 8; and the "
   "adaptive curve dominates the fixed curve at every budget",
   ca[7] == 144 and cf[7] < 144 and cf[8] == 144
   and all(a >= f for a, f in zip(ca, cf)))
par_sep = [b for b in range(9) if ca[b] > cf[b]]
print(f"  budgets with strict adaptive coverage advantage: {par_sep}")

# ---- 4. ALL-OR-NOTHING corollary on affine no-fault fixtures ----
# target x0, menu masks (3, 2, 5) over 3-bit x (3 XOR 2 = 1 = target):
# optimum 2; claim: coverage 0 below 2 for both, by the span argument.
aff_worlds = [(x, str(x & 1)) for x in range(8)]
aff_tests = [(f"m{m}", 1, (lambda m: lambda x: pb(x & m))(m)) for m in (3, 2, 5)]
ca, cf = curve(aff_worlds, aff_tests, 2)
print(f"affine no-fault (8 worlds, opt 2): adaptive {ca}  fixed {cf}")
ck("ALL-OR-NOTHING: affine no-fault coverage is 0 below the optimum and "
   "total at it, adaptive and fixed alike",
   ca == [0, 0, 8] and cf == [0, 0, 8], f"{ca} {cf}")
# and a second affine menu to make it less anecdotal: all 7 nonzero masks
# except mask 1, target x0 (min representation 3 XOR 2, opt 2)
aff2_tests = [(f"m{m}", 1, (lambda m: lambda x: pb(x & m))(m))
              for m in (2, 3, 4, 5, 6, 7)]
ca2, cf2 = curve(aff_worlds, aff2_tests, 2)
ck("ALL-OR-NOTHING holds on the 6-query affine menu too",
   ca2[0] == 0 and ca2[1] == 0 and ca2[2] == 8 and cf2[1] == 0,
   f"{ca2} {cf2}")
# (CORRECTION W7: this check was a vacuous ck(..., True) tautology; it now
#  computes its condition, and states the F3-corrected contrapositive.)
ck("CONTRAST: FLX-01 has 0 < C(1) < N — partial resolvability witnesses "
   "non-affineness OR a proper sub-roster (never a full affine coset)",
   0 < flx_ca[1] < len(flx_worlds), str(flx_ca))
# F3 witness, kept as a regression: affine sub-roster shows partial coverage
sub_worlds = [(0, "0"), (1, "1"), (2, "0")]  # x in {000,001,010} as ints 0,1,2
sub_tests = [("m3", 1, lambda x: pb(x & 3)), ("m2", 1, lambda x: pb(x & 2))]
sca, scf = curve(sub_worlds, sub_tests, 2)
ck("F3 roster witness: 3-world AFFINE sub-roster yields partial coverage "
   "[0,1,3] — the all-or-nothing corollary's full-space hypothesis is "
   "load-bearing", sca == [0, 1, 3], str(sca))

# ---- 5. greedy is not coverage-optimal: search for a minimal witness ----
def greedy_cov(worlds, tests, b):
    X = tuple(sorted(worlds))
    tg = {t for _, t in X}
    if len(tg) == 1:
        return len(X)
    if b <= 0:
        return 0
    # greedy: pick the affordable test maximizing IMMEDIATE certified mass
    # (worlds landing in unanimous children), ties by name
    best_t, best_gain = None, -1
    for name, cost, fn in tests:
        if cost > b:
            continue
        parts = {}
        for w, t in X:
            parts.setdefault(fn(w), []).append((w, t))
        if len(parts) == 1:
            continue
        gain = sum(len(p) for p in parts.values()
                   if len({t for _, t in p}) == 1)
        if gain > best_gain:
            best_gain, best_t = gain, (name, cost, fn)
    if best_t is None:
        return 0
    name, cost, fn = best_t
    parts = {}
    for w, t in X:
        parts.setdefault(fn(w), []).append((w, t))
    return sum(greedy_cov(tuple(sorted(p)), tests, b - cost)
               for p in parts.values())


rng = random.Random(20261202)
witness = None
tries = 0
while witness is None and tries < 40000:
    tries += 1
    nw = rng.randint(4, 7)
    readings = rng.sample(list(itertools.product((0, 1), repeat=3)), nw)
    worlds = [(r, str(rng.randint(0, 1))) for r in readings]
    if len({t for _, t in worlds}) == 1:
        continue
    tests = [(f"t{i}", 1, (lambda i: lambda w: w[i])(i)) for i in range(3)]
    for b in (1, 2):
        opt_cov = make_cov(tuple(tests))(tuple(sorted(worlds)), b)
        g = greedy_cov(worlds, tests, b)
        if g < opt_cov:
            witness = (worlds, b, g, opt_cov)
            break
if witness:
    w, b, g, o = witness
    print(f"greedy-suboptimality witness (budget {b}): greedy {g} < optimal {o}")
    print(f"  worlds: {[(''.join(map(str, r)), t) for r, t in w]}")
ck("greedy coverage is NOT optimal: witness found where the immediate-"
   "certification-mass greedy is strictly beaten by the DP",
   witness is not None and witness[2] < witness[3])

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("BPR-01 complete (scope-stamped after the M-07 audit): coverage "
      "curves for the four computed fixtures; all-or-nothing corollary "
      "verified WITH its full-space roster hypothesis (partial "
      "resolvability witnesses non-affineness or a sub-roster); adaptive "
      "coverage dominance measured below the FIXED summit; a greedy-"
      "suboptimality witness (class minimum 4 worlds, per M-07). Proposed "
      "verdict: OVER_BUDGET{optimum, budget, max_coverage, an optimal "
      "policy and that policy's abstention set}.")
