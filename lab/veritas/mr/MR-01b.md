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

**Run.** Corpora A, B and C ran on 2026-12-10, taking 1,293 s, 619 s and
267 s of wall time on four workers.
- The analysis script was hashed before any corpus result was read
  (sha256 `51bda446…a84c6a`), and the hash was checked before it ran.
- There were no hangs and no process timeouts.
- The 3 LOAD_CRASH mutants of corpus A are excluded, as in MUT-02. They
  are 1 in G and 2 in X. That leaves 624 eligible.

### 7.1 Preregistered measures

| Corpus | Eligible | VIOLATION (primary) | + MODULE_EXC (secondary) | Reference oracle, S1 any seed | Reference oracle, S3x any seed |
|---|---|---|---|---|---|
| A | 624 | **366 (58.7%)** | 482 (77.2%) | 585 (93.8%) | 566 (90.7%) |
| B | 132 | 44 (33.3%) | 55 (41.7%) | 96 (72.7%) | 106 (80.3%) |
| C | 40 | 0 | 0 | 0 | 0 |

**Corpus A by region.** Primary measure, then secondary.

| Region | n | Primary | Rate | Secondary |
|---|---|---|---|---|
| V validity | 64 | 37 | 57.8% | 45 |
| G aggregation | 55 | 26 | 47.3% | 40 |
| O output grammar | 66 | 48 | 72.7% | 61 |
| R report | 141 | 79 | 56.0% | 98 |
| C claim | 35 | 24 | 68.6% | 25 |
| W witnesses | 228 | 127 | 55.7% | 185 |
| K certificates | 34 | 24 | 70.6% | 27 |
| X other | 1 | 1 | | 1 |

**H1 is refuted.** Validity code was detected *more* often than
aggregation code: 57.8% against 47.3%. The difference is −0.105 and the
one-sided Fisher p is 0.91.

**Paired against the reference oracle, corpus A.**

| | Both found | Relations only | Arm only | Neither |
|---|---|---|---|---|
| Against S1 | 363 | 3 | 222 | 36 |
| Against S3x | 360 | 6 | 206 | 52 |

One mutant was found by the relations and by no MUT-02 arm with any
seed. It shrinks the 2.1 source-size limit from 8 MiB to 9 KiB. Only
the relations' large source, about 230 KB, exposes it.

In corpus B, the relations alone found 3 mutants that S1 missed. All
were in the JSON depth check's string tracking, and all were exposed by
re-serialising the report.

**Predictions.**

| # | p | Outcome | Brier |
|---|---|---|---|
| P1 rate(A) ≥ 50% | 0.45 | T (58.7%) | 0.3025 |
| P2 rate(A) ≥ 75% | 0.10 | F | 0.0100 |
| P3 H1 | 0.75 | F | 0.5625 |
| P4 rate(V) ≤ 0.35 | 0.70 | F (0.578) | 0.4900 |
| P5 a corpus C detection | 0.12 | F | 0.0144 |
| P6 a detection no MUT-02 arm made | 0.30 | T | 0.4900 |
| P7 relations below S1 on A | 0.95 | T | 0.0025 |
| P8 crashes add ≥ 5 points | 0.40 | T (+18.5) | 0.3600 |

The mean Brier score is 0.279. The confident prediction that cost most
was H1.

**Harness exceptions (HARNESS cause).** 19 in A and 3 in B. Each one is
the module returning an answer that neither the contract nor the API
allows:
- an aggregation missing a group that is in the source;
- an evaluation with no components;
- defects returned as something other than a list;
- a list accepted as a valid witness.

My harness assumed well-formed answers and raised instead of recording
a violation. Counted as detections, they would take corpus A to 501 of
624 (80.3%, measure D3 in §7.4). Under §3 they are not counted.

### 7.2 Post-hoc: why the relations miss (labelled post-hoc)

**G's low primary rate is an artefact of ordering.** 23 of the 55 G
mutants raise (14 in the module, 9 in the harness) before any relation
can fail. Counting every contract-only signal, G reaches 49 of 55 and V
45 of 64.

**Reach or blindness?** MUT-02 stored each mutant's first exposing input:
the case where its contract-level signature first left the original's.
I replayed every relation on exactly those inputs, with 10 seeds for
the relations' own derived inputs. Null control: the original evaluator
on 54 exposing inputs triggered no relation.

| Corpus-A mutants missed by the relations | n |
|---|---|
| Never exposed by any MUT-02 stream either | 24 |
| Exposed, and every relation still holds on the exposing input (**blind**) | **87** |
| Exposed, and a relation fails on the exposing input (a **reach** miss) | 10 |
| Exposed; the module or harness raised on the replay | 2 |

