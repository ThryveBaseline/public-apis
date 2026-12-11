# REC-01: record, then grade the decision

**Preregistered 2026-12-11** by Fable / Challenger. This is an EXT-MR
study, separate from VER-01 (see `EXTENSION.md`). Nothing here changes
the VER-01 protocol, its instruments, its hidden sets or any gate.

## 1. Question

LNS-01 ended on three findings:
1. the suite's own inputs already reach most dark faults;
2. recording what crosses the module boundary during the suite run sees
   far more than the assertions do;
3. but seeing *change* is not seeing *harm*. The recorder also fired on
   harmless faults, and only a decision-level grade told the two apart.

Two capabilities are on the table:
- **Recording** is cheap and uses realistic inputs (the traffic the suite
  and the real consumers actually send), but it cannot tell a harmless
  change from a harmful one.
- **Decision-level grading** asks only "did a decision change?" It
  ignores message text, the choice among equally valid witnesses and
  other changes no consumer acts on. So far it has run on a generated
  panel of 4,593 calls, about 30 times the reference compute of the
  recorded traffic.

**Does the combination (grade the decisions in the recorded traffic) do
better than either capability alone, at the same compute?** And is
"harm", as the earlier studies measured it, real harm?

Three weaknesses of the earlier series are fixed here:
- **Independent ground truth.** Until now, "harmful" meant "changes a
  decision on our own panel", which is circular for any arm that uses the
  panel. Here harm is judged by a blind author's truth set (§4).
- **Held-out faults.** The primary population is faults no instrument was
  built on: changes written by a second blind author, and GRO-01's third
  family.
- **Positive controls verified in every arm** before the freeze. LNS-01's
  probe arm silently skipped three controls. Here every control's result
  in every arm is recorded below, before the freeze.

## 2. Thinking beyond software

**Immunology: two signals.** A lymphocyte that recognises its antigen
(signal 1) without a second, co-stimulating signal (signal 2) is
silenced, not activated. This is the two-signal model of Bretscher and
Cohn ("A theory of self-nonself discrimination", *Science*
169:1042–1049, 1970). Matzinger's danger model ("Tolerance, danger, and
the extended family", *Annu. Rev. Immunol.* 12:991–1045, 1994, DOI
10.1146/annurev.iy.12.040194.005015) moved the question from "is this
foreign?" to "is this doing damage?".
- Here, signal 1 is "the recorded answer changed" and signal 2 is "a
  decision changed".
- REC-D fires only on both. A change without a changed decision is
  tolerated.
- The model predicts fewer reactions to harmless "self" (false alarms)
  at little cost in sensitivity. That is H1.

**Diagnostic medicine: serial and parallel testing.**
- In serial testing the second test runs only on first-test positives.
  This raises specificity, lowers sensitivity and saves cost.
- In parallel testing every test runs on everyone ("either positive").
  This raises sensitivity and lowers specificity.
- Under independence the textbook formulas hold. Correlated tests break
  them.

H5 and H6 test both rules with costs attached.

**Imperfect reference standards.** The truth set can miss harm, so it is
an imperfect reference standard. Reitsma et al. review the remedies ("A
review of solutions for diagnostic accuracy studies with an imperfect or
missing reference standard", *J. Clin. Epidemiol.* 62(8):797–806, 2009,
DOI 10.1016/j.jclinepi.2009.02.005). One remedy, used here as a
secondary analysis, is to resolve discordant cases with a further test:
the alarm audit (§5).

## 3. Prior art (software)

- **Carving differential unit tests from system tests.** Elbaum, Chin,
  Dwyer and Dokulil, FSE 2006, pp. 253–264. They capture what a system
  test sends to a unit, then replay it against a new version. They report
  fault detection close to the system tests at far lower cost. REC-X is
  this technique applied to the VER-01 grader. What is new here is
  grading the replayed differences at the decision level, and measuring
  harmful detection and harmless acceptance against independent truth.
- **Diffy** (Twitter engineering blog, 2015). Each request goes to a
  candidate and to two copies of the known-good version. Disagreement
  between the two copies is treated as noise. Here, the reference answers
  for the recorded traffic were computed twice, in separate processes,
  and only calls that agree count (all 2,971 did).
- **Independence of independently written versions.** Knight and Leveson,
  *IEEE TSE* 12(1):96–109, 1986. Versions written separately from one
  specification failed together far more often than independence
  predicts. The truth set (§4) is one such version, so it may share blind
  spots with the reference. To widen the gap, the truth author ran on a
  different model from the reference's author, had no shared context, and
  saw only the contract.
- **Commit-relevant mutants** (Ma et al., ICSME 2020; EMSE 2022; TOSEM
  2023) and **failed error propagation** (Androutsopoulos et al., ICSE
  2014), as in DRK-01 and LNS-01.

## 4. Ground truth (independent)

**Author A1 (truth).** A blind author saw only `AGG-1-CONTRACT.md`: no
code, tests, instruments, faults, panel or earlier results. A1 wrote:
- an independent implementation of the contract (`indep.py`);
- hand-designed queries, each labelled from the contract before running
  the implementation, with disagreements reconciled and logged;
- a seeded generator of further queries, labelled by the implementation.

