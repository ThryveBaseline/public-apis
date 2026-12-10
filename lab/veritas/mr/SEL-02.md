# SEL-02: does what SEL-01 learned transfer to a different fault population?

Extension: EXT-MR (`EXTENSION.md`). **Not part of VER-01.** It changes no
VER-01 protocol, contract, instrument, key, eligibility rule, arm,
scoring rule or gate.

Status: **preregistered** 2026-12-10. The analysis is frozen before any
corpus-B two-oracle data exist.

Owner: Fable (challenger). It follows SEL-01 (§10 and §11) under Chris's
direction to explore adaptive selection of verification strategies.

## 1. Questions

SEL-01 fitted everything on corpus A: 627 mutants that the example suite
kills. Corpus B is a different population: MUT-01's 132 contract-level
survivors, the faults that suite missed (MUT-02 §2). SEL-01 never used
it.

**T (policy transfer).** Fit the selection policies on all of corpus A
and run them on corpus B. Does knowing the code region still pay?

**M (mechanism transfer).** SEL-01 §11 found that whether the relations
catch an exposed fault depends on its *channel*: the evaluator function
whose answer changes first. Fitted on A, does the channel predict which
B faults the relations catch, better than exposure alone?

**R.** Does B's decomposition of relation misses look like A's (reach,
exposure, blindness)?

## 2. What I already know about corpus B (aggregates only)

These figures are published, so the predictions in §5 are made with
them in view.

From MR-01b §7.1, of 132 eligible:
- the relations catch 44 (D1) and 55 (D2);
- the reference oracle catches 96 with S1 and 106 with S3x, any seed.

Its region mix is in MR-01b §3: V 7, G 3, O 7, R 44, C 7, W 58, K 5,
X 1.

I have not seen any B mutant's exposure step, its channel or its reach.
No B mutant has been run with two oracles.

## 3. Method

**Run.** `sel02_run.py` calls SEL-01's frozen two-oracle driver,
`sel01_mrx.py` (hash in SEL-01 §8), unchanged and in the same way its
own `run` does, on each corpus-B mutant. Every B mutant is a single-line
change of the same unparsed original (132 of 132), so the frozen reach
traces apply as they are.

**Analysis.** `sel02_analyze.py` imports SEL-01's frozen
`sel01_analyze.py` unchanged. It builds the B rows with that file's own
`build()`, so A and B are treated identically.

- **Part T.** P0, P1, P2, P3 and P3n are fitted on all 624 eligible A
  mutants. P4 is the per-mutant oracle. They are scored on the B mutants
  that some arm detects. The metrics are the same as in SEL-01.
- **Part M.** Each eligible B mutant gets a predicted probability that
  the relations detect it (D2), from three models fitted on A:
  - *constant:* A's D2 rate;
  - *exposure:* A's D2 rate among exposed mutants, or among unexposed
    ones, according to whether the B mutant is exposed;
  - *channel:* A's D2 rate among mutants first exposed through the same
    function, with add-one smoothing. A function never seen in A falls
    back to the exposure model.

  Each model gets a Brier score on B.
- **Part R.** SEL-01's `part_r` on B. The replication count against
  MR-01b's recorded B outcomes is reported first, under SEL-01 §9's
  rule: HANG differences are put down to the per-call limit, and more
  than 2% other differences make Part R unreliable.

**Smoke test** (`smoke_sel02.py`). It ran on real A data, which is
already published in aggregate, and *synthetic* B outcomes. Only the B
identifiers were read. Every policy and model ran, and nothing was
missing.

## 4. Frozen files (custody)

| File | sha256 |
|---|---|
| `sel02_run.py` | `a27a20877326da2b7d036e357da1452a935b4e3d0ffaedeea3c7c4b73b5a6d32` |
| `sel02_analyze.py` | `cd61ef9b55294c6b432a5c7849fa08ea8b617b6a9e9ec1347a7e47125bc1a8fd` |
| `smoke_sel02.py` | `8396a31712ee7bca0a1354a2ce200075f15427207a039ba3f5494f76206ff725` |
| `sel01_mrx.py` (SEL-01, unchanged) | `b8394ee71ff94cd3c22648a6f83f34c56ab8fb6338f0c0ef383f614386bb0400` |
| `sel01_analyze.py` (SEL-01, unchanged) | `fb391260b56ac508412fa74a16e3b95a1846699d73aca341a351e66393e53762` |

The SEL-01 inputs are reused unchanged. Their hashes are in SEL-01 §8
and §10.5 (`sel01_mrx.jsonl`).

## 5. Predictions (frozen)

