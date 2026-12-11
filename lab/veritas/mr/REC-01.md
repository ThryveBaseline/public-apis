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
