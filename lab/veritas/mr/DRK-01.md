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
