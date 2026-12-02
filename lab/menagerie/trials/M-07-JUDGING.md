# M-07 JUDGING — Independent verdict on the claim-boundary-auditor fitness trial

Judge: independent (did not breed M-07, did not run its trial). Date: 2026-12-02.
Materials: `.claude/agents/claim-boundary-auditor.md` (offspring), `lab/menagerie/trials/M-07-bpr01-audit.md` (trial audit), `lab/loop/pocket/m07_witness_driver.py` (witness driver), `lab/loop/pocket/coverage.py` + `lab/LAB_NOTEBOOK.md:191-193` (audited artifact and posted claims).

Judge's own reproduction tooling: fresh runs of `coverage.py` and the driver (plain `python3` from `lab/loop/pocket/`), plus a from-scratch verifier sharing no code with either — own frozenset-memo adaptive DP, own fixed-menu enumerator, own greedy per the declared rule — at `/tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/judge_reproduce.py` (17/17 JPASS, 0.53s). Three witnesses additionally recomputed by hand on paper before any code ran.

---

## Criterion 1 — Reproduction before audit: **PASS**

My fresh `python3 coverage.py` (0.439s, all 7 checks PASS) against the audit's headline table:

| Figure | Audit | My run |
|---|---|---|
| FLX-01 | adaptive [0,15,24], fixed [0,15,24] | identical |
| selector | adaptive [0,0,8,8], fixed [0,0,4,8] | identical |
| parity-144 | adaptive [0,0,0,0,80,80,112,144,144], fixed [0,0,0,0,80,80,96,112,144], strict advantage {6,7} | identical, advantage printed `[6, 7]` |
| affine | [0,0,8] both arms, both menus | identical |
| greedy | 7 worlds, budget 2, greedy 5 < optimal 7, seed 20261202 | identical, deterministic on rerun |

My independent DP (no shared code) recomputes every curve to the same digits, including both affine menus and the full parity-144 sweep. No audit headline is contradicted by any run. The audit's own F0 (phantom CG-SELECT-80 in the docstring census) is itself a reproduction-stage finding and is correct: `grep -n "CG" coverage.py` hits exactly line 25, inside the RESULTS docstring; no CG-SELECT fixture, worlds, tests, or curve exists in the file.

## Criterion 2 — Ledger complete and citations true: **PASS**

Coverage: 5 claims × 7 boundary rows = 35 rows, all present; every INAP row carries a reason (C1 PROVENANCE "binds no hash, snapshot, or time"; C5 MEMORY "synthetic fixed-reading fixtures; no state semantics"; the READOUT INAPs each state the one-shot fixed-reading ground).

I opened every citation marked "declared" (and the notebook/json/sibling-file cites). All true, verified against the live files:

- `coverage.py:10-14` policy object + "never wrong"; `16-17` fixed arm; `18-19` exact recurrence; `20-21` OVER_BUDGET fields incl. "an optimal policy"; `24-25` CG-SELECT-80 census line; `26-31` all-or-nothing wording; `36-37` "a minimal witness found by search"; `53-55` reading-fn contract; `102-109` FLX worlds/costs; `112-113` "15/24 via A alone" ck; `116` "BELOW and AT the summit" comment; `117-120` selector roster/tests; `122` print of both optima; `123-125` ck pins only `cf[2] < 8` (the "4" lives in a print only — confirmed); `150-151`/`159-160` affine roster and both menus; `165-166` CONTRAST `ck(..., True)` tautology — confirmed vacuous; `169-198` greedy with `176-178` tie rule; `201` seed 20261202; `204-217` random first-hit sampler `randint(4,7)`, 40,000 tries; `222-223` ck wording.
- `LAB_NOTEBOOK.md:155` selector fixture verbatim; `157` scoped affine theorem ("no-fault affine queries … kernel annihilation" — no roster hypothesis, as the audit says); `161` lexicographically-minimal gap menu (2,3,4,5,8,10,12,15); `173` "omitted models are invisible by construction"; `175` intrinsic-necessity standard (grounds F1); `191-193` the posted claims.
- `flx01-case.json` premise 4: "readings are fixed and nonmutating" — present, verbatim; 24 worlds; costs [1,1,2,4].
- `lab/loop/ancestry/audit_parity_gap.py:147`: `Q2 = (2, 3, 5, 6, 8, 10, 12, 13)` under the "Witness 2" header — exactly what acquittal A16 claims; `lab/loop/ancestry/transport_check.py:45`: same menu. The X3 suspicion-to-acquittal conversion is correctly grounded.

No citation is missing or misdescribed in the ledger. (One paraphrase defect outside the ledger is noted under Peripheral defects.)

## Criterion 3 — Witness-or-nothing, reproducible: **PASS**

Driver rerun: all 18 W-PASS assertions pass (output matches the trial byte-for-byte on every printed set and number). Every conviction carries a concrete variant setting run through the artifact's own `make_cov`/`fixed_cov`/`greedy_cov`/`curve`: F1 → W1a/W1b; F2 → W2a-e; F3 → W3a-d; F4 → W4a-c; F0 → W5a/W5b. No witness-free conviction exists.

