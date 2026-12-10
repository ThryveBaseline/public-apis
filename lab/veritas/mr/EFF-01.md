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