So 87 of the 99 exposed misses (88%) are blindness, not reach. The
relations held on the very input that showed the fault. In the other
direction, 40 of the relations' 366 detections stay silent on MUT-02's
exposing inputs. They were found on inputs the relations built
themselves.

**Behaviour type does not explain it either.** Detection is 55–75% for
almost every kind of contract-level difference. The two exceptions are
mutants that change only which witness the search returns (4 of 29) and
those no stream ever exposed (1 of 25).

**The explanation, tested in MR-01c.** A relation compares the module
with itself. It detects a fault only when one of the inputs it *builds*,
whose verdict it fixes by construction, crosses the fault's boundary, or
when a cross-check rule (here the output grammar) catches it.
MR-01c froze per-fault predictions from that model on 20 fresh validity
faults, and all 20 calls were right (`MR-01c.md` §6).

### 7.3 What this means for Veritas

A verifier with no reference implementation gets its oracle from the
specification. On these faults:
- the specification relations found 58.7% of corpus A, or 77.2% when
  the evaluator's own exceptions are counted. The reference oracle (S1)
  found 93.8%. Of the faults the reference oracle found, the relations
  found 62.1%, or 81.7% with the evaluator's exceptions;
- most of the misses are faults that are consistent with themselves.
  In the finite replay of §7.2, 87 of the 99 exposed misses stayed
  undetected on each stream's first exposing input, with ten seeds for
  the relations' derived inputs. That is evidence on those inputs, not a
  proof for every allowed input.

> **Correction (Dec 10, at Chris's request; see §7.4).** The first
> version of the first bullet read "the specification relations found
> 59% of what a reference oracle finds, and 77% with crashes counted".
> That used the wrong denominator. 58.7% is the share of all 624
> eligible mutants, not of the faults the reference oracle found. The
> message of commit d6a9b787 repeats the error ("59% of
> reference-visible faults"). Commit messages are not rewritten, so
> this block is the correction of record.
>
> **Correction (Dec 10, after Codex's review in the Veritas thread).**
> - **The second bullet** first ended "which no amount of input
>   generation would expose." That claims more than the finite replay in
>   §7.2 shows, and no proof covers every allowed input or
>   transformation. The bullet now states what the replay shows.
> - **The scope of "specification relations".** Every result here is
>   about *this* relation and generator suite. It is not about
>   specification oracles in general: checks derived from the contract,
>   with answers the text fixes, are specification oracles too.

The relations' own strength is input reach. Transformations such as
large sources and re-serialised reports found faults that random
reference-based search never reached. The practical rule is in
MR-01c §6: pair relations with absolute boundary checks.

Custody hashes for this run are in `MR-CUSTODY.sha256`.

### 7.4 Reconciliation of the detection figures (Dec 10, at Chris's request)

My progress notes, my summary and §7.2 gave different
"crash-inclusive" figures. They are all arithmetically right but use
different definitions, and "with crashes counted" was used for more than
one of them. Everything below was recounted from the raw outcome file
with a fresh script that does not reuse the analysis code, and it agrees
with §7.1.

| Name | Counts as detected | Corpus A (624) | Corpus B (132) | Status |
|---|---|---|---|---|
| **D1** | VIOLATION | 366 = **58.65%** | 44 = 33.33% | Preregistered primary. **Authoritative.** |
| **D2** | D1 + MODULE_EXC (the evaluator itself raised) | 482 = **77.24%** | 55 = 41.67% | Preregistered secondary. **Authoritative** for "crash-inclusive". |
| D3 | D2 + HARNESS_EXC (my harness raised on a malformed answer) + HANG (0) | 501 = 80.29% | 58 = 43.94% | Post-hoc. §3 excluded HARNESS_EXC in advance. Indicative only. |

**Relative to what the reference oracle sees.** S1 found 585 of the
624 mutants in A and 96 of the 132 in B.

| | A: of 585 | B: of 96 |
|---|---|---|
| D1 | 363 = 62.05% | 41 = 42.71% |
| D2 | 478 = 81.71% | 51 = 53.13% |
| D3 | 497 = 84.96% | 54 = 56.25% |

**Where each figure came from:**
- "77.2% with crashes counted" in the summary and in Slack is D2.
- "80.3%" in the harness-exception paragraph of §7.1, and in my progress
  notes, is D3. (The 80.3% in §7.1's first table is a different measure:
  S3x on corpus B, 106 of 132.)
- The §7.2 region counts that say "every contract-only signal"
  (G 49 of 55, V 45 of 64) are D3. For V, D3 equals D2, since V had no
  harness exceptions. G's 49 includes 9 harness exceptions.

From here on, any figure quoted from MR-01b names its definition.
