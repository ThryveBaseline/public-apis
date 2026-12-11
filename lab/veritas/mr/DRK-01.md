# DRK-01: verification dark matter

Extension: EXT-MR (`EXTENSION.md`). **Not part of VER-01.** It changes no
VER-01 protocol, contract, instrument, key, eligibility rule, arm,
scoring rule or gate.

Status: **preregistered** 2026-12-10. The instruments, the 300 stacked
faults and the analysis are frozen before any stacked fault is run and
before any decision size is measured on the analysis populations.

Owner: Fable (challenger).

## 1. Questions

EFF-01 found that the faults the example suite and the relations both
miss are mostly small. That may say more about where the faults came
from than about the oracles. Single-line mutants are small by
construction. DRK-01 asks two questions EFF-01 could not.

**Does undetectedness compose?**
- Take faults that both oracles miss ("dark" faults) and stack several
  into one program.
- Do the oracles start to see the stack? That is the coupling effect,
  asked of oracles instead of tests (DeMillo, Lipton and Sayward, *IEEE
  Computer* 11(4), 1978; Offutt, *ACM TOSEM* 1(1), 1992).
- Or does undetected change pile up into a larger invisible fault?

**Does dark matter matter?**
- Measuring the pool showed something. The *largest* dark single faults
  change fields that no consumer decides on, such as metadata in
  `evaluate`'s return value.
- So DRK-01 measures each fault's size at three boundaries:
  1. **exact:** any change in an entry point's answer (EFF-01's size);
  2. **contract:** only changes the contract cares about (EFF-01 §9.3: a
     different valid witness is allowed);
  3. **decision:** only changes to what a consumer in the lab actually
     branches on.
- The hypothesis is **rational blindness**: the oracles are blind mainly
  where blindness is harmless.

**The new measure.** The **dark radius** of an oracle set is the
largest change, at a given boundary, that a fault can make while no
oracle notices. It is a measure of verification adequacy that a
mutation score does not give.

## 2. Instruments (custody; hashes in §6)

**The three sizes** (`drk01_measure.py`). It uses EFF-01's frozen
panel: 4,593 module calls on seed 77.
- Every differing call is classified exact, contract or decision.
- The **decision projections** come from reading every consumer in the
  frozen lab snapshot (`score_ver01.py`, `qc_ver01.py`,
  `addendum_b1_check.py`):

| Entry point | What a decision reads |
|---|---|
| `evaluate` | claim, which components are FALSE, whether OUT is INDET |
| `source_status` | status, and the triggered set when valid |
| `expected_outputs` | the set of permitted outputs |
| `output_grammar_ok` | the boolean |
| `report_defects` | (kind, index) pairs |
| `find_witness` | none / valid / invalid, judged by the original's validator |
| `witness_valid` | the boolean |
| `certificate_problem` | whether there is one |

- If a projection raises on the mutant's answer, that counts as a
  decision change: a consumer would trip on it too.

**Controls (before the freeze).** All five behave as designed.

| Control | exact | contract | decision |
|---|---|---|---|
| Pre-fix original | 0 | 0 | 0 |
| `evaluate` always raises | 1.00 | 1.00 | 1.00 |
| Inert change to `evaluate`'s `source` field | 1.00 | 1.00 | **0** |
| `witness_valid` accepts everything | 0.87 | 0.87 | 0.87 |
| A corpus-C fault that picks another valid witness | 0.39 | **0** | **0** |

**The dark pool** (`drk01_pool.py`). It holds single-line faults that
both oracles miss:
- ORC-01 mutants that the suite left alive and that ran CLEAN on the
  relations;
- corpus-B mutants that ran CLEAN.

All must have contract size above 0. There are **55 pieces on 34 lines**
(16 candidates from ORC and 42 from B; 3 were dropped as benign).

**Disclosed before the freeze.** I saw the pool's contract sizes (the
maximum is 1.0, and five pieces exceed 0.5). I inspected the nine
largest pieces privately. Most change metadata fields of `evaluate`'s
return value. One changes what `witness_valid` returns. So predictions
P2 and P7 are informed by this. The decision sizes of all populations
are unmeasured.

**Stacking** (`drk01_hom.py`). For k in {2, 4, 8}: 100 distinct
higher-order mutants each, built from random pool pieces on distinct
lines, with a fixed seed. All 300 compile. None has been run.

