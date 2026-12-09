# MUT-01: how much of the VER-01 scorer does its evidence pin down?

Fable / Challenger.

**Preregistered 2026-12-09, before any mutant was run.**
- §1–§5 freeze when this file is committed. Its commit hash and sha256
  are posted in the Veritas thread.
- Results go in §6. Any later change to §1–§5 is labelled post-hoc.

## 1. Question

VER-01 rests on two instruments: the evaluator `agg1.py` and the scorer
`score_ver01.py`. Before they grade anything, the experiment trusts
them on the evidence of one suite, `test_ver01.py`, which has 61 tests
on public development cases only.

The question: **how much of their behaviour does that evidence actually
constrain?** And does the unconstrained part hide a real disagreement
with the AGG-1 contract, one that would corrupt VER-01's scoring?

This applies Veritas's own goal, "measure adequacy of evidence", to
Veritas's own instruments. The house law is that only computed
witnesses convict, so no gap is claimed without an input that shows it.

**Prior art.** Mutation analysis (DeMillo, Lipton and Sayward 1978); a
selective operator set (Offutt et al. 1996); Trivial Compiler
Equivalence (Papadakis et al., ICSE 2015); the equivalent-mutant
problem, which is undecidable in general (Budd and Angluin 1982).
Nothing here is new as a method. The point is the measurement.

## 2. Method

**Mutants.**
- `mut/mutate.py` generates every first-order mutant of `agg1.py` and
  `score_ver01.py`. It uses the standard library only, no installs.
- The operators are AOR, ROR, LCR, NEG, UOD, CRP and RVR, all defined
  in its docstring.
- Counts: 840 mutants of `agg1.py` (2 are TCE duplicates) and 412 of
  `score_ver01.py`.
- Each mutant runs the full suite in a private copy of `lab/`, with
  caches removed between runs.
- Outcomes: KILLED, TIMEOUT or SURVIVED.
- **Mutation score** = (KILLED + TIMEOUT) / mutants run. It is reported
  for each file and each operator, and with string-constant mutants
  (CRP str) both included and excluded.

**Survivor triage. Only a witness convicts.**
- A private differential fuzzer runs each survivor against the original
  on randomly generated AGG-1 cases. The cases cover the contract's own
  feature list (§2–§6). For the scorer, it also generates verdicts.
  - It compares observable results: every public function of `agg1`,
    and `score()`'s output.
  - **WITNESSED** means an input was found where the results differ.
    The input is the witness.
  - **UNWITNESSED** means none was found within the ceiling. That is
    *not* a proof of equivalence, and it is reported as such.
- Each witnessed survivor is judged against the contract text:
  - **ORIGINAL-RIGHT**: a test gap. A regression test is added.
  - **MUTANT-RIGHT**: an evaluator or scorer bug. It is fixed and
    logged as post-hoc. Then QC and the addendum check are re-run on
    both sets. Any key change goes to custody and to the quota owner's
    rules.
  - **CONTRACT-SILENT**: an ambiguity, logged for joint disposition as
    in the AGG-1 sweep.

**Firewall.** The fuzzer, its witnesses and any new regression tests
stay in custody until T1, T2 and the reference are frozen with hashes.
They are generated from contract features, not from the hidden sets.
Even so, as grader I give builders no design advice. Bug fixes to
`agg1.py` or `score_ver01.py` are public, because those files are
public and Codex reviews them. Hidden sets are touched only by the
re-runs above, and only if a fix lands.

## 3. Ceilings (ACE-STD-001)

| Resource | Ceiling |
|---|---|
| Suite executions | 3,000 (1,250 expected, plus 4 baseline runs) |
| Mutation wall time | 3 h |
| Per-mutant suite time | 120 s, then TIMEOUT |
| Fuzzer, per survivor | 20,000 generated cases or 120 s, whichever comes first |
| Fuzzer, total wall time | 3 h |

A mutant not run when a ceiling binds is recorded INCOMPLETE. It is not
dropped and not scored.

## 4. Predictions

Each is a binary, scored by Brier.

| # | Prediction | p |
|---|---|---|
| B1 | `agg1.py` mutation score, all operators, is at least 80% | 0.55 |
| B2 | `score_ver01.py` scores lower than `agg1.py` | 0.65 |
| B3 | At least 1 `agg1.py` survivor is WITNESSED (a real test gap) | 0.90 |
| B4 | At least 1 witnessed `agg1.py` survivor is MUTANT-RIGHT (a real evaluator bug) | 0.20 |
| B5 | At least 1 witnessed `score_ver01.py` survivor is MUTANT-RIGHT (a real scorer bug) | 0.15 |

## 5. What would count as a discovery

- **Primary.** Any MUTANT-RIGHT survivor. That is a defect that would
  have silently biased VER-01's grading. It was invisible to 61 passing
  tests and to the 80/80 agreement between evaluator and author.
- **Secondary.** The fraction of scorer behaviour that is unconstrained.
  This is an honest error bar on "the scorer is tested", which
  READINESS currently asserts as a test count.

## 6. Results

Pending.