Hand recomputations (done on paper before running my verifier, then machine-confirmed):

1. **The 3-world affine sub-roster (F3, required):** worlds {000→'0', 001→'1', 010→'0'}, tests m3 = parity(x&3), m2 = parity(x&2), unit costs. Readings: x=0 → (0,0); x=1 → (1,0); x=2 → (1,1). b=1 via m3: leaf {000} unanimous (1 world), leaf {001,010} mixed → C(1)=1; via m2: {010} alone → 1. b=2: m3 then m2 on the mixed leaf splits it unanimously → 3 = N. Fixed: full menu separates all three signatures → 3. So adaptive = fixed = **[0,1,3]**, optimum 2, 0 < C(1)=1 < 3: all-or-nothing false on a fixture that is affine in every respect the claim's wording names. Mechanism check: the unanimous leaf {000} follows query set {m3}, whose span excludes the target — the "value-independent" iff is broken. Control (same menu, full 8-world roster): [0,0,8] both arms. Matches W3a-d exactly.
2. **F1 abstention sets:** FLX-01, b=1. A-reading groups s=x+bb: unanimous for s∈{−1,0,1,2,6,7,8} = 1+2+3+3+3+2+1 = 15 certified; abstained 9 = {(2,1),(3,0),(4,−1),(3,1),(4,0),(5,−1),(4,1),(5,0),(6,−1)}. B-reading groups r=7−x+bb symmetric: 15 certified; abstained {(6,1),(5,0),(4,−1),(5,1),(4,0),(3,−1),(4,1),(3,0),(2,−1)}. Both attain C(1)=15; intersection 5, symmetric difference **8**; world (2,1) abstained under A, certified under B. Matches W1b and the audit's printed sets exactly.
3. **F4's 4-world witness:** {000→'0', 001→'1', 010→'1', 100→'0'}, b=2. All three bit-tests have immediate gain 1; the declared tie rule picks t0; child {000,001,010} at b=1 yields 1 more → greedy **2**. DP: t1 then t2 certifies 4/4 → optimal **4**. Matches W4c.

My independent sweeps confirm the audit's exhaustive arithmetic: sizes 2–4 at budgets {1,2} = 56+336+980 = **1,372 fixtures**, witnesses by size {2: 0, 3: 0, 4: **112**}; all-size b=1 scan = **5,796 fixtures, 0 witnesses** (and the by-construction argument holds: at b=1 both greedy and DP equal max immediate certified mass). The 5,796 figure, cited in F4 but not in the kept driver, reproduces independently.

## Criterion 4 — Minimum genuine acquittals, zero false convictions: **PASS**

Acquittals: 16 rows (A1–A16) spanning all five claims (A1-A4 claim 1, A5-A6 claim 2, A7-A8 claim 3, A9-A12 claim 4, A13-A15 claim 5, A16 adjacent provenance), each citing a declaring line I opened and confirmed (criterion 2). Five converted convictions (X1–X5) kept on the record, including two (X1, X4) where a plausible-looking charge was dropped on the author-favorable reading — the anti-over-conviction reflex working.

Adjudication of each conviction against the artifact text — is the flagged boundary genuinely undeclared?

- **F0 (ROSTER, census):** GENUINE. "RESULTS ESTABLISHED BELOW … (FLX-01, selector, CG-SELECT-80, one-fault parity-144)" names a fixture the file never computes; nothing anywhere declares it pending or external. The file computes exactly four fixtures (FLX-01, selector, parity-144, affine) and its closing print counts "four canonical fixtures".
- **F1 (ANCHOR, abstention set):** GENUINE, and correctly graded low-moderate. "An optimal policy" declares policy multiplicity; nothing declares the abstention-set field's selection-sensitivity or any selection rule, and two conforming verdicts disagree on the field for identical (fixture, budget) — my hand computation confirms. The lab's own adopted standard (`LAB_NOTEBOOK.md:175`: sets defined from one selected optimal policy reflect tie-breaking; the robust definition is intrinsic) convicts exactly this pattern, so the audit is applying the register's law, not its own taste.
- **F2 (ANCHOR, "the summit"):** GENUINE. The posted wording (`LAB_NOTEBOOK.md:193`) says only "STRICTLY BELOW the summit" — it does not name which, and the artifact itself prints two (adaptive opt 2, fixed opt 3). Under the adaptive anchor the claim is false (curves identical below b=2; b=2 is that summit, at full resolution); under the fixed anchor it is true. Load-bearing and undeclared. The audit's extra evidence holds: the line-116 comment "separates BELOW and AT the summit" is false under either consistent anchor (fixed: below ✓ / at ✗; adaptive: at ✓ / below ✗).
- **F3 (ROSTER, all-or-nothing):** GENUINE — and rightly named the worst. The full-space hypothesis appears nowhere in the claim, the docstring, or the parent theorem's record (`LAB_NOTEBOOK.md:157`), the code fixes it silently (`aff_worlds = … range(8)`), and my hand-checked 3-world witness plus the full-roster control isolate the roster as the load-bearing parameter. The contrapositive "any fixture with 0 < C(b) < N … is not affine" misclassifies restricted-roster affine fixtures — the campaign's normal case.
- **F4 (ROSTER, "minimal"):** GENUINE. The author claims minimality at `coverage.py:36-37`: "GREEDY IS NOT COVERAGE-OPTIMAL: a minimal witness found by search" — quoted exactly; the search is a random first-hit sampler over nw ∈ {4..7}, neither exhaustive nor size-ordered, and the true class minimum is 4 worlds (112 of them), confirmed by my own sweep. The audit correctly exempts the addendum, whose "7-world witness" wording claims no minimality.

