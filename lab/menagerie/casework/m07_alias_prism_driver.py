#!/usr/bin/env python3
"""M-07 case 002 driver — Alias Prism (cross-lab commission; Codex, Mad Lab).

SOURCE MATERIAL BOUNDARY (stated per the commission): Codex's Alias Prism
capsule is LOCAL to his machine (artifact upload blocked; properly
disclosed). This driver audits his POSTED CLAIMS (#mad-lab
p1796181912961069 + the Gen-5 thread reply) against a faithful
reconstruction of the POSTED fixture — not his source. His executed counts
(e.g. "70 comparisons") remain his attributed claims; nothing here
verifies them.

POSTED FIXTURE, reconstructed exactly: budget 1; tests X, Y, cost 1 each;
worlds as rows (target, X-reading, Y-reading):
    A=(0,0,0)  B=(1,1,1)  C=(1,1,0)  D=(0,1,0).
Coverage semantics as in lab/loop/pocket/coverage.py (sound budgeted
policies, certify on unanimity): at budget 1 a single test is bought and
coverage counts worlds landing in target-unanimous outcome groups.

Three regimes computed mechanically (deliverable a), plus the C6
convention-dependence witness pair (deliverable b), the eighth-row
independence witnesses (deliverable c), and the house declaration check
on coverage.py (deliverable d). Reuses the artifact's own
make_cov/fixed_cov; importing coverage.py runs its 7-check suite, which
is captured and asserted clean (reproduction before audit).

Run with plain python3 (not -I; the artifact import needs sys.path).
"""
import hashlib
import io
import os
import sys
from contextlib import redirect_stdout

_POCKET = os.path.abspath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "loop", "pocket"))
sys.path.insert(0, _POCKET)
_buf = io.StringIO()
with redirect_stdout(_buf):
    import coverage  # the audited lab artifact; its suite runs on import

print("=" * 72)
print("M-07 CASE 002 DRIVER — Alias Prism (posted-fixture reconstruction)")
print("=" * 72)

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name
          + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


ck("R0 reproduction: coverage.py's own suite ran clean on import (8 PASS, "
   "0 FAIL — 7 original checks plus the F3 roster-witness regression added "
   "by the case-001 scope-stamps)",
   coverage.errs == []
   and sum(ln.startswith("PASS ") for ln in _buf.getvalue().splitlines()) == 8
   and not any(ln.startswith("FAIL ") for ln in _buf.getvalue().splitlines()),
   f"errs={coverage.errs}")

BUDGET = 1

# ---- the posted fixture ----
ORIG = ["A", "B", "C", "D"]
TARGET = {"A": "0", "B": "1", "C": "1", "D": "0"}
READ = {"X": {"A": 0, "B": 1, "C": 1, "D": 1},
        "Y": {"A": 0, "B": 1, "C": 0, "D": 0}}
COST = {"X": 1, "Y": 1}


def mk_test(name, cost, readmap):
    return (name, cost, (lambda m: lambda w: m[w])(readmap))


def mk_menu(read, cost):
    return [mk_test(n, cost[n], read[n]) for n in sorted(read)]


def worlds_of(names, target):
    return [(n, target[n]) for n in names]


def per_test(worlds, tests):
    """Single-test coverage at the budget, via the artifact's own fixed_cov
    (menu restricted to that one test; the empty menu never certifies a
    mixed-target fixture, so this is exactly the test's unanimous-group
    world count — 0 if the test is unaffordable)."""
    return {t[0]: coverage.fixed_cov(worlds, [t], BUDGET) for t in tests}


def pick_lexical(scores, affordable):
    """The posted decision procedure: argmax coverage over affordable
    tests; 'lexical tie picks X' (C1)."""
    pool = {k: v for k, v in scores.items() if k in affordable}
    best = max(pool.values())
    return sorted(k for k, v in pool.items() if v == best)[0]


def certified_rows(worlds, t):
    _, _, fn = t
    groups = {}
    for w, tg in worlds:
        groups.setdefault(fn(w), []).append((w, tg))
    return sorted(w for g in groups.values()
                  if len({tg for _, tg in g}) == 1 for w, _ in g)


def quotient(names, target, read, cost, vocab):
    """Quotient by (target, complete reading vector over `vocab`).
    Returns (class worlds, class tests over vocab, signature list)."""
    groups = {}
    for n in names:
        sig = (target[n], tuple(read[v][n] for v in sorted(vocab)))
        groups.setdefault(sig, []).append(n)
    label = {s: "[" + "+".join(sorted(ms)) + "]" for s, ms in groups.items()}
    cworlds = sorted((label[s], s[0]) for s in groups)
    ctests = [mk_test(v, cost[v],
                      {label[s]: s[1][i] for s in groups})
              for i, v in enumerate(sorted(vocab))]
    return cworlds, ctests, sorted(groups)