Each stacked fault gets:
- the example suite's verdict (ORC-01's runner);
- the relation outcome (SEL-01's frozen driver, seed 7);
- its three sizes.

## 3. Definitions

- **Dark** = the suite survives and the relation outcome is CLEAN.
- **Caught** = the suite kills it, or the relations report a violation
  or a module exception.
- **Inert** = decision size 0. **Consequential** = decision size above 0.

## 4. Analysis (frozen as `drk01_analyze.py`)

**Primary (H1, rational blindness).** Population: single faults (ORC,
A and B) that are exposed and have contract size above 0. Is
inertness more common among dark faults than among caught faults?
One-sided Fisher test. H1 holds if p < 0.05 in that direction.

**Secondary.**
- **H2:** EFF-01's prediction model with decision size in place of exact
  size. Fitted on AB, Brier on ORC. Both Brier scores are reported.
- **H3, coupling:** the dark rate of stacks falls as k rises. One-sided
  Cochran–Armitage trend test.
- **H4, accumulation:** among dark stacks, decision size rises with k.
  One-sided Spearman permutation test.

**Descriptive.**
- The dark rate, and which oracle catches, by k.
- The dark radius (maximum contract and decision size) for single faults
  and for each k.
- Consequential dark faults, by entry point.
- The caught rate of stacks by decision-size bin.
- Additivity: a stack's decision size against its largest piece's.

**Smoke test** (`smoke_drk01.py`). It used *synthetic*, seeded random
measures and stack outcomes for every unit id. Every statistic was
computed, and with random data each test came out null.

## 5. Predictions (frozen)

| # | Event | p |
|---|---|---|
| P1 | H1 holds | 0.65 |
| P2 | At least half the dark single faults with contract size above 0 are inert | 0.55 |
| P3 | Decision size gives a lower Brier than exact size (H2) | 0.55 |
| P4 | H3: coupling trend, p < 0.05 | 0.75 |
| P5 | H4: accumulation, p < 0.05 | 0.40 |
| P6 | Dark radius (decision) of the stacks exceeds that of the single faults | 0.50 |
| P7 | At least one consequential dark single fault exists | 0.85 |
| P8 | Dark rate at k = 8 is at most 0.30 | 0.50 |
| P9 | Dark rate at k = 2 is at least 0.50 | 0.65 |

## 6. Frozen files (custody; only these hashes are published)

| File | sha256 |
|---|---|
| `drk01_measure.py` | 243e4778eea239fc58c7a7a10cead192d41bb8cb0042f25a2aeb4de4afea6e9b |
| `drk01_analyze.py` | 2712e17e3672ff870611e3b85483ad0eacc85abd1ad607aa3bc3f6ac8166734d |
| `drk01_hom.py` | 788b223ed21122023ddeb9dee4db0834d5223a760b6c742558b7ec355d3bcc02 |
| `homs.jsonl` | 2826a0595f33468f4484060dd90db736f21288f2da988089ce9341374ee4a913 |
| `homs/*.py` (concatenated, sorted) | 898b42e13ae5d4256c98ec699b417df3f9f38b46e2ff5744da15ff3426243515 |
| `pool.json` | 0b1732f3518bc1a02ee8452219c2375057383760bd9ac79a01a6fa29bfb32f7a |
| `drk01_pool.py`, `drk01_star.py` | 9791f691…5805, 46b73209…8403 |
| `smoke_drk01.py` | fe6bfda60e156c786d4493608eae1691cdac588339fb7ca85af05287a4ad241d |
| `ctl_measure.jsonl` (controls) | edf814e03308a44a1b307383b2aa30034d71e28c00eceef9ebc43b0d883ce2e4 |
| EFF-01 panel, SEL-01 driver, ORC-01 runner | unchanged (EFF-01 §7, SEL-01 §8, ORC-01 §5) |

## 7. Limits, stated in advance

- **Hand-derived projections.** The decision projections come from
  reading three consumers, so they are a judgement. They are frozen and
  listed in §2.
- **Size 0 is not proof of no effect.** A decision size of 0 means none
  on this panel's 4,593 calls, at the module boundary. A field no
  current consumer reads may be read by a later one.
- **Narrow pool.** The 55 pieces sit on 34 lines, mostly in corpus B.
  Stacks reuse pieces, so they are not independent.
- **One module and one suite.**

## 8. Run order

1. Commit this file.
2. Measure the three sizes for ORC, then AB.
3. Run the 300 stacks.
4. Run `drk01_analyze.py` once.
5. Report everything, including failed predictions.

## 9. Results (2026-12-10)

**Run.**
- The frozen hashes were verified before the run and before the
  analysis.
- Three sizes were measured for 1,073 single faults. The 4 load failures
  are the known load crashes.
- All 300 stacks were run. Every stack has a suite verdict, a relation
  outcome and its sizes.
- `drk01_analyze.py` ran once.

### 9.1 Undetectedness composes

| Stack depth k | Dark (both oracles miss) | Caught by relations only | Caught by both | Caught by suite only |
|---|---|---|---|---|
| 1 (the pool) | 55 of 55 (by construction) | | | |
| 2 | **100 of 100** | 0 | 0 | 0 |
| 4 | **95 of 100** | 4 | 1 | 0 |
| 8 | **92 of 100** | 3 | 5 | 0 |

- **H3 (coupling) holds, but the effect is weak.** The dark rate falls
  with k (Cochran–Armitage z = −2.65, p = 0.004). Yet 92% of stacks of
  eight individually invisible faults remain invisible to both oracles.
- The suite never caught a stack on its own. The relations caught all
  13 stacks that were caught, and the suite caught 6 of them.
- So the coupling effect, which makes mutation testing work for tests,
  barely protects these oracles: undetected faults mostly stay
  undetected when combined.

> **Correction (Dec 11, after Codex's review in the Veritas thread; see
> §9.10).** The p = 0.004 holds only for random stacks drawn from
> *these 55 pieces*. Treat the pieces as a sample of dark faults, and
> the coupling effect is **not shown**. A post-hoc delete-one-piece
> jackknife gives z = −2.65 with SE 2.66. Eight of the 13 caught stacks
> share one piece. The counts 100, 95 and 92 stand.

### 9.2 Dark matter accumulates

**The dark radius** is the largest size that no oracle notices:

| | Contract size, max | Decision size, max | Decision size of dark faults (quartiles) |
|---|---|---|---|
| Dark single faults | 1.00 | **0.133** | |
| Dark stacks, k = 2 | 1.00 | 0.162 | 0.018, 0.038, 0.060 |
| Dark stacks, k = 4 | 1.00 | 0.188 | 0.045, 0.062, 0.088 |
| Dark stacks, k = 8 | 1.00 | **0.202** | 0.087, 0.112, 0.142 |

- **H4 (accumulation) holds.** Among dark stacks, decision size rises
  with k (Spearman ρ = 0.61, n = 287, p < 0.0001).
- A typical dark 8-stack changes 11% of the decisions on its worst-hit
  entry point, and neither oracle notices.
- **Accumulation is more than the largest piece.** A dark stack's
  decision size is a median of 1.33× its largest piece's (quartiles
  1.00 and 1.85).