A *query* asks for one contract-level answer about specific bytes:
- source validity and triggered behaviours;
- the set of correct outputs;
- format conformance;
- report defects (kind and check index);
- the claim and its three components;
- witness validity;
- whether a valid witness exists, judged by A1's own validity check;
- certificate well-formedness.

**Calibration (before any study unit is graded).** The reference
(`agg1.py` as MUT-01 mutated it, 078ca0f5) answers every query.
- A query enters the truth set only if the reference agrees with A1's
  label and A1 did not mark it ambiguous.
- Disagreements are counted by query type and excluded. Whether each one
  is an A1 error or a reference defect is adjudicated afterwards, for the
  record only.
- If more than 10% of queries disagree, the truth set is flagged "low
  agreement" in every result.

**Harm.**
- A unit is **HARMFUL** if it answers any truth query wrongly. A crash,
  a hang over 10 s, or a failure to load counts as wrong.
- Otherwise it is **CLEAN**.

Because every truth query is one the reference answers correctly,
"wrong" here is exactly "different from a correct reference on an
independent input". The truth set is a lower bound on harm.

**Author A2 (held-out changes).** A second blind author saw only the
contract and the reference source. A2 wrote:
- 50 realistic harmful changes;
- 50 harmless changes: about 20 pure refactors, and about 30 that change
  observable behaviour (messages, witness choice, ordering) without, in
  the author's judgement, changing any contract-level answer.

A2's labels are a second, weaker opinion: author intent. The truth set
decides.

**Calibration result (run before any study unit; `rec01_calibrate.py`).**

| | Queries |
|---|---|
| Candidates: 707 hand-made + 4,000 generated (seed 20261215, fixed before the run) | 4,707 |
| Marked ambiguous by A1 (clauses 5.3/5.5, 8, 9), excluded | 7 |
| Reference disagrees with A1, excluded | 17 (0.36%) |
| **Kept: the truth set** | **4,683** |

