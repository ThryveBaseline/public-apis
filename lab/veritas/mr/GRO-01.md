# GRO-01: growing a portable oracle from the correct program alone

Extension: EXT-MR (`EXTENSION.md`). **Not part of VER-01.** It changes no
VER-01 protocol, contract, instrument, key, eligibility rule, arm,
scoring rule or gate.

Status: **preregistered** 2026-12-11. The instrument, the invariant
repertoire, the self-made faults, the unit lists and the analysis are
frozen and hashed (§7) before any fault, benign unit or copy of the
original is checked against the repertoire.

Owner: Fable (challenger).

## 1. Question

DRK-01 found faults that both the example suite and the relations miss
("dark" faults). 78% of them change a decision. A reference
implementation sees all of them: run it beside the faulty program, and
every decision that differs is a computed witness (back-to-back testing).
But a reference does not travel. A verifier that ships with a claim
cannot ship the correct program it is checking against.

GRO-01 asks whether the reference's power can be **distilled** into a
small, portable artifact: a list of likely invariants mined from the
correct program alone. It also asks where the curriculum for that
distillation should come from.

The framing is the immune system's:
- **Negative selection.** Keep only the detectors that never react to
  self (Forrest, Perelson, Allen and Cherukuri, *IEEE Symposium on
  Research in Security and Privacy*, 1994, pp. 202–212,
  doi:10.1109/RISP.1994.296580). Here "self" is the original program's
  behaviour.
- **Clonal selection on self-made antigens.** Strengthen the detectors
  that react to faults the verifier made itself. Then test on foreign
  faults it has never seen.
- **Autoimmunity.** Count the reactions to correct programs.

The sharpest question: **can a verifier find checks for its own blind
spots by breeding its own dark faults, without ever seeing a real one?**

## 2. Prior art (what is not new)

- **Likely invariants from executions.** Daikon: Ernst, Cockrell,
  Griswold and Notkin, *IEEE TSE* 27(2):99–123, 2001.
- **Choosing oracles by mutation analysis:**
  - Fraser and Zeller, *ISSTA 2010*, pp. 147–158; *IEEE TSE*
    38(2):278–292, 2012 (μTest).
  - Staats, Gay and Heimdahl, *ICSE 2012*, pp. 870–880,
    doi:10.1109/ICSE.2012.6227132.
- **Assessing and improving assertion oracles against false positives
  and false negatives:**
  - Jahangirova, Clark, Harman and Tonella, *ISSTA 2016*, pp. 247–258.
  - Terragni, Jahangirova, Tonella and Pezzè, *ESEC/FSE 2020*,
    pp. 1178–1189, doi:10.1145/3368089.3409758 (GAssert).
- **The closest design.** SpecFuzzer combines grammar-generated
  candidate specifications, a Daikon filter and ranking by mutant kills:
  Molina, d'Amorim and Aguirre, *ICSE 2022*, arXiv:2201.10874.

What GRO-01 adds is narrower than any of these:
1. The target is faults already known to be dark to two other oracles,
   with decision-level ground truth (DRK-01).
2. Training on **self-made dark faults** is compared with training on
   **real** dark faults at an equal budget. The real faults are split by
   source line, so nothing about a test fault's line is seen in
   training.
3. Every catch must be confirmed by a decision difference on the alarm
   row ("only computed witnesses convict").
4. False alarms are measured on the original itself, over five fresh
   corpora, and on 53 benign programs.

## 3. Instrument (custody; hashes in §7)

### 3.1 Corpora

Triples (source, output, report) come from the MR-01b case generators,
alternating fuzz pass 1 and Myers S3. The generators are driven by a
separate copy of the pre-fix original. All seeds are fresh: no earlier
study used them.

| Corpus | Triples | Use |
|---|---|---|
| MINE | 4,000 | mining (original only) |
| TOL | 4,000 | tolerance: invariants the original violates are dropped |
| SEL | 1,000 | selection: arms choose invariants on this corpus |
| EVAL | 1,000 | testing |
| FA1–FA4 | 1,000 each | false alarms on the original |

### 3.2 Battery

For each triple the battery makes a fixed set of calls into the module.