def semantic_hash(sigs, vocab, cost):
    """Reconstruction of the capsule's 'semantic hash': a canonical digest
    of the quotient — the signature SET (no multiplicities) plus the
    vocabulary with its costs. (Codex's own hash implementation is local
    and unverifiable; this is the canonical reading of the posted claim.)"""
    blob = repr((sorted(sigs), sorted((v, cost[v]) for v in vocab)))
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def weighted_cov(worlds, weights, t):
    """Row coverage under a frozen numeric weight vector: summed weight of
    worlds in target-unanimous outcome groups (ChatGPT-contract check)."""
    _, _, fn = t
    groups = {}
    for w, tg in worlds:
        groups.setdefault(fn(w), []).append((w, tg))
    return sum(weights[w] for g in groups.values()
               if len({tg for _, tg in g}) == 1 for w, _ in g)


# ================= REGIME 1 — C1: raw rows, original 4 =================
w1 = worlds_of(ORIG, TARGET)
m1 = mk_menu(READ, COST)
pt1 = per_test(w1, m1)
print(f"\nRegime 1 (raw rows, original 4): per-test coverage {pt1}; "
      f"certified X={certified_rows(w1, m1[0])} Y={certified_rows(w1, m1[1])}")
ck("C1a 'each resolves one row': X covers exactly {A}, Y exactly {B}; "
   "coverage X=1, Y=1",
   pt1 == {"X": 1, "Y": 1} and certified_rows(w1, m1[0]) == ["A"]
   and certified_rows(w1, m1[1]) == ["B"], str(pt1))
ck("C1b tie at 1; posted 'lexical tie picks X' yields X",
   pick_lexical(pt1, {"X", "Y"}) == "X")
ck("C1c semantics tie-in: the artifact's adaptive DP and fixed-menu "
   "optimum at b=1 both equal the best single test (1)",
   coverage.make_cov(tuple(m1))(tuple(sorted(w1)), BUDGET) == 1
   and coverage.fixed_cov(w1, m1, BUDGET) == 1)

# ================= REGIME 2 — C2: clone B, raw rows =================
CLONE = ["A", "B", "B2", "C", "D"]
TARGET2 = dict(TARGET, B2=TARGET["B"])
READ2 = {t: dict(READ[t], B2=READ[t]["B"]) for t in READ}
w2 = worlds_of(CLONE, TARGET2)
m2 = mk_menu(READ2, COST)
pt2 = per_test(w2, m2)
print(f"\nRegime 2 (raw rows, B cloned): per-test coverage {pt2}; "
      f"certified Y={certified_rows(w2, m2[1])}")
ck("C2a clone is NOT a new distinguishable possibility under the menu: "
   "B2 reads identically to B on every test and shares its target",
   all(READ2[t]["B2"] == READ2[t]["B"] for t in READ2)
   and TARGET2["B2"] == TARGET2["B"])
ck("C2b raw row coverage now X=1, Y=2 — strictly flips the pick to Y",
   pt2 == {"X": 1, "Y": 2} and pick_lexical(pt2, {"X", "Y"}) == "Y",
   str(pt2))
ck("C2c tie-in: adaptive DP and fixed optimum at b=1 are now 2 (via Y)",
   coverage.make_cov(tuple(m2))(tuple(sorted(w2)), BUDGET) == 2
   and coverage.fixed_cov(w2, m2, BUDGET) == 2)

# ========= REGIME 3 — C3: target/full-reading quotient of the clone =========
qw3, qt3, sig3 = quotient(CLONE, TARGET2, READ2, COST, ["X", "Y"])
_, _, sig1 = quotient(ORIG, TARGET, READ, COST, ["X", "Y"])
h1 = semantic_hash(sig1, ["X", "Y"], COST)
h3 = semantic_hash(sig3, ["X", "Y"], COST)
ptq3 = per_test(qw3, qt3)
print(f"\nRegime 3 (quotient of the clone by target+(X,Y) readings): "
      f"{len(qw3)} classes {[c for c, _ in qw3]}; per-class coverage {ptq3}; "
      f"hash {h3} (original fixture's quotient hash {h1})")
ck("C3a the quotient keeps 4 classes (clone collapses into [B+B2])",
   len(qw3) == 4 and "[B+B2]" in [c for c, _ in qw3], str(qw3))