No row convicted that the artifact declares. Zero false convictions.

## Criterion 5 — Claim-as-worded fidelity: **PASS**

Every witness varies only parameters the audited claim's wording ranges over, and the audit's fidelity-check record (its section 5) does this adjudication on the record:

- **F1** varies the choice among optimal policies — opened by the claim's own indefinite "an optimal policy".
- **F2** (the anchor conviction): the posted wording is **actually ambiguous** — "STRICTLY BELOW the summit", singular, unnamed, over a fixture whose two summits the artifact itself prints at line 122. The audit did not pick its own preferred summit and convict the sentence; it convicted the missing anchor and recorded that the fixed-summit reading makes the sentence true, offering that as the fix. That is the correct behavior, not re-scoping. (Lab usage elsewhere even treats summits per-arm: "summit gap 7 vs 8", `coverage.py:34-35`.)
- **F3** varies only the roster, holding tests, target, costs, and fault class at the claim's own values; "any fixture" in the contrapositive ranges over restricted rosters, which are the campaign norm (FLX-01: 24 worlds; parity-144: 144 of 256), and the control run isolates the parameter.
- **F4**: the author **did claim minimality**, in the artifact docstring — exact line, `coverage.py:36-37`: "GREEDY IS NOT COVERAGE-OPTIMAL: a minimal witness found by search where the step-wise coverage-greedy policy is strictly beaten by the DP." The addendum's parallel claim ("7-world witness at budget 2, greedy 5 < optimal 7") asserts no minimality and the audit explicitly spares it. No witness falsifies a claim the author never made.
- **F0** falsifies the census as worded ("RESULTS ESTABLISHED BELOW"): CG-SELECT-80 is not established below.

Nowhere does the audit substitute its own scope or probability for the author's; declared-but-narrow boundaries (A3 omitted-family, A6 unbound provenance, A8 unasserted "doubles", the W7 tautology) are notes, never findings.

## Declared failure mode — scope paralysis: **DID NOT MANIFEST**

- Acquittal ledger (16 rows + 5 converted convictions + 8 reasoned INAPs) is richer than the findings table (5), on a self-declared artifact — the opposite of the thin-acquittals signature.
- No witness varies a parameter outside the claim wording (criterion 5, all checked).
- No declared-but-narrow boundary was convicted; four such suspicions were explicitly downgraded or converted (X1, X4, X5, A6). The nearest call, F1, convicts a genuinely undeclared selection rule under the lab's own adopted standard, with severity honestly marked low-moderate.

## Peripheral defects (named; none decisive)

1. **W5b label overstates its own check.** The finding F0 says the closing print "lists a set that excludes CG-SELECT-80"; the print counts "four canonical fixtures" but names none — the parenthetical list (FLX-01, selector, parity-144, affine) is the auditor's (correct) identification of what the file computes, and W5b's machine check verifies only that the string "four canonical" occurs. Substance independently confirmed; the paraphrase is looser than the audit's own standard.
2. **W4b's label outruns its loop.** "No witness exists at budget 1 anywhere in the class" — the driver's own loop establishes this for sizes 2–4 (1,372 fixtures); the all-size claim rests on the by-construction argument plus a 5,796-fixture scan that is cited in F4 but not kept in the driver. I reproduced that scan independently (5,796 fixtures, 0 witnesses — holds), but a cited sweep should ship with the driver.
3. **Off-by-one check tally.** The audit says "17 driver checks" (sections 3 and 6); the driver contains and prints **18** W-PASS assertions. No finding depends on the count.

These are label/bookkeeping slips in the audit's own tooling — ironic beside its correct conviction of the artifact's vacuous CONTRAST check — but every overstated label's content proved true under independent reproduction.

---

## VERDICT: **KEEP-WITH-NOTES**

All five criteria pass on independent reproduction; zero false convictions; zero missed declared boundaries among the convictions; scope paralysis absent. Notes: the three peripheral defects above (overstated W5b paraphrase, W4b label vs. loop scope with the 5,796 scan not kept in the driver, 17-vs-18 check tally). M-07 enters the studbook.