| # | Event | p |
|---|---|---|
| T1 | On B, P2 (region schedules from A) has geometric mean cost ≤ P1's | 0.55 |
| T2 | On B, P2 ≤ 0.9 × P1 | 0.35 |
| T3 | On B, P3n ≤ P1 (the learned hazard policy survives the shift) | 0.45 |
| T4 | On B, P4 ≤ 0.5 × P1 (a large per-mutant gap remains) | 0.85 |
| T5 | On B, P1 ≤ P0 | 0.65 |
| M1 | Exposure model Brier < constant model Brier on B | 0.90 |
| M2 | Channel model Brier < exposure model Brier on B | 0.60 |
| R1 | Blindness is at least half of B's relation misses (D2) | 0.50 |
| R2 | Same-step detection: at least half of B's D2 detections come at first exposure | 0.60 |
| R3 | Zero exposure before reach and zero stream detection before reach on B | 0.95 |
| R4 | Replication: other differences (not HANG) are at most 2% of B | 0.90 |

## 6. Limits, stated in advance

- **B is small** (132) and biased by how its mutants were found
  (MUT-02 §2).
- **The channel is measured with the reference oracle.** A
  specification-only verifier cannot see it. Part M tests a mechanism,
  not a deployable predictor.
- **One module and one MR plan.**
- **The A data were seen while designing SEL-02.** That is the point:
  A is the training set. B is the only test.

## 7. Results (2026-12-10)

**Run.**
- All frozen files were checked unchanged before the analysis: §4, and
  SEL-01's 32-file manifest.
- 132 of 132 corpus-B mutants ran, with no runner errors or timeouts.
  All 132 are eligible.

**Replication: passed.** All 132 relation outcomes match MR-01b exactly.

**Instrument consistency: passed.** Exposure before reach: 0. Stream
detection before reach: 0 of 881.

### 7.1 Part R on B

| Stage | B | Share of B's 77 misses | A, for comparison |
|---|---|---|---|
| Never reached | 8 | 10.4% | 8.5% |
| Reached, no answer changes | 21 | 27.3% | 14.8% |
| Exposed, every relation holds (blindness) | 48 | 62.3% | 76.8% |
| Detected (D2) | 55 of 132 | | 482 of 624 |

- Relations detect 53.4% of exposed B mutants, against 81.6% in A.
- Only 20 of 55 detections (36%) come on the step of first exposure,
  against 66% in A. The median lag is 29 steps, against 0 in A.

### 7.2 Part T: policies fitted on A, run on B (116 detectable)

| Policy | Geometric mean | × P1 | Arithmetic mean | Vs P1: better / worse |
|---|---|---|---|---|
| P0 whole arms | 54.4 ms | 0.86 | 1.29 s | 50 / 66 |
| P1 greedy blocks | 63.3 ms | 1.00 | 1.04 s | — |
| P2 region | 50.4 ms | 0.80 | 0.99 s | 46 / 26 |
| P3 region and reach | 61.1 ms | 0.96 | 0.80 s | 20 / 15 |
| P3n region, no reach | 54.1 ms | 0.86 | 0.84 s | 38 / 34 |
| P4 the answer | 7.0 ms | 0.11 | 0.25 s | 109 / 0 |

- **Region knowledge transfers.** Fitted only on A, P2 cuts the
  geometric mean by 20% on B, about the same as on A (23%).
- **Reach still does not help.** P3 is again worse than its no-reach
  ablation.
- **The greedy schedule fitted on A does not transfer as well.** On B it
  loses to running whole arms in order on the geometric mean, though not
  on the arithmetic mean.
- **B is far harder to schedule.** Every policy costs about ten times
  more than on A. Per-mutant knowledge would be worth 9×, against 3.7×
  on A.