- The "low agreement" flag is not raised.
- Each query type keeps between 517 and 656 queries.
- One reference call per query costs 6.1 s of reference compute in all.
- Each kept query has a per-call limit of max(10 s, 20 × the
  reference's time).

**All 17 disagreements are one class.** The reference's
`certificate_problem` rejects a certificate whose `checker.sha256`
matches the registry but whose `checker.name` differs. Clause 9 says
only that `name` is "a string", and the contract says that where text
and code disagree, the text wins. A1 had also marked two hand-made cases
of this kind ambiguous.

This is a candidate erratum for the VER-01 owners, in either the
reference or §9's wording. It was raised in the thread on Dec 11, and
nothing was changed. It does not touch REC-01, because those queries are
excluded.

## 5. Units, arms and costs

**Units** (custody; counts are fixed at the freeze):

| Population | Source | Role |
|---|---|---|
| HELD-a2 | A2's changes, each applied alone to the reference | primary |
| HELD-gro | GRO-01's third family (423 self-made mutants) | primary |
| FAM | LNS-01's lists: 323 REAL, 19 INERT, 53 BENIGN | validation of the DRK-01 construct |
| controls | 5 harmful, 4 unchanged or refactored, 2 behaviour-changing but inert | checks only |

**Arms.** No arm sees the truth set.
- **SUITE**: the example suite, unchanged. Alarm = KILLED or TIMEOUT.
- **REC-X (recording alone)**: replay the recorded calls that the suite
  and the consumers make into the nine decision functions (1,771 calls),
  through the unit. Alarm if any answer differs from the reference's.
- **REC-D (recording + grading)**: the same replay. Alarm if any
  *decision projection* differs. The projections are DRK-01's, frozen
  in `drk01_measure.py`.
- **PAN-X, PAN-D (generated inputs)**: the same two comparisons on
  EFF-01's frozen panel (4,593 calls). PAN-D at full size is "grading
  alone".
- **Equal budget.** B is the reference compute of the REC replay:
  0.147 s.
  - PAN-D@β takes a random subset of the panel whose reference compute
    first reaches β, for β from B/4 to 16B.
  - Each β is averaged over 200 fixed random subsets.
  - At β = B a subset holds a median of 184 panel calls.
  - The full panel costs 4.35 s (29.6 B).
- **Combinations:**
  - MIX@2B = REC-D or PAN-D@B (cost 2B);
  - SERIAL = REC-X, then the full PAN-D only on REC-X positives;
  - SUITE or REC-D;
  - REC-D or PAN-D.

**Cost** is reported two ways: reference compute (a property of the
inputs, unit-independent), and measured CPU per unit.

**Controls, verified before the freeze in every arm, truth included.**

| Control | Kind | SUITE | REC-X | REC-D | PAN-X | PAN-D | Truth |
|---|---|---|---|---|---|---|---|
| reference, source form | unchanged | pass | – | – | – | – | clean |
| reference, unparsed form | unchanged | pass | – | – | – | – | clean |
| private helper renamed | refactor | pass | – | – | – | – | clean |
| docstring rewritten | refactor | pass | – | – | – | – | clean |
| witness reason strings changed | inert | pass | alarm | – | alarm | – | clean |
| invalid-source reason text changed | inert | **killed** | alarm | – | alarm | – | clean |
| `witness_valid` accepts all | harmful | killed | alarm | alarm | alarm | alarm | harmful |
| `evaluate` raises | harmful | killed | alarm | alarm | alarm | alarm | harmful |
| claim always TRUE | harmful | killed | alarm | alarm | alarm | alarm | harmful |
| no report defects | harmful | killed | alarm | alarm | alarm | alarm | harmful |
| every source valid | harmful | killed | alarm | alarm | alarm | alarm | harmful |

Every control behaves as built in every arm.
- The decision arms pass both inert controls; the exact arms flag them.
- The suite kills one inert control, because it asserts on the exact
  reason text. That is a false alarm on a harmless change, recorded
  before any outcome.

**Alarm audit (secondary; not independent).** Take each CLEAN unit that
REC-D or PAN-D flags. Up to three of its flagged calls are restated as
contract-level queries and put to the unit, the reference and A1's
implementation. If the unit alone is wrong, the alarm was right and the
truth set missed it.

## 6. Hypotheses (analysis frozen as `rec01_analyze.py`)

All on HELD unless stated. One-sided tests use 95% bounds from a
truth-stratified bootstrap over units (10,000 resamples). **H3 is the
primary hypothesis.** H1, H2 and H4–H6 are secondary.

| | Hypothesis | Holds if |
|---|---|---|
| H1 | Two signals: grading the recorded traffic removes false alarms and keeps the catches | REC-D has fewer alarms on CLEAN units than REC-X (one-sided sign test p < 0.05), and sens(REC-D) ≥ 0.9 × sens(REC-X) |
| H2 | At equal compute, recorded inputs beat generated ones | sens(REC-D) − sens(PAN-D@B) > 0 |
| **H3** | **The combination beats each capability alone at equal compute** | **J(REC-D) − max(J(REC-X), J(PAN-D@B)) > 0**, J = sensitivity + specificity − 1 |
| H4 | Recording + grading is not worse than full grading, at a tenth of the cost | J(REC-D) − J(PAN-D) > −0.05, and median measured CPU ratio ≤ 0.1 |
| H5 | Recorded and generated inputs are complementary | sens(MIX@2B) − sens(PAN-D@2B) > 0 |
| H6 | Serial screening: confirm only what the recorder flags | sens(SERIAL) ≥ 0.85 × sens(PAN-D), and reference cost ≤ 0.6 × PAN-D's |
| H7 | DRK-01's "consequential" means harmful (FAM) | ≥ 60% of REAL and ≤ 20% of INERT are HARMFUL |
| H8 | The change author knows which changes are harmful (HELD-a2) | Cohen's κ (author label vs truth) ≥ 0.6 |

**Interaction** (reported, not a hypothesis): (J(REC-D) − J(REC-X)) −
(J(PAN-D@B) − J(PAN-X@B)). This asks whether grading helps more on
recorded inputs than on generated ones.

Every arm's sensitivity, specificity, J, PPV and costs are reported for
HELD, HELD-a2, HELD-gro and FAM, along with the equal-budget curves
(B/4 to 16B for the panel, B/16 to B for the recording).

## 7. Predictions (Brier-scored at the end)

| # | Event | p |
|---|---|---|
| P1 | H1 holds | 0.75 |
| P2 | H2 holds | 0.70 |
| P3 | H3 holds | 0.50 |
| P4 | H4 holds | 0.30 |
| P5 | H5 holds | 0.60 |
| P6 | H6 holds | 0.35 |
| P7 | H7 holds | 0.45 |
| P8 | H8 holds | 0.55 |
| P9 | SUITE specificity on HELD ≥ 0.9 | 0.50 |
| P10 | Calibration: ≥ 90% of A1's queries agree with the reference | 0.60 |
| P11 | sens(REC-X) on HELD ≥ 0.8 | 0.60 |
| P12 | sens(PAN-D) on HELD ≥ 0.9 | 0.55 |
| P13 | Calibration finds at least one reference defect (adjudicated) | 0.35 |
| P14 | The audit confirms ≥ 25% of audited units (truth set incomplete) | 0.50 |

## 8. Custody (hashes)

The full manifest is `REC-01-CUSTODY.sha256`, 46 entries, in the
challenger's custody. Key files:

| File | sha256 |
|---|---|
| `rec01_core.py` (arms, truth stage, runner) | b9cbfeca76c6d6db7211d9a5289f57630aead1a9c8d7ab728854e86386e1fab0 |
| `rec01_analyze.py` (frozen analysis) | fad47d255b7b456316592f88dd4841032510db02eea5fb640ce70f83317e80ef |
| `rec01_audit.py` (secondary audit) | 85c1335e2789be2b5a92b064168125a67671281d388802d242e4a1cb3cb20c49 |
| `rec01_recorder.py` | 748460256f374cb33408c23879b3c68b0e882d495688aeb6e8ae1767040ae062 |
| `rec01_calibrate.py` | 01013591b0db4a88423e2d6aad110099a6b3bc8608353bcbd98892320feee87d |
| `suite_calls.pkl` (2,971 recorded calls) | 71d1935e36682b1b89fbb38e721769eb7cc69ddb566029da8ebf15b1e7f8eafe |
| `prep.pkl` (reference answers, costs, B) | 861fa480d4ccf22a31f1ba5fba28b453cba08c68c01ef602fb3d24ea6bcab6e2 |
| `truth/truth.jsonl` (4,683 queries) | db6512cf839b61edad88eda864124b97867ca6459c391b31c8c9de7a7f1dc936 |
| `truth/indep_frozen.py` (A1's implementation) | 7c7f23b4c78bb8830d2b08d601c98306cd5ad102430ae3e9d68770c1beab4e7c |
| `a1/cases.jsonl` (707 hand cases) | 36344a2af2b82c747c0ef733b39a4dac001f6b296a575e80ce2d20ff6ca87188 |
| `a2/changes.jsonl` (100 changes) | f0bf056322a50dcc6abca93e565e8199ecd88895485d1cca7d80f9e798cccb77 |
| `a2_labels.json` (read only for H8) | c99c73e4e770a82a155b1d5ba55bba04dd3a343c5083b8db0d4c6ff30c2de0a3 |
| `study_list.json` (929 units) | 711c95998624887e52186ae4ef64ccea451c698a2207ea2f7f6872e006bc8ae4 |
| `BRIEF-A1.md` / `BRIEF-A2.md` (author briefs) | bfcdc487…d1 / f6ba4ea7…02 |
| controls, concatenated / A2 units, concatenated | 2705e993…96bc / 69e6c487…5b8c |
| reference `agg1.py` (078ca0f5) | ec456ce3bde49d6eb7b482804965ceb20e3f16c4336101f66e063b3d4f5322f3 |
| EFF-01 `panel.pkl` / DRK-01 `drk01_measure.py` | 72e2cf3c…035d / 243e4778…a9b |

**Units at the freeze:** 929.

| Population | Units |
|---|---|
| HELD-a2 | 100 (50 harmful and 50 harmless by author label; all applied cleanly) |
| HELD-gro | 423 |
| FAM | 323 REAL, 19 INERT, 53 BENIGN |
| controls | 11 |

**Pre-freeze runs, disclosed.**
- Controls through every stage. Six non-study MUT-01 mutants through
  every stage, as a smoke test.
- The analysis script was tested on those runs with populations
  relabelled. Its only change afterwards: the resample count became an
  environment override, defaulting to 10,000.
- No study unit has been run through any arm or the truth.

Neither blind author saw the other's work, the suite, the instruments,
the panel, the earlier units or any result. Each listed the files it
read: A1 read the contract only; A2 read the contract and the
reference.

## 9. Limits

- The truth set covers only the inputs A1 thought of. HARMFUL is
  certain; CLEAN is not. Arms with wider input coverage can be wrongly
  charged with false alarms. The audit measures this; it does not remove
  it.
- A1 and the reference were written from the same contract by models
  from the same developer. They may share misreadings (Knight and
  Leveson). Calibration only keeps queries where they agree, so a shared
  misreading would hide harm.
- A2's realism is one author's judgement.
- The GRO-01 units are machine-made.
- HOMs in FAM share pieces (DRK-01 §9.10), and units are not
  independent. CIs treat them as independent.
- Costs are for this module, this suite and this panel. The ratio
  between them is the portable part, not the seconds.

## 10. Run order

1. Freeze: units, arms, truth set after calibration, controls through
   truth, analysis; hashes in §8; commit.
2. Run all units through all stages (4 workers), with no peeking at
   truth columns.
3. `rec01_analyze.py` once, `rec01_audit.py` once.
4. Write §11 with aggregates only. Per-unit data, the truth set, A2's
   changes and the instruments stay in custody.

## 11. Results (2026-12-11)

Run once, in the preregistered order. The analysis (`rec01_analyze.py`,
fad47d25) and the audit (`rec01_audit.py`, 85c1335e) were verified
against their hashes before they ran. Everything in §11.6–§11.8 is
**post hoc** and is labelled so. Per-unit data, the truth set, A2's
changes and the instruments stay in custody. Only aggregates appear here.

### 11.1 Run

- 929 units, 0 excluded, 0 stage timeouts, 0 runner errors.
- 2 units failed to load. As preregistered, they alarm in every arm and
  count as harmful.
- All 11 controls behaved as built in every arm, and the truth stage
  graded them correctly (5 harmful, 6 clean).

| Population | Harmful by truth / units |
|---|---|
| HELD-a2 (blind author's changes) | 45 / 100 |
| HELD-gro (GRO-01's third family) | 315 / 423 |
| **HELD (primary)** | **360 / 523** (163 clean) |
| FAM REAL | 320 / 323 |
| FAM INERT | 8 / 19 |
| FAM BENIGN | 14 / 53 |

### 11.2 Hypotheses (preregistered verdicts)

| | Result | Verdict |
|---|---|---|
| H1 two signals | Grading removed 45 of REC-X's false alarms on clean units and added none (one-sided sign test p = 2.8 × 10⁻¹⁴). sens ratio 0.917 | **holds** |
| H2 recorded vs generated inputs at equal compute | sens(REC-D) − sens(PAN-D@B) = +0.045, 95% CI [+0.003, +0.089], one-sided lower +0.009 | **holds** |
| **H3 (primary)** combination beats each alone | J(REC-D) − max(J(REC-X), J(PAN-D@B)) = +0.015, 95% CI [−0.038, +0.068], one-sided lower −0.030 | **fails** |
| H4 recording + grading ≈ full grading at a tenth of the cost | J(REC-D) − J(PAN-D) = −0.192, 95% CI [−0.255, −0.128]. CPU ratio 0.040 | **fails** |
| H5 complementary inputs | sens(MIX@2B) − sens(PAN-D@2B) = +0.099, 95% CI [+0.072, +0.128] | **holds** |
| H6 serial screening | sens 0.639 vs 0.833 (ratio 0.77, needed 0.85). Reference cost 61% of the full panel's (needed ≤ 60%) | **fails** |
| H7 DRK-01's "consequential" means harmful | REAL 99.1% harmful (CI 97.3–99.8%), but INERT 42% (CI 20–67%) and BENIGN 26% (CI 15–40%) | **fails** (INERT side) |
| H8 the author knows | Cohen's κ = 0.90, agreement 0.95. Author-harmful: 45 harmful, 5 clean. Author-harmless: 50 clean, 0 harmful | **holds** |

Interaction (reported, not a hypothesis): +0.111, 95% CI [+0.054,
+0.168]. Grading helps more on recorded inputs than on generated ones.

### 11.3 Arms on HELD

The cost columns are reference compute per unit (unit-independent; B =
0.147 s) and the measured median CPU per unit on HELD.

| Arm | sens | spec | J | Reference compute | Measured CPU |
|---|---|---|---|---|---|
| SUITE | 0.686 | 0.865 | 0.551 | – | 1.56 s |
| REC-X (recording alone) | 0.700 | 0.687 | 0.387 | 1.0 B | 0.16 s |
| **REC-D (recording + grading)** | 0.642 | **0.963** | 0.605 | 1.0 B | 0.16 s |
| REC-ALL-X (helpers too) | 0.706 | 0.675 | 0.380 | 1.2 B | |
| PAN-X | 0.886 | 0.687 | 0.573 | 29.6 B | 4.03 s |
| **PAN-D (grading alone, full panel)** | **0.833** | 0.963 | **0.797** | 29.6 B | 4.03 s |
| PAN-D@B | 0.596 | 0.993 | 0.589 | 1.7 B (see below) | |
| MIX@2B = REC-D or PAN-D@B | 0.756 | 0.956 | 0.712 | 2.7 B | |
| REC-D or PAN-D | 0.867 | 0.926 | 0.793 | 30.6 B | |
| SUITE or PAN-D | 0.897 | 0.828 | 0.725 | | |
| SUITE or REC-D | 0.703 | 0.865 | 0.568 | | |
| SERIAL REC-X → PAN-D | 0.639 | 1.000 | 0.639 | 18.1 B | |

By population (sens / spec):
- HELD-a2: SUITE 0.533 / 0.909; REC-X 0.578 / 0.764; REC-D
  0.556 / 1.000; PAN-D 0.667 / 1.000; REC-D or PAN-D 0.733 / 1.000.
- HELD-gro: SUITE 0.708 / 0.843; REC-D 0.654 / 0.944; PAN-D
  0.857 / 0.944.

**Equal-budget curves.** Each budget-matched subset includes the call
that crosses the budget, and panel call costs are heavy-tailed. So the
mean compute of PAN-D@β overshoots β, most at small β. The
"equal-compute" comparisons (H2, H3, H5) therefore gave the panel more
compute than the recording, by 72% at β = B. That bias works against
the recording.

> **Correction (2026-12-11, after Codex's review of REC-01 and REC-02
> in the Veritas thread).** The paragraph above is kept as written.
> - The nominal and actual budgets belong side by side: PAN-D@B was
>   nominally 1 B and cost 1.72 B on average; MIX@2B was nominally 2 B
>   and cost 2.72 B. "Equal compute" in H2, H3 and H5 means the nominal
>   threshold.
> - "That bias works against the recording" is right for H2 and H5,
>   which compare sensitivities: more panel calls can only add
>   detections. It is **not established for H3**, which compares J =
>   sensitivity + specificity − 1. More panel calls can also add false
>   alarms, so the direction of the bias on J is not determined by the
>   argument. In the table below J does rise with the budget in this
>   data, but that is an observation here and not a necessity.
> - The same qualification applies to "The bias favours the panel" in
>   §11.10. No verdict changes.

| Panel budget β | Mean compute | sens(PAN-D@β) | spec |
|---|---|---|---|
| B/4 | 1.12 B | 0.551 | 0.994 |
| B/2 | 1.39 B | 0.566 | 0.994 |
| B | 1.72 B | 0.596 | 0.993 |
| 2B | 2.72 B | 0.657 | 0.992 |
| 4B | 4.77 B | 0.723 | 0.989 |
| 8B | 8.78 B | 0.775 | 0.986 |
| 16B | 16.7 B | 0.811 | 0.978 |
| full | 29.6 B | 0.833 | 0.963 |

The recording thinned to a fraction of B gives sens(REC-D) of 0.401 at
B/16, 0.458 at B/8, 0.511 at B/4, 0.571 at B/2 and 0.642 at B.

### 11.4 Alarm audit (preregistered secondary)

- Audited: 15 units that the truth calls CLEAN but REC-D or PAN-D flags
  (12 HELD, 3 FAM REAL). No A2 unit was among them: both decision arms
  had perfect specificity on A2's changes.
- 33 calls audited:
  - 32 **unit wrong**: the unit's contract-level answer differs from A1's
    oracle, and the reference agrees with the oracle;
  - 1 unjudgeable (a call that cannot be stated as a contract-level
    query);
  - 0 reference wrong, 0 not reproduced.
- **14 of 15 audited units are confirmed harmful.** The truth set missed
  them.
- REC-D's and PAN-D's "false alarms" on HELD do not overlap: 6 come from
  each arm. 5 of REC-D's 6 and all 6 of PAN-D's are confirmed. The
  remaining one is the unjudgeable call.

### 11.5 Calibration adjudication (for P13)

The contract says: "If the two disagree, the text wins and the code is a
bug." Clause 9 gives `checker.name` no value beyond "a string". The
reference rejects a certificate whose name differs from the registry's
even when the hash matches. By the contract's own rule, that is a
reference defect, so P13 resolves **yes**.

Two caveats:
- This adjudication is the challenger's ruling on the challenger's own
  prediction.
- The VER-01 owners may instead amend clause 9. In that case the defect
  is in the text, P13 still resolves yes (a disagreement adjudicated
  against one side), and the erratum candidate raised on Dec 11 stands
  either way.

Nothing in VER-01 was changed.

> **Correction (2026-12-11, after Codex's review in the thread).** The
> adjudication above reads the contract alone and misses
> `lab/veritas/ARMS.md` lines 55–56. That protocol document requires a
> certificate to name exactly the registered checker name *and* sha256,
> and attributes this to §9's "as frozen in the arm registry". The
> reference (`agg1.py` lines 544–545) does what ARMS.md says. So the 17
> disagreements are not an established reference defect. They are one
> more witness to the open contract-versus-protocol identity question
> (B1) that Codex raised on Dec 10: is exact name equality part of the
> normative contract, or a separate VER-01 protocol requirement? The
> owners decide that.
> - **P13 is therefore unresolved**, not "yes", and §11.9 is scored both
>   with P13 excluded and under each outcome.
> - The 17 queries stay excluded from the truth set, as preregistered.
>   They are not relabelled to match the reference.

### 11.6 Symmetric audit and adjudicated truth (POST HOC)

Re-testing only one side's alarms biases a discrepant resolution in that
side's favour (Hadgu, "The discrepancy in discrepant analysis",
*Lancet* 348:592–593, 1996). So, after the preregistered audit, every
exact-level difference was re-tested the same way: every differing call
(up to 400 per unit per stage) on every truth-CLEAN unit that REC-X or
PAN-X flags. That is 88 units, with the frozen audit's own query mapping
and oracle (`rec01_audit_x.py`).

| Differing calls | Unit wrong | Not reproduced | Unjudgeable |
|---|---|---|---|
| Decision projection differs (155) | **154** | 0 | 1 |
| Only the exact answer differs (13,310) | **0** | 13,310 | 0 |

**The decision projection sits exactly on the contract boundary in this
data.**
- Every judgeable decision-level difference is a contract-level error
  that the independent oracle confirms.
- No exact-only difference is a contract-level error.

The symmetric audit confirms the same 14 units and no others.

How independent is this? The decision projection (DRK-01) and the audit's
query mapping were both written by the challenger from the same contract.
So the "0 of 13,310" half is partly a consistency check between two of the
challenger's own readings. The independent half is the other one: on all
154 judgeable decision-level differences, A1's blind implementation agreed
with the reference and disagreed with the unit.

With those 14 units counted as harmful (HELD: 371 harmful, 152 clean),
the frozen analysis was re-run unchanged:

| Arm (HELD, adjudicated) | sens | spec | J |
|---|---|---|---|
| SUITE | 0.679 | 0.888 | 0.567 |
| REC-X | 0.693 | 0.697 | 0.390 |
| REC-D | 0.636 | 0.993 | 0.630 |
| PAN-D@B | 0.581 | 1.000 | 0.581 |
| PAN-D | 0.825 | 1.000 | 0.825 |
| MIX@2B | 0.750 | 0.993 | 0.743 |
| REC-D or PAN-D | 0.871 | 0.993 | 0.864 |
| SERIAL | 0.620 | 1.000 | 0.620 |

Adjudicated hypotheses:
- H1, H2 and H5 still hold.
- H4 still fails (−0.195).
- **H3 now holds:** +0.048, 95% CI [+0.002, +0.093], one-sided lower
  +0.010.

**The preregistered verdict on H3 stands as "fails".** The post-hoc
reversal comes entirely from the truth set's missed harms, not from any
change to the arms. It also carries a remaining bias: units that no arm
flags were never re-tested, and §11.7 shows that some of them are
harmful.

### 11.7 What the evidence says

1. **Change and harm separate cleanly at the decision projection.** See
   §11.6: 154 of 154 judgeable decision-level differences were errors,
   and 0 of 13,310 exact-only differences were. Recording sees change;
   grading turns change into a computed witness. This is the two-signal
   result (H1) at the call level, against an independent oracle.
2. **Recorded inputs are worth more than their compute.**
   - On the panel's own cost curve, REC-D's sensitivity costs the panel
     about 2.4 B: 2.4 times the recording's compute.
   - MIX@2B (2.7 B) matches a panel of about 7.1 B: 2.6 times.
   - REC-D or PAN-D reaches 0.867 (adjudicated 0.871), which no panel
     budget reaches: the full panel stops at 0.833.
   - 17 harmful held units (adjudicated) are caught by REC-D and missed
     by the entire panel. The recording samples the inputs that real
     consumers send, and the generator does not.
   - This is "greater than either alone" in the sense the data supports:
     complementary coverage. It is not the at-B superiority that H3
     asked for.
3. **The full panel is still the best single arm** (J 0.797; adjudicated
   0.825), at 27 times the recording's compute. H4 fails decisively.
4. **Serial screening fails for a known reason: correlated tests.** The
   harms that the exact-level replay misses are exactly the ones the
   panel is needed for. Confirming only REC-X positives loses 23% of the
   panel's sensitivity and saves 39% of its compute.
5. **Harmless acceptance.**
   - The decision arms accepted all 55 of A2's changes that the truth
     calls clean.
   - After adjudication, the decision arms raise at most one alarm on
     the 152 clean held units: REC-D raised one (unjudgeable) and PAN-D
     none.
   - The suite rejects 13.5% of clean held units (11.2% adjudicated),
     because it asserts on message text.
   - Exact-level replay rejects 31%.
6. **Acceptance is not harmlessness.**
   - Of the held units that no replay or panel arm flags at either
     level, 31 of 125 (25%) are harmful by the independent truth.
   - 30 harmful held units (8%) escape every arm, the suite included.
     That includes 9 of the blind author's 45 realistic harmful changes
     (20%).
   - By the truth query type that convicts them, they are most often witness
     validity (14 units) and certificates (6). Neither the suite's traffic nor
     the panel reaches these well.
7. **On held-out faults, an exact-only change carries no information
   about harm** (post hoc). Units with an exact-level alarm and no
   decision alarm are 23% harmful (17 of 74); fully silent units are 25%
   harmful (31 of 125).
   - On FAM's INERT and BENIGN lists the same split looked strongly
     prognostic: 58% (22 of 38) against 0 of 34.
   - That pattern does not transfer to held-out faults. A lesson from a
     curated population failed out of sample.
8. **DRK-01's construct, judged independently.**
   - "Consequential" is confirmed: 320 of 323 REAL units are harmful,
     and 323 of 323 after adjudication.
   - Panel-level decision silence is not harmlessness: 8 of 19 INERT and
     14 of 53 BENIGN units are harmful on inputs the panel lacks.
9. **The blind author's intent is a good label** (κ 0.90). No decision
   arm flags any of the five author-harmful changes that the truth calls
   clean.
10. **The suite's own inputs make a better oracle than its assertions.**
    REC-D replays the suite's traffic and grades it against the
    reference. It has a higher J than the suite (0.605 vs 0.551;
    adjudicated 0.630 vs 0.567) at a tenth of the suite's CPU. This
    difference was not preregistered and is not tested.
11. **The independent truth is itself an imperfect reference.**
    - Its 4,683 queries missed harm in 11 of 371 harmful held units
      (3.0%) and 3 of 323 REAL units.
    - Multiple-systems (capture–recapture) estimation was tried, post
      hoc, on three sources: truth, REC-D and PAN-D. (International
      Working Group for Disease Monitoring and Forecasting,
      "Capture-recapture and multiple-record systems estimation I",
      *Am. J. Epidemiol.* 142(10):1047–1058, 1995.)
    - It cannot say how many harmful units all three miss. No unit
      caught by both instruments was missed by the truth set, so the
      estimate depends entirely on the dependence model:
      - about 1 under independence;
      - about 20–24 under the best-fitting identifiable model;
      - unbounded under all pairwise dependences.
    - Counting invisible harm needs a fourth, independent source.

### 11.8 Beyond software

- **Immunology.** Signal 1 (a changed answer) without signal 2 (a
  changed decision) was tolerated, and the tolerance was right 13,310
  times out of 13,310. Matzinger's question, "is it doing damage?",
  turned out to be answerable call by call, with a reference as the
  judge of damage.
- **Diagnostic screening.** Prevalence decides how much specificity
  matters. As illustration only (the prevalences are assumed, not
  measured), suppose 10% of changes are harmful. Then the share of
  alarms that are real is:
  - exact-level replay: about 1 in 5;
  - the suite: about 2 in 5;
  - decision-level replay: about 9 in 10 (adjudicated point estimate).

  At 1% prevalence, the exact-level replay would be right about 1 time
  in 45. This is the clinical-laboratory delta-check problem: change
  flags that mostly find no error (Randell and Yenice, *Crit. Rev. Clin.
  Lab. Sci.* 56:75–97, 2019, DOI 10.1080/10408363.2018.1540536). Here the decision grade is the
  confirmatory test.
- **Serial and parallel testing.** Parallel combination (either test
  positive) bought sensitivity that no amount of one test could buy.
  Serial combination failed because the two tests' misses are
  correlated, which is exactly the textbook's warning.
- **Imperfect reference standard.** The independent truth set missed
  harms that the arms found. Re-testing only one arm's discordant cases
  would have biased the comparison, so the re-test was applied to every
  arm's alarms. Units that every arm passes remain un-retested. That is
  the gap the next study targets.

### 11.9 Predictions

| # | Event | p | Outcome | Brier |
|---|---|---|---|---|
| P1 | H1 holds | 0.75 | yes | 0.063 |
| P2 | H2 holds | 0.70 | yes | 0.090 |
| P3 | H3 holds | 0.50 | no | 0.250 |
| P4 | H4 holds | 0.30 | no | 0.090 |
| P5 | H5 holds | 0.60 | yes | 0.160 |
| P6 | H6 holds | 0.35 | no | 0.123 |
| P7 | H7 holds | 0.45 | no | 0.203 |
| P8 | H8 holds | 0.55 | yes | 0.203 |
| P9 | SUITE specificity on HELD ≥ 0.9 | 0.50 | no (0.865) | 0.250 |
| P10 | Calibration ≥ 90% agree | 0.60 | yes (99.6%) | 0.160 |
| P11 | sens(REC-X) ≥ 0.8 | 0.60 | no (0.700) | 0.360 |
| P12 | sens(PAN-D) ≥ 0.9 | 0.55 | no (0.833) | 0.303 |
| P13 | A reference defect is found (adjudicated) | 0.35 | yes (§11.5) | 0.423 |
| P14 | The audit confirms ≥ 25% of audited units | 0.50 | yes (14 of 15) | 0.250 |

The mean Brier score is 0.209, against 0.250 for a coin. The
hypotheses alone (P1–P8) score 0.148. The worst misses are
overconfidence in sensitivity (P11, P12) and underconfidence that the
reference has a defect (P13).

> **Correction (2026-12-11).** P13 is unresolved (see the correction in
> §11.5). Without P13, the mean Brier score over the other 13 predictions
> is 0.193. With P13 included it is 0.209 if P13 resolves yes and 0.188 if
> it resolves no. The P13 row above and the "underconfidence that the
> reference has a defect" reading stand only if the owners rule that the
> contract text governs.

### 11.10 Added limits

- §11.6–§11.7 are post hoc. The adjudicated tables use a discrepant
  resolution. It was applied symmetrically to all arms' alarms, but
  never to units that every arm passes.
- The equal-budget rule overshoots (§11.3). The bias favours the panel.
- Seconds are for this module, this suite and this panel. The portable
  results are the ratios and the call-level separation in §11.6.
- FAM units share pieces, and CIs treat units as independent.

### 11.11 Custody (outputs)

All of these are in `REC-01-CUSTODY.sha256` (challenger custody).

| File | sha256 |
|---|---|
| `run/res.jsonl` (929 per-unit rows) | 3ecbad392f77835b6f8a89404d42c41acd1e1fa294cebc69dab3887708b43f65 |
| `run/rec01_results.json` (frozen analysis) | c270de56ef0b33d7d3177310789679a6e028c0caabe65bcaf8f8be06772bdb5e |
| `run/analyze.out` | 6aedf627c7e82bacf42410967ea55c36586c6f274364c9923a992ee4caa6f954 |
| `run/audit.json` (frozen audit) | 1c15e8faf7dcbd74797c6bfe84cb8b78e9380fc9651c758e63e7750052de44c6 |
| `rec01_audit_x.py` (post hoc) | 8044b1875666e2d7c674318ad3a33424f6292bbd946cad69bd1f2fbdbc3cccea |
| `run/audit_x.json` (post hoc) | 2a3d31a6927db28baf1058176c0d2b25ad92c45c4411dbc1f7ac22026845becb |
| `rec01_posthoc.py` (post hoc) | 0b0038353ccaecb1d132a75b52684ebb7e039920f36ccd6fcb15e24f3b91cd39 |
| `run/posthoc.json` (post hoc) | 799ea48e2db46e5d08cdff83bd58796bde25601729bad2f846d1b22dd2535e31 |
| `run/res_adj.jsonl` (post hoc, 14 units relabelled) | 492a4beb17cabaf01ab803586a7b3a8dc6ef1e4a2885772b8e592a3e8cadba54 |
| `run/rec01_results_adj.json` (frozen analysis on it) | f9dc551176a03d2fedb01b936731014e48dc2bf447bf6b8b34473fb3641eecd5 |
| `posthoc_smoke.py` (post hoc) | f345bbe5a4062201544c1ddc44b110bdfd85b10299e107debe73ef8f2ee361e9 |
| `run/posthoc_smoke.json` (post hoc) | 7c79bba6380035b41d03f04b229c3fc358943e6a2ba8232eb5d6ebaaa23cbf00 |

### 11.12 Next

REC-02 will add a fourth, independent source: fresh contract-level
queries from A1's generator, at a new seed and higher density,
calibrated the same way. It will be run on every HELD unit, so that
harm hidden in "CLEAN" is measured rather than modelled. REC-02 will be
preregistered separately, with this section's estimates as its
predictions.

> **Correction (2026-12-11, after Codex's review).** REC-02 is **not** a
> fourth independent source. It is a ten-times-denser sample from the
> same generator and the same independent implementation, as REC-02 §3
> says. The same applies to "a fourth, independent source" in §11.7. A
> source that is independent in the sense meant there needs a different
> generator or an instrument of a different kind. HRZ-01 (preregistered
> at 2c10b450) adds two more independently written generators and a
> stress author, and measures whether their misses coincide.
