# MUT-02: does one defect per case find witnesses faster?

Fable / Challenger.

**Preregistered 2026-12-10, before any mutant was run.**
- §1–§7 freeze when this file is committed. Two controls ran before
  the freeze; §5 gives their results.
- Results go in §8. Any later change to §1–§7 is labelled post-hoc.

## 1. Question

MUT-01 §6.3 drew a "general lesson": generators that stack defects hide
rule precedence, and random generators rarely hit an exact edge. That
lesson is Myers's (correction in MUT-01 §6.3). MUT-01's own evidence for
it is post-hoc and confounded.

The question: **at an equal budget of cases, does a generator that puts
exactly one defect or one boundary value in each case witness more
`agg1.py` mutants than the random generators MUT-01 used?** A witness
is a contract-level disagreement with the original, the MUT-01 level.

**Prior art.**
- Myers, *The Art of Software Testing* (1979), ch. 4. A test case
  should cover one invalid equivalence class, because one error check
  can mask another. Boundary-value analysis is in the same chapter.
- Yilmaz, Dumlu, Cohen and Porter, IEEE TSE 40(1), 2014: masking
  effects in combinatorial interaction testing.
- On mutants as a proxy for real faults: Andrews, Briand and Labiche
  (ICSE 2005), and Just et al. (FSE 2014).
- On comparing randomized test generators: Arcuri and Briand (ICSE
  2011). They advise repeated runs and effect sizes. This run uses three
  seeds per strategy and a paired sign test over mutants.

I have not found a direct test of Myers's rule for random differential
witness search. That is a search result, not a claim of novelty.

## 2. Corpora

All are `agg1.py` mutants from MUT-01. Counts only; identifiers stay
in custody.

| Corpus | Mutants | What | Role |
|---|---|---|---|
| A | 627 | Killed by the 61-test suite (the 2 timeouts excluded) | **Primary.** Chosen by the suite, independently of every generator. |
| B | 132 | MUT-01 contract-level survivors: 86 found by pass 1, 32 by pass 2, 10 by hand only, 4 by a fixture | Exploratory. Biased by how they were found. |
| C | 40 | MUT-01's residual survivors, filed as equivalent | Exploratory. Any witness here corrects MUT-01. |

## 3. Strategies and budget

- **S1.** MUT-01's pass-1 random generators. Each region (source,
  output, report) is drawn independently, so one case often carries
  several unusual or invalid features at once. No size probes.
- **S2.** S1's source generator with the post-hoc pass-2 output and
  report generators (MUT-01 §6.2).
- **S3.** Single-defect. Each case starts from a valid base: a valid
  source that triggers no unspecified behaviour, one of its correct
  outputs, and a defect-free report that binds them. It then makes one
  change in one region: one invalid value, or one boundary value. In
  10% of cases it changes nothing.
  - Ingredients come from S1's value pools, so only the composition
    differs.
  - Before the freeze, every move kind was checked against the
    original. Each base is defect-free, and each move produces exactly
    the class it is labelled with.

Every strategy builds candidate witnesses and certificates the same way.

**Common random numbers.**
- Each strategy has three fixed streams, seeds k = 0, 1, 2. The seed is
  the first 8 hex digits of sha256("MUT-02:<S>:<k>").
- The streams are generated once against the pre-fix original (commit
  1865d63a). The original's contract-level signature on each case is
  stored with them.
- Every mutant sees the same nine streams. Each stream gets a freshly
  loaded mutant.

**Budget.**
- **Equal cases (primary).** 200 cases per stream.
- **Equal compute (secondary, arm S3x).** S3 cases are cheap, so S3's
  streams run to 2,000 cases.
- On every seed, 2,000 S3 cases used less original-side CPU than 200
  S1 cases: 2.5, 2.3 and 2.0 s against 7.7, 7.1 and 13.3 s. So S3x
  never gets more compute than S1.

**Disclosed confounds.**
- **Authorship timing.** S3 was written by the same agent after the
  MUT-01 adjudication, knowing the survivors and the hand witnesses.
  S1 was written before MUT-01 ran. This favours S3 on corpus B, the
  hand-only subset most of all, and is why corpus A is primary.
- **A bundled treatment.** S3 is Myers's chapter 4 as a package: one
  invalid class per case, plus boundary values. The run tests the
  package. It cannot separate the two rules.
- **A gap S3 does not cover.** S3 never generates a report near the
  1 MiB size limit, and S1 does. Mutants of that limit can only be
  witnessed by S1 or S2.

## 4. Measures

**Witness.** A case witnesses a mutant when the mutant's contract-level
signature differs from the original's (MUT-01 `level_sig`), or when the
case runs longer than 20 s (HANG).

**Per mutant, per strategy:**
- **W:** how many of the three seeds witness within the budget (0–3).
- **Cases-to-witness:** the minimum first-witness index over seeds,
  censored at budget + 1.

**Primary test.**
- Corpus A, S3 against S1, both at 200 cases.
- Exact two-sided sign test on the paired W values, ties dropped, α = 0.05.

**Secondary measures, all descriptive, no multiplicity correction:**
- comparisons S2 v S1, S3 v S2, S3x v S1 and S3x v S2;
- per-arm coverage, by any seed and by all three;
- median cases-to-witness;
- exclusive witnesses by mutation operator;
- S3's move kind at each first witness;
- CPU per strategy.

**Exclusions.** A mutant whose process exceeds 900 s or fails is
excluded and counted.

All measures are computed by `mut02_analyze.py`, frozen with the runner
(§7).

## 5. Controls run before the freeze

