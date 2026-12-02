#!/usr/bin/env python3
"""M-07 witness driver: machine checks for the claim-boundary audit of coverage.py
(BPR-01 addendum, LAB_NOTEBOOK.md 2026-12-02 ~03:30 UTC).

Run from lab/loop/pocket with plain python3 (not -I: the self-import needs the
script dir on sys.path). Importing coverage re-runs the artifact's own 7-check
suite first; everything below reuses its make_cov / fixed_cov / greedy_cov /
curve and its module-level fixtures.
"""
import itertools
import json

import coverage as cv  # executes the artifact's suite on import = reproduction

print("\n" + "=" * 70)
print("M-07 WITNESS DRIVER (claim-boundary audit)")
print("=" * 70)

fails = []


def say(name, ok, detail=""):
    print(("W-PASS " if ok else "W-FAIL ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        fails.append(name)


def certified_set(worlds, menu_tests):
    """Worlds certified by the fixed menu: exactly fixed_cov's grouping rule."""
    groups = {}
    for w, t in worlds:
        sig = tuple(fn(w) for _, _, fn in menu_tests)
        groups.setdefault(sig, []).append((w, t))
    cert = set()
    for g in groups.values():
        if len({t for _, t in g}) == 1:
            cert |= {w for w, _ in g}
    return cert


# ---------------------------------------------------------------- W1
# Claim 1 / ANCHOR: the OVER_BUDGET field "abstention world set" is
# selection-sensitive. FLX-01 at b=1: A-only and B-only are BOTH optimal
# budgeted sound policies (coverage 15 = C(1)), with different abstention sets.
print("\n-- W1: OVER_BUDGET abstention set is policy-selection-sensitive --")
A = [cv.flx_tests[0]]
B = [cv.flx_tests[1]]
covA = cv.fixed_cov(cv.flx_worlds, A, 1)
covB = cv.fixed_cov(cv.flx_worlds, B, 1)
c1 = cv.make_cov(tuple(cv.flx_tests))(tuple(sorted(cv.flx_worlds)), 1)
say("W1a C_adapt(1)=15 and both single-test policies A, B attain it",
    c1 == 15 and covA == 15 and covB == 15, f"C(1)={c1} A={covA} B={covB}")
roster = {w for w, _ in cv.flx_worlds}
absA = roster - certified_set(cv.flx_worlds, A)
absB = roster - certified_set(cv.flx_worlds, B)
say("W1b the two optimal policies' abstention sets differ",
    absA != absB and len(absA) == len(absB) == 9,
    f"|absA|={len(absA)} |absB|={len(absB)} |symdiff|={len(absA ^ absB)}")
print("   abstain(A-policy):", sorted(absA))
print("   abstain(B-policy):", sorted(absB))
xover = sorted(absA - absB)[0]
print(f"   crossover world {xover}: abstained by the A-verdict, certified by the B-verdict")

# ---------------------------------------------------------------- W2
# Claim 3 / ANCHOR: "separates the curves STRICTLY BELOW the summit".
# The fixture has TWO summits (adaptive opt 2, fixed opt 3). Strictly below
# the adaptive summit there is NO separation; the only separated budget (2)
# IS the adaptive summit, where the adaptive arm is already at full coverage.
print("\n-- W2: which summit? (selector) --")
sca, scf = cv.curve(cv.sel_worlds, cv.sel_tests, 3)
say("W2a curves reproduce", sca == [0, 0, 8, 8] and scf == [0, 0, 4, 8],
    f"{sca} {scf}")
say("W2b the 'doubles' arithmetic is real but unasserted by any ck: "
    "C_fixed(2)=4, 8 = 2*4", scf[2] == 4 and sca[2] == 2 * scf[2])
say("W2c strictly below the ADAPTIVE summit (b<2) the curves are identical",
    sca[:2] == scf[:2] == [0, 0])
say("W2d the single separated budget b=2 IS the adaptive summit "
    "(C_adapt(2)=N=8: full resolution, not partial coverage)",
    sca[2] == 8 == len(cv.sel_worlds))
sep_below_both = [b for b in range(2) if sca[b] > scf[b]]
say("W2e budgets strictly below BOTH summits with separation: none",
    sep_below_both == [])

# ---------------------------------------------------------------- W3
# Claim 4 / ROSTER: the all-or-nothing corollary and the non-affineness-witness
# contrapositive silently require the world roster to be the FULL value space
# (an affine subspace). Restricted-roster counterexample: worlds {000,001,010},
# parity tests m3, m2, parity target x&1, no faults.
print("\n-- W3: restricted-roster affine fixture breaks all-or-nothing --")
pb = cv.pb
aff_r = [(0, "0"), (1, "1"), (2, "0")]  # x in {0,1,2} subset of GF(2)^3, target x&1
tests_r = [("m3", 1, lambda x: pb(x & 3)), ("m2", 1, lambda x: pb(x & 2))]
ra, rf = cv.curve(aff_r, tests_r, 2)
say("W3a affine tests + affine target + no faults, roster {000,001,010}: "
    "adaptive = fixed = [0,1,3]", ra == [0, 1, 3] and rf == [0, 1, 3],
    f"{ra} {rf}")
opt_r = min(b for b, v in enumerate(ra) if v == len(aff_r))
say("W3b optimum 2, yet C(1)=1: 0 < C(b) < N strictly below the optimum",
    opt_r == 2 and 0 < ra[1] < len(aff_r), f"opt={opt_r} C(1)={ra[1]} N={len(aff_r)}")
surv0 = [(w, t) for w, t in aff_r if pb(w & 3) == 0]
surv1 = [(w, t) for w, t in aff_r if pb(w & 3) == 1]
say("W3c mechanism falsified: query set {m3} (span does NOT contain target 1) "
    "gives one unanimous leaf and one mixed leaf — the 'value-independent' "
    "span condition fails on restricted rosters",
    len({t for _, t in surv0}) == 1 and len({t for _, t in surv1}) > 1,
    f"leaf0={surv0} leaf1={surv1}")
aff_full = [(x, str(x & 1)) for x in range(8)]
fa, ff = cv.curve(aff_full, tests_r, 2)
say("W3d control: the SAME menu and target on the FULL 8-world roster is "
    "all-or-nothing [0,0,8] — only the roster varied",
    fa == [0, 0, 8] and ff == [0, 0, 8], f"{fa} {ff}")

# ---------------------------------------------------------------- W4
# Claim 5 / ROSTER: "a minimal witness found by search". Exhaustive sweep of
# the search's OWN fixture class (3 unit-cost bit-read tests, distinct readings
# from {0,1}^3, binary targets, budgets 1-2), ordered by world count.
print("\n-- W4: exhaustive minimality sweep over the sampler's own class --")
readings_all = list(itertools.product((0, 1), repeat=3))
tests3 = [(f"t{i}", 1, (lambda i: lambda w: w[i])(i)) for i in range(3)]
say("W4a the artifact's stored witness is the addendum's: 7 worlds, b=2, "
    "greedy 5 < optimal 7",
    cv.witness is not None and len(cv.witness[0]) == 7
    and cv.witness[1] == 2 and cv.witness[2] == 5 and cv.witness[3] == 7)

min_witness = None
b1_witnesses = 0
counts = {}
for nw in range(2, 8):
    n_here = 0
    for combo in itertools.combinations(readings_all, nw):
        for tmask in range(1, 2 ** nw - 1):
            worlds = [(r, str((tmask >> j) & 1)) for j, r in enumerate(combo)]
            covf = cv.make_cov(tuple(tests3))
            X = tuple(sorted(worlds))
            for b in (1, 2):
                o = covf(X, b)
                g = cv.greedy_cov(worlds, tests3, b)
                if g < o:
                    if b == 1:
                        b1_witnesses += 1
                    n_here += 1
                    if min_witness is None:
                        min_witness = (nw, worlds, b, g, o)
                    break
    counts[nw] = n_here
    if min_witness is not None and nw >= min_witness[0]:
        # keep counting this size level fully, then stop sizes above min+0
        break
say("W4b no witness exists at budget 1 anywhere in the class (greedy = DP "
    "at b=1 by construction)", b1_witnesses == 0)
say("W4c a strictly smaller witness than 7 worlds exists in the sampled class",
    min_witness is not None and min_witness[0] < 7,
    f"min size={min_witness[0] if min_witness else None}")
if min_witness:
    nw, worlds, b, g, o = min_witness
    print(f"   minimal-size witness: {nw} worlds, budget {b}, greedy {g} < optimal {o}")
    print(f"   worlds: {[(''.join(map(str, r)), t) for r, t in worlds]}")
    print(f"   witnesses at size {nw} in class: {counts[nw]}")

# ---------------------------------------------------------------- W5
# Artifact header / ROSTER: the docstring census "RESULTS ESTABLISHED BELOW:
# ... (FLX-01, selector, CG-SELECT-80, one-fault parity-144)" names a fixture
# the file never computes.
print("\n-- W5: the docstring's fixture census --")
src = open("coverage.py").read()
cg_lines = [i + 1 for i, l in enumerate(src.splitlines()) if "CG" in l]
say("W5a 'CG-SELECT-80' appears exactly once, in the docstring, and no "
    "CG-SELECT fixture, worlds, tests or curve exists in the code",
    cg_lines == [25])
say("W5b the artifact's own closing print counts FOUR computed fixtures "
    "(FLX-01, selector, parity-144, affine) — CG-SELECT-80 is not among them",
    "four canonical" in src)

# ---------------------------------------------------------------- W6
# Claim 2 / PROVENANCE: the inline FLX-01 reconstruction vs the canonical
# flx01-case.json (no hash or load binds them; verify equivalence outright).
print("\n-- W6: inline FLX-01 == canonical flx01-case.json --")
case = json.load(open("flx01-case.json"))
jcosts = [t["cost"] for t in case["tests"]]
icosts = [c for _, c, _ in cv.flx_tests]
ok = jcosts == icosts and [t["id"] for t in case["tests"]] == [n for n, _, _ in cv.flx_tests]
inline = {w: t for w, t in cv.flx_worlds}
matched = 0
for jw in case["worlds"]:
    x = int(jw["readings"]["EXACT_A"])
    bb = int(jw["readings"]["CAL"])
    w = (x, bb)
    fns = {n: fn for n, _, fn in cv.flx_tests}
    if (w in inline and inline[w] == jw["target"]
            and fns["A"](w) == int(jw["readings"]["A"])
            and fns["B"](w) == int(jw["readings"]["B"])
            and fns["CAL"](w) == bb and fns["EXACT_A"](w) == x):
        matched += 1
say("W6 all 24 canonical worlds match the inline fixture on every reading, "
    "target and cost", ok and matched == 24 == len(cv.flx_worlds),
    f"matched={matched} costs {jcosts} vs {icosts}")

# ---------------------------------------------------------------- W7
# Claim 4 note: one of the artifact's "7 checks" is vacuous (ok=True literal).
print("\n-- W7: the CONTRAST check is a tautology --")
say("W7 ck('CONTRAST...', True) passes unconditionally — the non-affineness-"
    "witness sentence is asserted, not checked",
    'witness, and the curve shape diagnoses it", True)' in src)

print()
if fails:
    print(f"DRIVER NOT CLEAN: {len(fails)} failed witness check(s): {fails}")
else:
    print("M-07 driver complete: all witness checks passed.")