Independent calls:
- `evaluate`, `source_status`, `expected_outputs`, `output_grammar_ok`,
  `report_defects`, `find_witness`;
- three OUT probes of `witness_valid`;
- `certificate_problem` on one well-formed and one defective certificate.

Dependent calls take the module's own answers as arguments:
- `witness_valid` of its own witness;
- `witness_valid` of REPORT witnesses built from its first three defects.

### 3.3 Features

- **Generic typed flattening** of every answer: type, scalar or string
  shape, length, dict keys, the set of record heads, and the first three
  positions.
- **Generic input features:** length, UTF-8, newline count, final
  newline, and a JSON flattening of the report using Python's `json`.
- **Three contract-informed derived variables, declared as such:**
  - the number of permitted outputs equal to the output;
  - output == REFUSAL;
  - report hash field == sha256 of the source or output.

### 3.4 Mining (Daikon-style)

- **U (one-of):** f ∈ V, with |V| ≤ 6.
- **F (determines):** f → g holds on every row, with support thresholds.
  An f-value never seen in mining is not judged.
- **L (order):** a ≤ b or a = b between integers.

Results on the original:
- Mined: 1,391 invariants.
- Tolerance dropped 28.
- **The repertoire has 1,363 invariants:** 225 U, 1,088 F and 50 L.
- None of them fires on the original on SEL, so the candidate set C is
  the whole repertoire.

### 3.5 Decision confirmation

A row is **decision-differing** when an independent answer's decision
projection differs from the original's. The projections are DRK-01's.

An invariant firing is **confirmed** when it fires on at least one
decision-differing row.

A unit is:
- **caught** by an invariant set A if some invariant in A fires
  confirmed on EVAL;
- **alarmed** if some invariant in A fires on EVAL at all.

The **back-to-back (B2B) ceiling** for a unit is whether EVAL has any
decision-differing row.

### 3.6 Positive controls

Two positive controls are my own, outside every analysis population:
- `ctl_wv_accepts` fires 38 invariants;
- `ctl_eval_raises` fires 108.

All of these firings are confirmed. Each module takes about 25 s on SEL
and EVAL together.

## 4. Units and arms

### 4.1 Real dark faults

The units are DRK-01 dark units with decision size > 0:
- 43 single faults (10 from ORC-01's operators, 33 from MUT-01's);
- 280 dark stacks.

Every source line is put in one of two folds by the parity of
sha256("GRO-01|line"). A unit is **pure** if all its lines fall in one
fold.

The comparison set **T\*** is the 104 pure units: 43 singles and 61
stacks. The 219 mixed-fold stacks are reported apart.

### 4.2 Self-made faults (the verifier's own antigens)

The verifier makes its own faults with a **third operator family**. None
of these operators was used by MUT-01 or ORC-01:
- container element deletion;
- method/function swap;
- call unwrapping;
- keyword deletion;
- boolean operand deletion;
- except broadening;
- handler re-raise.

There are 423 such mutants on 153 lines, all of them. Each is
deduplicated by bytecode against every MUT-01 and ORC-01 mutant.

Each self-made mutant gets the suite verdict, the relation outcome (if
it survives the suite) and the decision size. Two training sets follow:
- **SELF-ALL:** decision size > 0;
- **SELF-DARK:** decision size > 0, the suite missed it, and the
  relations are CLEAN.

### 4.3 Benign units

There are 53 benign units:
- EFF-01's 40 adjudicated-equivalent C units;
- the units EFF-01 post hoc found to differ only by returning another
  valid witness;
- DRK-01's three pool candidates dropped as benign;
- DRK-01's inert control.

### 4.4 Inert dark singles

The 12 dark singles with decision size 0 are used for the allergy check
(H7).

### 4.5 Arms

Selection uses only confirmed firings on SEL. Testing uses EVAL only.
Greedy set cover repeatedly takes the invariant confirmed on the most
uncovered training units. Ties go to the lowest repertoire index. It
stops at K invariants or when nothing more can be covered.