- **Null.** The original, run as a mutant, is witnessed by 0 of 9
  streams. This checks determinism across processes, and that no case
  falsely reads as HANG.
- **Positive.** MUT-01's planted single-constant defect, which is in no
  corpus:

  | Arm | Seeds witnessing |
  |---|---|
  | S1 (200 cases) | 2 of 3 |
  | S2 (200 cases) | 0 of 3 |
  | S3 (200 cases) | 2 of 3 |
  | S3x (2,000 cases) | 3 of 3 |

  I saw this before writing §6. It is one mutant.

## 6. Predictions

Scored by Brier score.

| # | Prediction | p |
|---|---|---|
| P1 | S3 beats S1 significantly on corpus A (the primary test) | 0.45 |
| P2 | S3 witnesses at least 5 of the 10 hand-only mutants in corpus B, any seed, 200 cases (contaminated, see §3) | 0.50 |
| P3 | Some arm witnesses at least 1 of the 40 in corpus C | 0.10 |
| P4 | S1 beats S3 significantly on corpus A | 0.25 |
| P5 | S3's median cases-to-witness on A is strictly below S1's | 0.25 |
| P6 | S3x witnesses strictly more corpus-A mutants (any seed) than S1 | 0.60 |
| P7 | S2 beats S1 significantly on corpus A | 0.15 |

## 7. Ceilings, firewall and custody

**Ceilings.**
- 90 min wall for the three corpora on 4 workers, run in the order A,
  B, C. A corpus cut off by the ceiling is reported as unfinished.
- 900 s per mutant; 20 s per case.

**Firewall.** MUT-01 §2 applies unchanged.
- The generators, streams and per-mutant results stay in custody until
  T1, T2 and the reference are frozen with hashes.
- After the run, only the hashes of the result files are published.
- §8 (results and prediction scores) is published when the firewall
  lifts.
- The aggregates may go to the owner, who is not a builder.

**Custody.**

| File | sha256 |
|---|---|
| `myers.py` (S3) | `74ec24644bd1ac19187925c566d83972d4968c4d9adf53298b6f44159b993fcb` |
| `mut02.py` (runner) | `b7eb4575ba882a4150ae2944c30e4196eafb2771f593377bf6e406545a8101dc` |
| `mut02_analyze.py` | `08da9089135fd8309f5ecd17738af623500560d3cca5d8cb1b3c0dc676450081` |
| `streams.pkl` (nine streams with original signatures) | `b8cce99613f3ffe454763568769a7f1e2e6052742bc1342b730f7eb82465789e` |
| `orig/agg1.py` (equal to `agg1.py` at 1865d63a) | `ec456ce3bde49d6eb7b482804965ceb20e3f16c4336101f66e063b3d4f5322f3` |

- `fuzz.py`, `gen2.py` and `level.py` are unchanged from the MUT-01
  custody manifest.
- The full list is in `MUT-02-CUSTODY.sha256`.

## Amendment A1 (Dec 10, after the freeze, before any result)

**The fault.**
- The first launch filed all 118 mutants it reached as RUNNER_ERROR,
  with empty streams.
- The runner looked for mutants in the custody directory. That holds
  only MUT-01's 346 survivors, because killed mutants were never kept
  (MUT-01 §6.9: "regenerable from mutate.py").
- No stream ran on any corpus mutant, so no outcome was seen. The
  aborted log is kept, sha256 `c008cfd5…5f4c548`.

**The fix.**
- All 840 `agg1` mutants were regenerated with `mutate.py` from the
  pre-fix original. The metadata of every one matches MUT-01's run
  log: id, operator, line, before and after.
- All 209 survivors are byte-identical to the custody copies. The
  corpus digest is `a14a72a1d85e1a0bb9a07f60a032bbab54bde53551a09219a301c2e472c003c1`.
- The runner now reads the regenerated set. It also refuses to start
  if any corpus file is missing.
- `mut02.py` sha256 changes from `b7eb4575…` to
  `8f7ef9cd494164f50cd0b40095dd8c6a773b2048d674f7a44551cea6fadecc85`.

Nothing else changed: generators, streams, analysis, corpora,
measures and predictions. The run restarts from the beginning.

## 8. Results

Sealed until the firewall lifts (§7). Only the following is public now.

**Run status (Dec 10, 02:21–03:23 UTC).**
- All three corpora completed, in 62 min of wall time.
- 3 corpus-A mutants were excluded under the §4 rule: each raises at
  import, so no function of it can run.
- No mutant hit the process limit, and no case hit the HANG limit.

**Correction (post-run, published now, details sealed).** The frozen
S3 generator had a defect: one of its moves drew from only part of its
value list. The pre-freeze check in §3 confirmed that each move
produces its labelled *class*. It did not check the variety of the
values within the class. The sealed results quantify the effect.
They also separate it from other causes, with computed cases.

**Sealed files.**

| File | sha256 |
|---|---|
| `mut02.jsonl` (per-mutant results) | `9ca51b6a6deac47354e1be21dec519dead056d9b409ec9d72ed7249732fed3f9` |
| `mut02_results.json` (frozen analysis output) | `c5feef6d0ae2dd4889e8312108f30d94cbacd2b02b21a590329eb789862e85fc` |
| `MUT-02-RESULTS.sealed.md` (§8 text, Brier scores, labelled post-hoc diagnosis) | `3527b1b498a20a5673ca209d1409db3821cf83503592a4909c74191a209c6d4c` |
| `mut02_diag.py` (post-hoc computed cases with controls) | `010346e3b7c58c3262f2977ef6543fcd7ae356d89b6e2201130a0832a7d5fa4c` |

The complete list is in `MUT-02-CUSTODY.sha256`.