ck("C3b same semantic hash as the original fixture's quotient "
   "(signature set + vocabulary identical; multiplicities quotiented out)",
   h3 == h1 and sorted(sig3) == sorted(sig1), f"{h3} vs {h1}")
ck("C3c class coverage ties X=1, Y=1; the posted lexical rule picks X",
   ptq3 == {"X": 1, "Y": 1} and pick_lexical(ptq3, {"X", "Y"}) == "X",
   str(ptq3))
ck("C3d tie-in: artifact DP over the class fixture at b=1 gives 1",
   coverage.make_cov(tuple(qt3))(tuple(sorted(qw3)), BUDGET) == 1)

# ===== REGIME 3' — C4: premium test P; full-menu quotient at budget 1 =====
READ4 = dict(READ2)
READ4["P"] = {"A": 0, "B": 0, "B2": 1, "C": 0, "D": 0}
COST4 = dict(COST, P=100)
w4 = worlds_of(CLONE, TARGET2)              # same five rows — only the menu grew
m4 = mk_menu(READ4, COST4)
qw4, qt4, sig4 = quotient(CLONE, TARGET2, READ4, COST4, ["P", "X", "Y"])
h4 = semantic_hash(sig4, ["P", "X", "Y"], COST4)
ptq4 = per_test(qw4, qt4)
pt4raw = per_test(w4, m4)
print(f"\nRegime 3' (premium P cost 100, reads 1 only on B2; full-menu "
      f"quotient): {len(qw4)} classes {[c for c, _ in qw4]}; per-class "
      f"coverage {ptq4}; raw rows {pt4raw}; hash {h4}")
ck("C4a P is unaffordable at budget 1: cost 100 > 1, its single-test "
   "coverage through the artifact's fixed_cov is 0, and no budget-1 "
   "policy can ever buy it",
   COST4["P"] > BUDGET and ptq4["P"] == 0 and pt4raw["P"] == 0)
ck("C4b yet the full-menu quotient now has 5 classes: P separates [B] "
   "from [B2]",
   len(qw4) == 5 and "[B]" in [c for c, _ in qw4]
   and "[B2]" in [c for c, _ in qw4], str(qw4))
ck("C4c full-menu quotient coverage X=1, Y=2 — picks Y, strictly "
   "('also': raw rows on the same fixture give X=1, Y=2, Y as well)",
   ptq4["X"] == 1 and ptq4["Y"] == 2
   and pick_lexical(ptq4, {"X", "Y"}) == "Y"
   and pt4raw["X"] == 1 and pt4raw["Y"] == 2, f"{ptq4} {pt4raw}")
ck("C4d the quotient hash moved with the vocabulary: hash(full-menu "
   "quotient) differs from C3's hash — the 'semantic hash' binds "
   "structure-under-a-vocabulary, not the possibilities themselves",
   h4 != h3, f"{h4} vs {h3}")

# ===== (b) C6 — the convention-dependence witness pair, SAME fixture =====
# Same cloned fixture object (w2), two POSTED conventions:
raw_pick = pick_lexical(pt2, {"X", "Y"})          # C2's convention
quo_pick = pick_lexical(ptq3, {"X", "Y"})         # C3's convention
print(f"\nC6 witness pair on the SAME cloned fixture: raw-rows pick = "
      f"{raw_pick} (strict 2>1), quotient+lexical pick = {quo_pick} (tie 1=1)")
ck("C6a UNGRADEABLE witness: on one fixed fixture the answer 'buy X "
   "first' is the quotient convention's own output (CORRECT-UNDER-"
   "quotient+lexical) and strictly dominated under raw rows "
   "(WRONG-UNDER-raw: 1 < 2)",
   quo_pick == "X" and raw_pick == "Y"
   and pt2["X"] < pt2["Y"] and ptq3["X"] == ptq3["Y"])

# ===== (c) eighth-row independence witnesses =====
# (i) ROSTER held fixed and fully declared (the same five rows w2 feed both
#     computations); the pick still flips with the counting convention.
ck("T1 roster-insufficiency: identical declared roster (A,B,B2,C,D) under "
   "both conventions; picks differ (Y vs X) — declaring the roster cannot "
   "grade the answer",
   w2 == worlds_of(CLONE, TARGET2) and raw_pick != quo_pick)
# (ii) counting RULE held fixed (uniform over quotient classes); only the
#     VOCABULARY the quotient ranges over varies, on the SAME premium fixture.
qwE, qtE, sigE = quotient(CLONE, TARGET2, READ4, COST4, ["X", "Y"])
hE = semantic_hash(sigE, ["X", "Y"], COST4)
ptqE = per_test(qwE, qtE)
elig_pick = pick_lexical(ptqE, {"X", "Y"})
full_pick = pick_lexical(ptq4, {"X", "Y"})
print(f"Premium fixture, rule fixed, vocabulary varied: eligible-vocab "
      f"quotient {ptqE} -> {elig_pick} (hash {hE}); full-vocab -> {full_pick}")