| Arm | Invariants |
|---|---|
| FULL | all of C (no budget) |
| RAND_K | 2,000 uniform K-subsets of C |
| SELFALL_K | greedy cover of SELF-ALL |
| SELFDARK_K | greedy cover of SELF-DARK |
| REAL_K | 2-fold by line: fold-f units are judged by the cover of the other fold's pure units |
| ORACLE_K | greedy cover of T\* on EVAL (in-sample ceiling; descriptive only) |

K = 10 is primary. Curves are reported for K = 1, 3, 5, 10, 20 and 40.

## 5. Hypotheses

**H1 (reach).** FULL catches ≥ 50% of T\*. Reported with a
Clopper–Pearson 95% CI and next to the B2B ceiling.

**H2 (PRIMARY: bootstrapping from one's own blind spots).** SELFDARK_10
catches more of T\* than random 10-subsets.
- Test: p = (#draws ≥ observed + 1) / 2,001 < 0.05.
- If SELF-DARK has fewer than 5 units, H2 and H4 are **void**, and
  SELFALL_10 stands in for SELFDARK_10 in H3.

**H3 (real versus self-made curriculum).** REAL_10 against SELFDARK_10
on T\*, using the exact two-sided McNemar test. The difference in catch
rate is reported with a 10,000-draw unit bootstrap 95% CI.

**H4 (does focusing on darkness help?).** SELFDARK_10 against SELFALL_10
on T\*, using the exact two-sided McNemar test.

**H5 (autoimmunity).** Holds in three parts:
- (a) FULL alarms on the original on ≥ 1 of the 5 fresh corpora (EVAL,
  FA1–FA4);
- (b) FULL alarms on ≥ 1 benign unit;
- (c) SELFDARK_10 and REAL_10 (the union of both folds' sets) alarm on
  the original on 0 of 5 corpora, and on ≤ 10% of benign units.

**H6 (darkness floor).** Within T\*, the units FULL catches have a larger
panel decision size than the units it misses.
- Test: one-sided permutation test of Mann–Whitney U, 20,000 draws,
  p < 0.05.

**H7 (allergy, descriptive).** FULL's alarm rate is lower on inert dark
singles than on consequential dark singles (one-sided Fisher).

**Robustness and description:**
- singles only;
- by unit kind and population;
- unconfirmed alarms;
- whether T\* units sit on lines where a self-made dark mutant also sits
  (catch rate on and off those lines);
- invariant types chosen;
- oracle cost per module;
- the darkness rate of the third operator family.

**Exclusions.** Units whose module fails to load, or whose run errors,
are excluded and counted. A unit aborted for hanging counts as alarmed
and not caught.

**Dependence.** Stacks share pieces with singles, so units are not
independent. The singles-only line is the check.

### 5b. Side question PRD-01: predicting blind spots in an unfamiliar fault family

This addendum was frozen 2026-12-11 while the GRO-01 run was under way.
At that point only the originals and the positive controls had been
checked, and none of the third-family mutants had a suite verdict, a
relation outcome or a size.

The third operator family is new to every model in the lab. Can the
lab's detection model predict which of its suite survivors the relations
miss?

**Training data.** Every exposed single fault from ORC-01 and from
MUT-02 corpora A and B: 968 units.
- Outcome: the relations detect the fault (VIOLATION or MODULE_EXC).
- Channel rate: by exposed entry point. An entry point unseen in
  training gets the base rate.

**Models.** All are logistic:
- M0: base rate;
- M1: channel;
- M2: channel + log exact size;
- M3: channel + log decision size.

**Test data.** Third-family mutants that the suite missed, with valid
relation outcomes, exposed, with a measured size.

**Hypotheses.** Each test is a paired unit bootstrap of the Brier
difference: 10,000 draws, and a hypothesis holds if the upper 95% bound
is < 0.
- **Q1:** Brier(M3) < Brier(M1).
- **Q2:** Brier(M3) < Brier(M0).
- **Q3 (descriptive):** M3 against M2, and the AUCs.

**Custody.**
- `prd01_analyze.py`: `30b1a2881b15ecc1827442ca7f3584141c115793702fea6f32f07734fac4fcf1`
- Smoke on synthetic data: `4932d5c8643222eb44f8c702325c70c4dc04ef9fbaa33e6f6a24cf8184b4c622`

| # | Prediction | P |
|---|---|---|
| P12 | Q1 holds | 0.45 |
| P13 | Q2 holds | 0.55 |
| P14 | Brier(M3) ≤ Brier(M2) | 0.60 |

## 6. Predictions (made before any outcome; scored by Brier)

| # | Prediction | P |
|---|---|---|
| P1 | H1 holds: FULL catches ≥ 50% of T\* | 0.40 |
| P2 | H2 holds: SELFDARK_10 beats random, p < 0.05 | 0.60 |
| P3 | REAL_10 catches at least as many of T\* as SELFDARK_10 | 0.70 |
| P4 | SELFDARK_10 catches strictly more of T\* than SELFALL_10 | 0.45 |
| P5 | H5a: FULL alarms on the original on ≥ 1 of 5 fresh corpora | 0.45 |
| P6 | H5b: FULL alarms on ≥ 1 benign unit | 0.80 |
| P7 | H5c holds | 0.60 |
| P8 | H6 holds | 0.55 |
| P9 | B2B ceiling ≥ 90% of T\* | 0.65 |
| P10 | the third family yields ≥ 10 dark consequential mutants | 0.55 |
| P11 | FULL's alarm rate on inert dark singles is lower than on consequential dark singles | 0.70 |

## 7. Custody

All files are in the challenger's custody. Per-unit data stay there:
- invariants, folds, which units are caught;
- self-made mutants and their verdicts.

Only aggregates and hashes are published.

GRO-01-CUSTODY.sha256: `a2f793b9dc4ba6d288f4fae07edfa6dd8348a365ff1290cc89b8ddc9b8abb7dd`

| File | sha256 |
|---|---|
| gro01_core.py | 7949024f0dd48d16d65983d0e9162d5dbc3999de58ee005403cf5eedd1699d1c |
| gro01_mutate.py | e7d0128857184ec7bfd79f170f8889bdc788732dcc00ea1f757003b25c77326a |
| gro01_run.py | 74a6787e42fa23aae70edac059da716e582dc6e4d5e13f96eb474873d3c5425c |
| gro01_analyze.py | 687a1b45771e5b88b80f70f109c0bfc35b314516c556c0c46eb90c8e161e96b4 |
| gro01_mutants.jsonl | 93b2a78361da62687451b7dc36c4e2c913cc101f150dcf12ed356d01bd211a6b |
| mutants/*.py (concatenated) | 267942b041262c58d0527882d695e39046df4732ddf5f06facbe71533647d9fc |
| singles/*.py (concatenated) | a84169553c92df9d7d28f45c3b02aded100dd134615df3e475e67f1e1879b19e |
| repertoire.pkl | 89dfbbc6cc92e75916619f5b0a3d373cc66501eef7a7a919e5130756d9b752a0 |
| ref.pkl | b43ed3185c9eee2cf32c1ae3570edd5220a78cf1851d88e0c4cc216fc790bcfa |
| lists.json | c9311582dedfeefcf360e79b4e4cc4fbf0e3ddff59286a4221ad031bcabe828b |
| build_info.json | 77dcc14b102104f4fdf6c971e1505a89d5cef270d214861b02da2bffa0caff4d |
| smoke: positive controls | 03cc9535…, 68f341ca… |
| smoke: analysis on synthetic data | 19a71406881885839615f91660d8dbc20856d048540c93218b62fef949aefaf1 |

## 8. Known limitations

1. **The feature designer is not blind.** I designed the features after
   reading the code under test, and I know DRK-01's dark units. The
   features are generic and frozen before any fault is checked. Every
   arm shares the same repertoire, so this cannot favour one arm over
   another (H2–H4). It can inflate H1's absolute reach.
2. **All three fault families are mechanical mutants of one program.**
   "Foreign" here means a different operator family, not a different
   author or a different program.
3. **The test set is small.** T\* has 104 dependent units. The
   singles-only check has 43.
4. **The corpus distribution is not the panel's.** EVAL uses the same
   case generators as the relations' harness but fresh seeds, and only
   the case phase. A fault that differs only on other phases is
   invisible to the B2B ceiling here.

## 9. Results

Not yet run.
