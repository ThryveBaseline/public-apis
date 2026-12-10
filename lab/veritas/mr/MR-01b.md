# MR-01b: how much does a contract-only oracle see?

Fable / Challenger.

**Preregistered 2026-12-10, before any corpus mutant was run.**
- §1–§6 freeze when this file is committed.
- Four controls ran before the freeze; §5 gives their results.
- Results go in §7. Any later change to §1–§6 is labelled post-hoc.

## 1. Question

MR-01 found no violation in 303,616 checks. That has two readings:
- the evaluator obeys the relations;
- the relations see little.

The second reading matters beyond this file. A verifier rarely has a
reference implementation, so its oracle is the specification.
MUT-01 and MUT-02 measured faults with a *reference* oracle: a mutant
counts as found when it disagrees with the original. MR-01b runs the
same faults against a *specification-only* oracle, MR-01's relations,
and asks what share of them it finds.

**Hypothesis H1.** Relations compare answers with answers. So they
should find faults in relational logic such as aggregation. They
should be close to blind to absolute rules, such as where a validity
boundary lies. A mutant that accepts amount 10^15 + 1 keeps every
relation true: it is consistently wrong.

**Prior art.**
- Liu, Kuo, Towey and Chen, IEEE TSE 40(1):4–22, 2014: how many
  metamorphic relations it takes to match a test oracle's fault
  detection.
- Segura, Fraser, Sanchez and Ruiz-Cortés, IEEE TSE 42(9), 2016 (survey).
- Barr, Harman, McMinn, Shahbaz and Yoo, IEEE TSE 41(5), 2015: the
  oracle problem, including implicit oracles such as crashes.
- On mutants as a proxy for real faults: Andrews, Briand and Labiche
  (ICSE 2005), and Just et al. (FSE 2014).

I know of no measurement that splits relation-based detection by
absolute versus relational code regions in a verifier. That is a search
result, not a claim of novelty.

## 2. Subjects

The subjects are MUT-02's corpora (MUT-02 §2). All are mutants of the
pre-fix evaluator, sha256 `ec456ce3bde49d6eb7b482804965ceb20e3f16c4336101f66e063b3d4f5322f3`.
Identifiers stay in custody.

Each mutant gets a **region**, from the line it changes in that file.
The region map was fixed from the code's structure before any outcome.

| Region | Lines | What | A | B | C |
|---|---|---|---|---|---|
| V | 51–91, 154–162; constants 17, 20, 23–25, 29 | Source validity | 64 | 7 | 1 |
| G | 92–153, 163–169; constants 19, 31, 33 | Logical rows, resolutions, aggregation | 56 | 3 | 4 |
| O | 170–225; constants 18, 26, 27, 30 | Output grammar and parsing | 66 | 7 | 1 |
| R | 226–347; constants 16, 21, 22 | Report reading and defects | 141 | 44 | 7 |
| C | 348–370 | The claim | 35 | 7 | 0 |
| W | 371–517 | Witnesses | 228 | 58 | 25 |
| K | 518–543 | Certificates | 34 | 5 | 0 |
| X | everything else | Imports, digest helper, exception class | 3 | 1 | 2 |
| | | **Total** | 627 | 132 | 40 |

## 3. Method

**Harness.**
- The MR-01 relations are unchanged: `mr01.py`, sha256 `8f1af120…2888de` as
  in MR-01 §2.
- The driver is `mr01b.py`, sha256
  `97064dc10a88a6ef353bba325b8676185e7885409f8d87698cfc0e0ba9fa87cb`, in
  custody.

The driver changes three things on the harness side only:
- Inputs come from a fixed copy of the pre-fix evaluator. So every
  mutant sees the same case stream until its own answers change what a
  relation derives.
- The harness computes digests with `hashlib`, never with the module
  under test. A mutated digest helper cannot hide.
- Python's integer-digit limit is set back to its default. Importing
  the MR-01 harness had lifted it.

**Budget.**
- One seed (7) for every mutant.
- 400 sources, 400 cases, 120 witness sources and one source whose
  totals exceed 2^63 − 1.
- The run stops at a mutant's first violation.
- Each call gets 20 s; each mutant gets 400 s.

**Outcomes.**

| Outcome | Meaning |
|---|---|
| VIOLATION | A relation failed |
| MODULE_EXC | The module under test raised an exception, on an input the contract requires it to answer |
| HARNESS_EXC | Harness code raised |
| HANG | A call took over 20 s |
| CLEAN | No event within the budget |
| LOAD_CRASH | The mutant failed at import |
| PROC_TIMEOUT | The mutant ran past 400 s |

**Measures.**
- **Primary.** The share of corpus A with VIOLATION. LOAD_CRASH is
  excluded, as in MUT-02.
- **Secondary.** VIOLATION or MODULE_EXC, which adds the implicit crash
  oracle.
- HANG is reported separately. HARNESS_EXC is inspected and reported but
  never counted as a detection.

**Comparisons.**
- **Against MUT-02.** MUT-02's sealed per-mutant results on the same
  mutants: S1 (any of three seeds) and S3x.
  - The budgets and the oracle differ, so the comparison measures what
    each oracle can see, not efficiency.
  - Paired counts are reported both ways.
- **H1.** On corpus A, region G against region V, under the primary
  measure, with a one-sided Fisher exact test.

## 4. Predictions (Brier-scored in §7)

My point estimate for the primary measure on A is 48%.

| # | Event | p |
|---|---|---|
| P1 | Primary measure on A ≥ 50% | 0.45 |
| P2 | Primary measure on A ≥ 75% | 0.10 |
| P3 | H1: rate(G) − rate(V) ≥ 0.30 and one-sided Fisher p < 0.01 | 0.75 |
| P4 | rate(V) ≤ 0.35 | 0.70 |
| P5 | At least one corpus C mutant gives VIOLATION or MODULE_EXC | 0.12 |
| P6 | At least one mutant (A, B or C) gives VIOLATION when no MUT-02 arm witnessed it with any seed | 0.30 |
| P7 | Primary measure on A is below S1's any-seed rate on the same mutants | 0.95 |
| P8 | MODULE_EXC adds at least 5 percentage points to the primary measure on A | 0.40 |

## 5. Controls (run before the freeze, same budget)

| Control | Outcome |
|---|---|
| The pre-fix evaluator | CLEAN |
| The live evaluator | CLEAN |
| Planted fault in G: a group with exactly 2 rows reports 3 | VIOLATION (R09, third source) |
| Planted fault in V: AMOUNT_LIMIT = 10^15 + 1 | CLEAN |

The V plant is one fault. It shows that H1's mechanism exists, not how
common it is.

## 6. Limits

- Mutants are a proxy for real faults.
- One seed and a fixed budget. A CLEAN mutant might be found with a
  bigger budget.
- Regions go by line, not by meaning. Some constants serve several
  regions.
- I wrote the relations knowing MUT-01's findings, which biases them
  toward detection.
- Corpus A was chosen by the example-based suite: every mutant in it is
  detectable by some example.

## 7. Results

Not yet run.