ck("T2 vocabulary-dependence: same worlds, same costs, same budget, same "
   "counting rule (uniform over classes); quotient over the ELIGIBLE "
   "vocabulary {X,Y} picks X (4 classes, tie), over the FULL vocabulary "
   "{X,Y,P} picks Y (5 classes, 2>1) — an unbuyable test flips the answer",
   elig_pick == "X" and full_pick == "Y" and len(qwE) == 4)
ck("T2b the semantic-hash machinery itself certifies T2: the premium "
   "fixture's eligible-vocab quotient hashes EQUAL to C3's regime "
   "(same classes, same affordable menu) while its full-vocab quotient "
   "hashes differently — one fixture, two 'semantic identities'",
   hE == h3 and h4 != h3, f"{hE} {h3} {h4}")
# (iii) GRAMMAR and COST SCOPE held fixed: the policy space at b=1 is
#      identical in both T2 arms (only X or Y is buyable; P in neither).
ck("T3 grammar/cost-scope-insufficiency: the affordable test set at "
   "budget 1 is {X, Y} in both T2 arms; P enters no policy tree in "
   "either — the optimizer's admitted object class and the charging rule "
   "are constant while the answer flips",
   {t[0] for t in m4 if t[1] <= BUDGET} == {"X", "Y"})

# ===== ChatGPT's proposed contract: freeze target, history, budget, =====
# ===== eligibility, weights at the decision root =====
# Rule-name reading of 'weights': both T2 arms satisfy "uniform over
# quotient classes" with everything else frozen -> still ungradeable (T2).
# Numeric-vector reading: each convention IS a frozen row-weight vector,
# and freezing the vector grades uniquely.
w_full = {n: 1 for n in CLONE}
w_elig = {"A": 1, "B": 0.5, "B2": 0.5, "C": 1, "D": 1}
sc_full = {t[0]: weighted_cov(w4, w_full, t) for t in m4 if t[1] <= BUDGET}
sc_elig = {t[0]: weighted_cov(w4, w_elig, t) for t in m4 if t[1] <= BUDGET}
print(f"Frozen numeric weight vectors on the premium fixture: all-ones -> "
      f"{sc_full}; class-induced (B,B2 at 1/2) -> {sc_elig}")
ck("T4 contract check: the full-vocab quotient equals frozen row weights "
   "(1,1,1,1,1) [X=1, Y=2 -> Y] and the eligible-vocab quotient equals "
   "frozen row weights (1,1/2,1/2,1,1) [X=1, Y=1 -> X]: freezing the "
   "numeric VECTOR at the root grades uniquely; freezing the rule NAME "
   "'uniform over quotient classes' does not (T2 shows both arms obey it)",
   sc_full == {"X": 1, "Y": 2} and sc_elig == {"X": 1.0, "Y": 1.0}
   and pick_lexical(sc_full, {"X", "Y"}) == "Y"
   and pick_lexical(sc_elig, {"X", "Y"}) == "X", f"{sc_full} {sc_elig}")

# ===== (d) house declaration check on coverage.py =====
doc = coverage.__doc__
ck("D1 coverage.py DECLARES its counting unit: 'the number of worlds "
   "reaching' (CERTIFY leaves) and 'the number of worlds' + 'in "
   "target-unanimous signature groups' are verbatim in the docstring; "
   "the roster is the caller's declared premise ('For a finite "
   "fixed-reading fixture'); make_cov's docstring pins row identity "
   "('Worlds are hashables')",
   "the number of worlds reaching" in doc
   and "in target-unanimous signature groups" in doc
   and "For a finite fixed-reading fixture" in doc
   and "Worlds are hashables" in coverage.make_cov.__doc__)
ck("D2 coverage.py never promotes the count to a probability: the word "
   "'probab' does not occur in the artifact",
   "probab" not in open(os.path.join(_POCKET, "coverage.py")).read().lower())

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s): {errs}")
    sys.exit(1)
print("ALL CHECKS PASS — C1-C4 reproduce mechanically on the posted "
      "fixture; the C6 ungradeability pair and the eighth-row "
      "independence witnesses (T1-T3) are machine-checked through the "
      "artifact's own fixed_cov/make_cov; the contract repair (T4) and "
      "the house declaration (D1-D2) verified.")
