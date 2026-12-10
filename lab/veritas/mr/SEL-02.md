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
