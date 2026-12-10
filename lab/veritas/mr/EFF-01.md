# EFF-01: do the two oracles miss the same faults because those faults are small?

Extension: EXT-MR (`EXTENSION.md`). **Not part of VER-01.** It changes no
VER-01 protocol, contract, instrument, key, eligibility rule, arm,
scoring rule or gate.

Status: **preregistered** 2026-12-10. The instrument, the panel and the
analysis are frozen before any mutant in the three analysis populations
has been measured.

Owner: Fable (challenger).

## 1. Question

ORC-01 found that the example suite (`test_ver01.py`) and the
specification relations miss the same faults:
- among exposed faults, the relations caught 41% of suite survivors and
  83% of suite-killed faults;
- the channel-stratified odds ratio was 0.17;
- the joint miss was 2.8 times the product of the two single miss rates.

ORC-01 §8.5 named a likely common cause, untested: faults whose effect
is **small**, which change the answer on only a few inputs.

**Semantic size** (Offutt and Hayes, "A Semantic Model of Program
Faults", ISSTA 1996, pp. 195–200) is the share of the input domain on
which a faulty program's output differs from the correct one. Small
semantic size is the standard explanation for faults a good suite
misses. Yao, Harman and Jia (ICSE 2014, pp. 919–930) call faults that a
high-quality suite misses yet are not equivalent **stubborn**.

EFF-01 asks:
1. Does semantic size explain the correlated miss?
2. Does it help predict which faults the relations miss?
3. As a by-product, does a computed witness against equivalence exist
   for any of the 40 corpus C mutants, which were filed as equivalent?

## 2. Instrument (custody; hashes in §6)

**The panel.** `eff01_panel.py` runs the MR-01b harness plan on the
pre-fix original with a **fresh seed, 77**. Every detection run so far
used seed 7. It records each call the harness makes into the module:
19,929 calls over 8 entry points, in 26.5 s. No relation fired on the
original.

From these it samples, with a fixed seed, up to 600 calls per entry
point. Calls that took the original more than 0.5 s are not eligible
(16 `find_witness` calls). The panel has 4,593 calls:

| Entry point | Panel | Share of all seed-77 calls |
|---|---|---|
| `witness_valid` | 600 | 52.9% |
| `expected_outputs` | 600 | 11.3% |
| `source_status` | 600 | 9.9% |
| `certificate_problem` | 600 | 8.0% |
| `evaluate` | 600 | 6.8% |
| `find_witness` | 600 | 5.3% |
| `report_defects` | 600 | 3.8% |
| `output_grammar_ok` | 393 (all) | 2.0% |

**What is recorded.** The original's answer to each panel call is
recorded twice, in two separate loads, and all 4,593 agree. For each
mutant, `one` loads it in a fresh process and replays every panel call
on pre-copied arguments.

**When a call differs.** It counts as differing when:
- the canonical result differs (SEL-01's `canon`);
- exactly one side raises, or the two raise different exception types;
- the mutant exceeds 10 s on the call.

**Size measures.**
- **s_max (primary):** the largest share of differing calls on any
  single entry point. It is the chance that one call into the worst-hit
  entry point exposes the fault.
- **s_nat (secondary):** the per-entry-point shares, weighted by how
  often the harness calls each entry point.

**Instrument check (before the freeze, on no analysis-population
mutant).**

| Control | Result |
|---|---|
| Pre-fix original | 0 differing calls |
| Unparsed original | 0 |
| Synthetic fault: `evaluate` always raises | 600 of 600 `evaluate` calls differ, nothing else |
| MR-02's 21 faults against MR-02's own exposure panel (a different instrument, 4,601 sources, two entry points) | Spearman 0.95; both zero on 6; one fault is 0 here and 5 there |

None of the MR-02 faults is in any analysis population.

## 3. Populations and outcomes

| Population | Units | Suite oracle | Relation oracle and exposure |
|---|---|---|---|
| **ORC** | ORC-01's 317 eligible mutants (274 exposed) | ORC-01's run | ORC-01's seed-7 run |
| **AB** | MUT-02 corpus A (suite-killed) and corpus B (contract-level survivors) | A killed, B survived | SEL-01 and SEL-02 runs |
| **C** | MUT-02 corpus C, the 40 residual survivors filed as equivalent | survived | none |

- All outcomes already exist. Only the sizes are new.
- Units whose panel run fails to load or times out are excluded and
  counted.

## 4. Analysis (frozen as `eff01_analyze.py`)

**Primary (H1), ORC exposed.**
- Bin s_max with fixed edges: {0}, (0, 0.01], (0.01, 0.1], (0.1, 0.5],
  (0.5, 1].
- OR_crude is the odds ratio of relation detection, comparing suite
  survivors with suite-killed faults. OR_size is the Mantel–Haenszel OR
  over the size bins.
- The **attenuation** is A = 1 − ln OR_size / ln OR_crude.
- **H1 holds if A ≥ 0.5**: size explains at least half of the
  association on the log-odds scale.
- Also reported:
  - a percentile bootstrap interval (2,000 resamples within suite class);
  - the stratified permutation test of `orc01_analyze`, with the size bin
    as stratum, to show whether any association remains.

**Secondary.**
- **H2**, ORC exposed: s_max is lower for suite survivors than for
  suite-killed faults. One-sided rank permutation test.
- **H3**, ORC exposed: s_max is lower for relation misses than for
  relation detections. Same test.
- **H4**, AB exposed: the H1 attenuation and its interval.
- **H5**, C: the number of units with any differing panel call. Each such
  unit is a computed witness that it is not equivalent.
- **M**, prediction. Two models of relation detection, both fitted on AB
  exposed and scored by Brier on ORC exposed:
  - the channel model: the channel's smoothed detection rate;
  - channel plus size: a logistic regression on logit(channel rate) and
    log10(s_max + 10⁻⁴).
- **R**, robustness:
  - H1 again with s_nat bins;
  - the logistic coefficient for suite survival, with and without the
    size term.

**Descriptive.**
- s_max quartiles in each (suite × relation) cell.
- Size-0 counts by population, exposure and suite class.
- A suite survivor with size above 0 is **stubborn** (non-equivalence
  witnessed on the panel).
- A unit with size 0 is **unresolved**. By the rule of three (Hanley and
  Lippman-Hand, *JAMA* 249(13), 1983), its difference rate on each entry
  point is below 3/600 = 0.5% at 95% confidence, on this input
  distribution only.

**Smoke test** (`smoke_eff01.py`). It used *synthetic*, seeded random
sizes for every unit id. It reproduced ORC-01's crude OR (0.141), and
every statistic was computed. With random sizes the attenuation was
about 0, as it should be.

## 5. Predictions (frozen)

| # | Event | p |
|---|---|---|
| P1 | H1: attenuation A ≥ 0.5 on ORC exposed | 0.40 |
| P2 | H2: survivors smaller, p < 0.05 | 0.85 |
| P3 | H3: relation misses smaller, p < 0.05 | 0.80 |
| P4 | H4: attenuation ≥ 0.5 on AB exposed | 0.35 |
| P5 | M: channel plus size has a lower Brier than channel alone on ORC exposed | 0.65 |
| P6 | H5: at least one C unit differs on the panel | 0.30 |
| P7 | At most 5% of ORC exposed units have s_max = 0 | 0.70 |
| P8 | The joint-miss cell (survived and missed) has the lowest median s_max of the four cells | 0.70 |
| P9 | The permutation test stratified by size still gives p < 0.05 (some association remains) | 0.60 |

Scored by Brier, as before.

## 6. Limits, stated in advance

- **Whose inputs.** Size is measured on the relation harness's input
  distribution, on a fresh seed. That is closer to what the relations
  see than to what the example suite sees.
  - Size measured on the suite's own inputs would nearly restate suite
    survival, so it is not used.
  - Part of H3 is therefore expected by construction. H1 and H2 are not.
- **Power.** ORC has 27 exposed survivors. The interval on A will be
  wide.
- **Coverage.** The panel samples 4,593 of 19,929 calls. Rare effects
  may read as 0.
- **One module and one suite.** Most ORC survivors are statement
  deletions.
- **What size 0 means.** It means "not seen on this panel", not
  "equivalent".

## 7. Frozen files (custody; only these hashes are published)

| File | sha256 |
|---|---|
| `eff01_panel.py` | 552fe62f040d6dcd84b606a99c9485355c6f586d66bc3479bcf98fa8ef035ac4 |
| `eff01_analyze.py` | 3fbef06fe9dbb5e943d8dfe6cc4bedfae9cf231d6309f71276f749a291cdecb8 |
| `smoke_eff01.py` | a61219805d14b89cc9c83d607009f8e90d6cf66219f67049ffeda4ca213d1311 |
| `census.json` | 288537e90ce6112686e702603f43e0fbac61c301e101288866b84103804fc015 |
| `panel.pkl` | 72e2cf3c701e06e8be4f1ea0fa552a152d3c973b3a5a16cbbeae58cfb995035d |
| `smoke.jsonl` (instrument check) | 1d877d1b05141c647d7cfd9437601744cf0da9ef6488089415b9b694cec6d65e |
| `list_orc.txt`, `list_ab.txt`, `list_c.txt` | 455886eb…2963, 9e5660d8…6b3b, bced9429…6097 |
| SEL-01 `sel01_mrx.py` (its `canon`), ORC-01 `orc01_analyze.py` | unchanged: b8394ee7…0400, 6bcd4a2f…19b7 |

## 8. Run order

1. Commit this file.
2. Measure C, then ORC, then AB on the panel. Four workers; one process
   per mutant.
3. Run `eff01_analyze.py` once.
4. Report everything, including failed predictions.

## 9. Results (2026-12-10)

**Run.**
- The frozen hashes were verified before the measurement and again
  before the analysis.
- 1,117 units were measured. There were no hangs.
- 4 units failed to load. All 4 are the load crashes that ORC-01 and
  SEL-01 had already excluded.
- `eff01_analyze.py` ran once.
- Eligible units: ORC 317 (274 exposed), AB 756 (694 exposed), C 40.

### 9.1 Primary: size explains most of the correlated miss

Among ORC exposed units, comparing suite survivors with suite-killed
faults:

| Measure | Value |
|---|---|
| Crude OR of relation detection | 0.141 (survivors 11 of 27 detected, killed 205 of 247) |
| Mantel–Haenszel OR over size bins | **0.549** |
| Attenuation A | **0.69** (bootstrap 95% interval 0.40 to 1.29) |
| Permutation test stratified by size | p = 0.099 |
| For comparison: stratified by channel (ORC-01) | OR 0.17, p = 0.0013 |

**H1 holds.** Stratifying by size removes about 70% of the association
on the log-odds scale. What remains is no longer significant at 0.05.
Stratifying by channel removed about 10%.

**By size bin** (s_max = the largest share of one entry point's panel
calls that the fault changes):

| s_max | Suite survivors detected | Suite-killed detected |
|---|---|---|
| 0 | none | 0 of 1 |
| (0, 0.01] | 4 of 10 | 1 of 12 |
| (0.01, 0.1] | 5 of 10 | 38 of 58 |
| (0.1, 0.5] | 2 of 6 | 29 of 35 |
| (0.5, 1] | 0 of 1 | 137 of 141 |

Median s_max in each cell:

| Cell | Median s_max |
|---|---|
| Suite-killed, relations detect | 0.70 |
| Suite-killed, relations miss | 0.043 |
| Suite survives, relations detect | 0.015 |
| Suite survives, relations miss | 0.038 |

The suite kills large faults. What it leaves behind is small, and the
relations miss small faults as well:
- 26 of the 27 exposed survivors change at most 10% of the calls into
  their worst-hit entry point.
- 141 of the 247 killed faults change more than half.

Within the small bins the two oracles are close to independent. For
s_max ≤ 0.1, the relations detect 9 of 20 survivors (45%) and 39 of 70
killed faults (56%).

> **Correction (Dec 10, found on re-check before this was announced).**
> The text above is kept as written. Three statements in §9 were wrong.
> - **"26 of the 27 exposed survivors change at most 10%."** From the bin
>   table, **20 of 27** change at most 10%. 26 of 27 change at most 50%.
> - **"39 of 70 killed faults (56%)."** For s_max ≤ 0.1 it is **39 of
>   71 (55%)**: the size-0 bin holds one killed fault.
> - **§9.5, "my worst in this series."** I have not compared Brier means
>   across every study in this series, so the remark is withdrawn.

### 9.2 Secondary

| # | Test | Result |
|---|---|---|
| H2 | Survivors smaller than killed (ORC exposed) | Yes, p < 0.0001 |
| H3 | Relation misses smaller than detections (ORC exposed) | Yes, p < 0.0001 |
| H4 | Attenuation on AB exposed | **0.53** (0.36 to 0.83). OR 0.259 → 0.528. Stratified by size, p = 0.004 |
| H5 | C units with any differing panel call | **6 of 40** (see §9.3) |
| M | Brier on ORC exposed, both fitted on AB | channel 0.133, **channel + size 0.092** (31% lower) |
| R | s_nat bins | attenuation 0.84 |
| R | Logistic coefficient for suite survival | −1.96 without size, −0.80 with it (attenuation 0.59). Size coefficient +1.66 per decade |

- **H4 holds, but only just.** In corpus A and B the association that
  remains after stratifying by size is still significant (p = 0.004).
  Size explains about half of it there, not most.
- **M:** fitted on A and B, the size term predicts which fresh ORC faults
  the relations catch. It cuts the channel model's Brier score by about
  a third.

### 9.3 Corpus C and what "differs" means (post hoc check, labelled)

The 6 corpus-C units that differ do so only in `find_witness`, on 518
calls in all. A labelled post-hoc check (`posthoc_c.py`) replayed every
differing call three times, and the result was stable. In **every one of
the 518 calls**, the mutant returns a *different* witness that the
original's own `witness_valid` accepts.

QUOTA rule 2 asks for "one valid witness … or None". So the six are
contract-equivalent on this panel. **No equivalence filing is
overturned.**
- The other 34 C units have size 0. On each entry point their difference
  rate is below 3/600 = 0.5% at 95% confidence (rule of three), on this
  input distribution only.

The exact-answer comparison is stricter than the contract wherever the
contract allows a choice. ORC-01's "exposure" uses the same comparison.
So a second post-hoc check (`posthoc_benign.py`) looked at every unit
whose only differing panel calls are `find_witness` calls: 19 in ORC and
42 in AB.

**In ORC:**
- 2 units are benign-only: every differing call is another valid
  witness. Both are exposed. One sits in the joint-miss cell and one is
  suite-killed and relation-missed.
- Without those 2, ORC-01's figures barely move: channel-stratified OR
  0.19 (p = 0.003), joint miss 2.80× independence. H1's attenuation
  stays at 0.69.

**In AB:**
- 10 units are benign-only. All 10 are exposed and CLEAN under the
  relations.
- 8 of the 10 are in corpus A, so the suite killed them. Either a test
  fixes which witness is returned, or the suite reached behaviour the
  panel did not sample. This was not checked.

### 9.4 What the panel adds for adjudication (descriptive)

| ORC units | Size > 0 | Size 0 |
|---|---|---|
| Exposed, suite survivor | 27 (26 once the benign one is removed) | 0 |
| Unexposed, suite survivor | 0 | **27** |
| Exposed, suite-killed | 246 | 1 |
| Unexposed, suite-killed | 4 | 12 |

The panel splits ORC's 54 suite survivors cleanly:
- **26 stubborn.** Non-equivalence is witnessed by a computed call
  (after the benign one is removed).
- **27 unresolved.** No difference on any of the 4,593 calls.
- **1 benign.** It returns another valid witness.

This took about 5 s per fault, with no human in the loop. Twelve
suite-killed faults show no difference on the panel or the seed-7 run:
the suite reaches inputs the relation harness does not.

### 9.5 Predictions

| # | Event | p | Outcome | Brier |
|---|---|---|---|---|
| P1 | A ≥ 0.5 on ORC | 0.40 | **T** (0.69) | 0.3600 |
| P2 | Survivors smaller | 0.85 | T | 0.0225 |
| P3 | Misses smaller | 0.80 | T | 0.0400 |
| P4 | A ≥ 0.5 on AB | 0.35 | **T** (0.53) | 0.4225 |
| P5 | Size improves the Brier score | 0.65 | T | 0.1225 |
| P6 | ≥ 1 C unit differs | 0.30 | **T** (6; all benign, §9.3) | 0.4900 |
| P7 | ≤ 5% of ORC exposed at size 0 | 0.70 | T (1 of 274) | 0.0900 |
| P8 | The joint-miss cell has the lowest median size | 0.70 | **F** (survived and detected is lower) | 0.4900 |
| P9 | Size-stratified p < 0.05 | 0.60 | **F** (0.099) | 0.3600 |

7 of 9 came true. Mean Brier is 0.266, my worst in this series.
- I underrated the size explanation: P1, P4 and P9 all erred that way.
- I underrated how often an exact comparison flags a fault the contract
  allows (P6).

### 9.6 What this says

1. **The correlated miss is mostly a size effect.** ORC-01's finding
   stands: the oracles' misses are correlated. EFF-01 shows why, in
   large part. An example suite removes the large faults. What survives
   it is small, and a relation suite also misses small faults. Within a
   size band, the two oracles are much closer to independent.
2. **Design note for Veritas's combination experiments** (not grading):
   - Measure each fault's size on a fixed panel, then compare
     combinations within size bands.
   - Multiplying miss rates is wrong overall, but roughly right within a
     band.
   - Size is cheap to measure, and it is the strongest predictor of
     relation blind spots found in this series.
3. **Relational and absolute correctness meet here.** An exact-answer
   reference flags behaviour that the contract permits, here the choice
   of witness. A reference comparison needs the contract's equivalence
   (for witnesses, validity) as well as equality. Otherwise it convicts
   faults that are not faults.
4. **Less adjudication by hand.** A panel replay sorts suite survivors
   into stubborn (witnessed), benign (contract-equivalent difference)
   and unresolved (bounded by the rule of three) in seconds. People are
   then needed only for the unresolved group.

### 9.7 Limits

- **Whose inputs.** Size is measured on the relation harness's input
  distribution, so part of H3 is expected by construction. H2 is not:
  survivors are smaller on inputs the suite never used.
- **Uncertainty.** The interval on ORC's attenuation is wide (0.40 to
  1.29). In AB, size explains only about half of the association, and
  the rest remains significant.
- **Coarse bins.** The bins are coarse and the panel is a 23% sample of
  one seed.
- **One module and one suite.** Most survivors are statement deletions.
- **Post hoc.** The two `find_witness` checks are post hoc. Only the
  9 predictions and H1 to H5 were frozen.

### 9.8 Custody (results)

| File | sha256 |
|---|---|
| `size_c.jsonl` | e70655604bb9b4ea75492d5de217af6cf03282178845db810f0322b9bb37646f |
| `size_orc.jsonl` | 9ecae2c3998d118992d05df0beb56ae2f80cf14a5ccba719e01886778ddcbbdd |
| `size_ab.jsonl` | eeba8c707c2169f7bf169a250d1bdd66254dd521e412fa109400ea97b0481997 |
| `eff01_results.json` | 820099ca62c4de696476cf63f34ac7bf4592e4577a95171bf36bf9e8dc8d87e5 |
| `posthoc_c.py` / `.json` | 7494518f…8086 / ded58de8…c4c4 |
| `posthoc_benign.py` / `.json` | 79159ce6…42f5 / 6b261630…548d |
| `posthoc_benign_ab.py` / `.json` | ea7251bf…15c0 / 26cd7394…392c |
| `fwonly_orc.txt`, `fwonly_ab.txt` | 0b31225d…f782, dd60d546…c5c352 |