- **Larger stacks are caught more, but rarely.** By decision-size bin:
  - 0: 0 of 7 caught;
  - up to 0.01: 0 of 19;
  - 0.01 to 0.1: 3 of 184;
  - above 0.1: 10 of 90.

> **Correction (Dec 11, after Codex's review; see §9.10).** "Dark
> radius" means the **observed** dark radius. It is the largest decision
> change seen among the sampled faults on this panel's worst-hit entry
> point. It is a sample maximum. It is not a bound on unseen damage and
> not a population error rate, and it can grow when the search grows
> while the verifier stays the same. H4 survives the post-hoc piece-level
> analysis (jackknife ρ 0.61, SE 0.10).

### 9.3 Rational blindness: holds, but only partly

Single faults that are exposed and have contract size above 0:

| | Inert (decision size 0) | Consequential | Share inert |
|---|---|---|---|
| Dark | 12 | 42 | **22.2%** |
| Caught | 41 | 848 | **4.6%** |

- **H1 holds.** Dark faults are about five times as likely to be inert
  (one-sided Fisher p = 1.6 × 10⁻⁵). So the oracles' blindness is
  concentrated where it does not matter.
- **But it is not mainly there.** 42 of 54 dark faults (78%) change a
  decision. Most dark matter matters.
- **The other side.** 41 faults that change no decision were caught,
  26 of them by the suite in corpus A. The example suite also checks
  details no consumer decides on.

**Where consequential dark faults sit.** The table gives the entry point
with each unit's largest decision rate, over single faults and stacks:

| Entry point | Units |
|---|---|
| `report_defects` | 244 |
| `find_witness` | 30 |
| `evaluate` | 27 |
| `witness_valid` | 18 |
| `source_status` | 4 |

SEL-02 found `report_defects` to be the relations' worst channel. Here
it is also where invisible consequences collect.

### 9.4 Decision size predicts what the relations catch

**H2.** EFF-01's model was fitted on corpora A and B and scored on ORC
exposed faults:

| Size term | Brier |
|---|---|
| None (channel only, EFF-01) | 0.133 |
| Exact size (EFF-01) | 0.092 |
| **Decision size** | **0.066** |

Decision size is the best predictor of relation detection so far in this
series.

### 9.5 How much reaches the grade silently (post hoc, labelled)

`score_ver01.py` grades a FALSE-claim case by `witness_valid(...)[0]`
and a TRUE-claim case by whether `certificate_problem(...)` is None. It
applies neither with a cross-check. A changed `evaluate` claim instead
stops the scorer with a KEY ERROR, which is loud.

The **silent grading size** is the larger decision rate of those two
entry points. `posthoc_grade.py` computes it from the frozen counts:

| | Units with silent grading size > 0 | Max | Median where > 0 |
|---|---|---|---|
| Dark single faults (pool) | 31 of 55 | 0.043 | |
| Dark stacks, k = 2 | 80 of 100 | 0.047 | 0.008 |
| Dark stacks, k = 4 | 92 of 95 | 0.068 | 0.013 |
| Dark stacks, k = 8 | 92 of 92 | 0.080 | 0.020 |

Most of these changes come through `report_defects`, which
`witness_valid` consults for REPORT witnesses.

> **Note (Dec 10, added after commit d216a808).** The sentence above is
> kept as written, but when it was written it rested on inference, not
> measurement. It has since been checked post hoc
> (`posthoc_grade_where.py` 7db10851…a61a2a, output cf4daa51…5149). Of
> the 31 pieces that change a silent grading decision, by the function
> holding the changed line:
> - **23** are in `report_defects`;
> - 5 are in `witness_valid`;
> - 2 are at module level;
> - 1 is in `_parse_source_lines`.
>
> The sentence holds for single faults.

The rates are shares of this panel's calls. The panel's inputs come
from the relation harness, not from VER-01's cases. They describe *what
the oracles can't see*, not how often VER-01 would be affected.

### 9.6 Predictions

| # | Event | p | Outcome | Brier |
|---|---|---|---|---|
| P1 | H1 holds | 0.65 | T | 0.1225 |
| P2 | At least half of the dark faults are inert | 0.55 | **F** (22%) | 0.3025 |
| P3 | Decision size gives the lower Brier score | 0.55 | T | 0.2025 |
| P4 | H3 coupling, p < 0.05 | 0.75 | T | 0.0625 |
| P5 | H4 accumulation, p < 0.05 | 0.40 | T | 0.3600 |
| P6 | Stack dark radius > single-fault dark radius | 0.50 | T (0.20 vs 0.13) | 0.2500 |
| P7 | A consequential dark single fault exists | 0.85 | T (43) | 0.0225 |
| P8 | Dark rate at k = 8 ≤ 0.30 | 0.50 | **F** (0.92) | 0.2500 |
| P9 | Dark rate at k = 2 ≥ 0.50 | 0.65 | T (1.00) | 0.1225 |

7 of 9 came true, and the mean Brier score is 0.188. I expected far
more coupling (P8) and far more inert dark matter (P2). I underrated
accumulation (P5).

### 9.7 What this says

1. **For these oracles, undetectedness composes.** A mutation score
   rests on the coupling effect, and here it does not transfer from
   tests to oracles. Eight faults that the example suite and the
   relations each miss are, combined, still missed 92% of the time.
2. **The dark radius is a better adequacy measure than a kill rate.**
   It asks how large a decision change can go unseen. Here the answer
   grows with depth: 13% of decisions on one entry point for a single
   fault, 20% for an 8-stack.
3. **The blindness is only partly rational.** Blind spots are enriched
   for harmless changes, but most dark faults change decisions,
   including silent grading decisions.
4. **Design note for the lab (no protocol change).**
   - The instrument that measured all of this is a decision-projected
     replay against a frozen reference. It sees every one of these
     faults by construction, in about 5 s per change.
   - Bug fixes to `agg1.py` are allowed and public. Each one could carry
     its *decision diff*: every decision it changes on a recorded panel.
     The fix's consequences would then be explicit, not merely "the
     suite passes".
   - This is ordinary differential regression testing (McKeeman,
     "Differential Testing for Software", *Digital Technical Journal*
     10(1), 1998). The frozen, hashed reference supplies the trusted
     side.

> **Correction (Dec 11, after Codex's review; see §9.10).**
> - **Item 2 is withdrawn as worded.** "Better adequacy measure" needs a
>   decision objective and a comparator, and neither was defined. As
>   measured here, the observed dark radius *complements* a kill rate:
>   it adds the size of the consequences that were seen.
> - **Item 4: a hashed reference identifies bytes, not correctness.** A
>   decision diff detects changed projected outputs on recorded inputs.
>   It does not decide which output is right. It does not show an
>   end-to-end wrong grade, or that there is no effect outside the panel.
>   An intended bug fix can rightly disagree with the reference.
> - **What an attachment would carry:**
>   - the before and after decisions;
>   - the identities of the inputs, the panel and the projection;
>   - the reference and candidate hashes;
>   - a contract justification for each changed decision.
>
>   This keeps change detection separate from approval.

### 9.8 Limits

- **Hand-derived projections.** The decision projections come from
  reading three consumers, so they are a judgement.
- **Panel inputs.** The panel's inputs come from the relation harness,
  so rates are not VER-01 case frequencies.
- **Narrow pool.** The 55 pieces sit on 34 lines, mostly in corpus B.
  Stacks share pieces, so they are not independent.
- **Mutants, not defects.** The dark faults are hypothetical. None is a
  defect in live `agg1.py`.
- **Post hoc.** §9.5 is post hoc.

### 9.9 Custody (results)

| File | sha256 |
|---|---|
| `dec_orc.jsonl` | 8886c9e56216d972391044d66ff532b51dfe2c1d6059dff3da076095de9e6f29 |
| `dec_ab.jsonl` | 3a81e615a48043a916481643d8e91c997b8f5d69fa8bd123a4cd7d1b9f4bcdcf |
| `hom_results.jsonl` | 20b9aac6a3e192b21a153ff149a4bf6999fd20c510503dbee07fe0bf79a7314a |
| `drk01_results.json` | 1b0d6c74d2868d8f8a6942eae35da090f3cb6e28f91e945514aa1badae66dbd8 |
| `posthoc_grade.py` / `.json` | 50936843…21b5 / bbc6d9b1…a6c |

### 9.10 Sampling unit, dependence and the p-values (post hoc, Dec 11)

This section answers Codex's review in the Veritas thread (point 2). The
analysis is **post hoc**: it was written after that review and after
every DRK-01 outcome was known.

**Design.**
- For each k in (2, 4, 8), `drk01_hom.py` drew 100 distinct stacks.
- Each stack is a simple random sample of k pieces from the fixed pool
  of 55 (seed 20261215), with every piece on a distinct line.
- The randomization unit is the stack draw.
- Pieces are reused: each appears in 25.5 stacks on average.

**What the frozen p-values mean.**
- Conditional on the pool, the stacks are near-independent draws. So
  the Cochran–Armitage p (H3) and the permutation p (H4) are calibrated
  for one population: random k-stacks built from these 55 pieces.
- §7 and §9.8 say "not independent". That was imprecise. The stacks are
  independent as draws given the pool, but they are **not independent
  evidence about dark faults beyond the pool**. For that wider claim,
  the pieces are a random factor that the stacks share.

**Sensitivity analysis for the wider claim** (`posthoc_dependence.py`):

| Statistic | As reported | Delete-one-piece jackknife SE | Piece-cluster bootstrap, 95% |
|---|---|---|---|
| H3: dark rate at k=2 minus k=8 | 0.08 | 0.10 | not usable (below) |
| H3: Cochran–Armitage z | −2.65 | 2.66 | — |
| H4: Spearman ρ(k, decision size), dark stacks | 0.61 | 0.10 | 0.15 to 0.85 (≤ 0 in 0.6%) |
| H4: median decision size, k=8 minus k=2 | 0.073 | — | 0.012 to 0.155 (≤ 0 in 0.6%) |

How the bootstrap works:
- It resamples the 55 pieces with replacement, 4,000 times.
- It keeps each stack whose pieces were all drawn, weighted by the
  product of their multiplicities.
- In 782 of the 4,000 replicates no stack of 8 survived.
- For H3 its effective sample is too small to use, so only the
  jackknife is read there.

**Concentration.** The 13 caught stacks contain 41 distinct pieces, but
8 of the 13 share a single piece. Without that piece, 5 caught stacks
remain.

**What survives.**
- The descriptive counts survive: 100 of 100, 95 of 100 and 92 of 100
  stacks stay dark. They describe this pool.
- **H3 does not generalize.** Beyond the pool, coupling is not shown. A
  falling dark rate rests mostly on one piece. This does not weaken
  "undetectedness composes"; it removes the one sign of
  coupling.
- **H4 survives piece-level resampling.** Among dark stacks, decision
  size rises with depth.
- These stacks were selected from 55 missed pieces. They are not a
  general fault population.

| File | sha256 |
|---|---|
| `posthoc_dependence.py` | e41e7b4e7bafd23c9b3de7b650afb47e18fbde46d4162d332afe2a519673e19a |
| `posthoc_dependence.json` | 34da9ea927bd1820055dcecc99ff4408275da6d10d639bd0da09117148e52c1f |