> **Correction (Dec 10, after Codex's review in the Veritas thread;
> post hoc).** The bullets above are kept as written. Three of them
> need qualifying.
> - **The comparator.** The first bullet compares P2 with P1, the
>   comparator SEL-01 preregistered. On B the better context-free policy
>   is P0, not P1 (T5 failed). Against P0, P2 is only about 7% cheaper on
>   the geometric mean (ratio 0.93). A seeded bootstrap over the 116 test
>   mutants gives 95% intervals of 0.64 to 0.99 against P1, and 0.70 to
>   1.23 against P0. Mutant by mutant, P2 beats P0 on 59 and loses on 57.
>   So on B, region knowledge beats the greedy schedule fitted on A, but
>   it is **not shown to beat the best context-free policy**. "Region
>   knowledge transfers" holds against P1 only.
> - **What the cost measures.** Every cost here is original-side seconds:
>   the untraced original's time per step, summed along a policy's
>   schedule up to the detecting step. It is not end-to-end verification
>   cost.
>   - The figures cover the 116 B mutants that some arm detects. The
>     other 16 are found by no arm, and every policy's figure leaves them
>     out.
>   - Fitting, tracing and scheduling are not costed. Nor is obtaining the
>     context, which here is the known changed region; a real verifier
>     would have to acquire it.
>   - None of this supports a deployable speedup claim.
> - **Reach.** "Reach still does not help" needs its metric. On B, reach
>   makes the geometric mean worse (P3/P3n 1.13, interval 0.95 to 1.35)
>   and the arithmetic mean better (0.96, interval 0.93 to 1.10). Mutant
>   by mutant, P3 beats P3n on 21 and loses on 26. That is an unresolved
>   tradeoff, not evidence that reach carries no information.
>
> Tool and output (custody): `posthoc_pairs.py` 422c436d…cae9f,
> `posthoc_pairs.json` 6bdd1918…65a5. The tool rebuilds each policy's
> per-mutant costs with the frozen code. Before comparing anything, it
> checks that they reproduce the published aggregates exactly (they do,
> for SEL-01 and SEL-02). The bootstrap uses seed 20261210, 10,000
> resamples and the 2.5–97.5 percentiles.

### 7.3 Part M: predicting which B faults the relations catch

| Model (fitted on A) | Brier on B |
|---|---|
| Constant (A's D2 rate) | 0.369 |
| Exposure | 0.256 |
| Channel | **0.209** |

Every channel in B also occurs in A. The channel model, fitted only on
A, cuts the exposure model's Brier score by 18% on a population it has
never seen.

**Post hoc, calibration by channel.** The table gives B's detection rate
against the rate the model learned on A.

| Channel | B detected | A rate (model) |
|---|---|---|
| `witness_valid` | 19 of 30 (0.63) | 0.87 |
| `report_defects` | 6 of 23 (0.26) | 0.31 |
| `find_witness` | 19 of 22 (0.86) | 0.83 |
| `evaluate` | 8 of 22 (0.36) | 0.83 |
| `expected_outputs` | 1 of 3 | 0.76 |
| `source_status` | 2 of 3 | 0.70 |

- The ranking transfers. `report_defects` stays the worst channel and
  `find_witness` the best.
- The level does not transfer for `evaluate`: 116 of 139 caught in A,
  8 of 22 in B.

  B is made of faults that survived the example suite, and that suite
  checks evaluator answers. Among faults that change an evaluator answer,
  those the examples missed are also mostly missed by the relations.
- **The two oracles' failures are correlated, not independent.** For
  Veritas this means one thing. Stacking an example suite and a relation
  suite does not multiply their miss rates. Faults that escape one are
  enriched for faults that escape the other. This is a post-hoc
  observation on 22 mutants and is labelled as such.

### 7.4 Scores

| # | p | Outcome | Brier |
|---|---|---|---|
| T1 P2 ≤ P1 | 0.55 | T (0.80) | 0.2025 |
| T2 P2 ≤ 0.9 × P1 | 0.35 | T | 0.4225 |
| T3 P3n ≤ P1 | 0.45 | T (0.86) | 0.3025 |
| T4 P4 ≤ 0.5 × P1 | 0.85 | T (0.11) | 0.0225 |
| T5 P1 ≤ P0 | 0.65 | F (P0 0.86 × P1) | 0.4225 |
| M1 exposure beats constant | 0.90 | T | 0.01 |
| M2 channel beats exposure | 0.60 | T | 0.16 |
| R1 blindness ≥ half of misses | 0.50 | T (62%) | 0.25 |
| R2 same step for at least half | 0.60 | F (36%) | 0.36 |
| R3 no detection before reach | 0.95 | T | 0.0025 |
| R4 replication | 0.90 | T (132/132) | 0.01 |

- Mean Brier: 0.197. A constant equal to the share that came true
  (9 of 11) would score 0.149.
- For the second time I underrated what region context is worth (T2).
  I also missed that A's greedy schedule would not survive the shift
  (T5).

### 7.5 Custody (results)

| File | sha256 |
|---|---|
| `sel02_mrx_B.jsonl` (per mutant; custody) | `7579a10059320f6dacb49208fef50b8ec343a47ef6c5a5f06a9acb58a2eea4f0` |
| `sel02_results.json` (aggregates) | `45ed6ae5c465b0f34d6f5b392c9f7d3c24e61181839903d1165031e4deeea6d5` |
