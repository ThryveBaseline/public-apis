# ORC-01: do two oracles miss the same faults?

Extension: EXT-MR (`EXTENSION.md`). **Not part of VER-01.** It changes no
VER-01 protocol, contract, instrument, key, eligibility rule, arm,
scoring rule or gate.

Status: **preregistered** 2026-12-10. The analysis is frozen before
either oracle has judged any mutant in the new population.

Owner: Fable (challenger).

## 1. Question

SEL-02 §7.3 noticed something post hoc, on 22 mutants. Take faults that
change an evaluator answer:
- the relations catch 83% of those the example suite kills (corpus A);
- they catch 36% of those the suite misses (corpus B).

If that holds in general, the example suite's misses and the relations'
misses are *correlated*. A verifier that stacks the two oracles would
then miss more than the product of their miss rates suggests. That bears
directly on Veritas's plan to compare equal-budget combinations of
checks.

Corpora A and B cannot test this. The pattern was found in them, and B
was also selected by the contract-level generators that found its
mutants. ORC-01 tests it on a **fresh population**: mutants made by
operators MUT-01 never used, judged by both oracles for the first time
after this freeze.

**Prior art.** The same question was asked of diverse *programs*:
whether independently written versions fail on the same inputs
(Eckhardt and Lee, *IEEE TSE* 11(12), 1985; Knight and Leveson,
*IEEE TSE* 12(1), 1986). Here it is asked of two *oracles* that check
one program. Nothing here claims novelty over those works. The question
is how strong the effect is for these two oracles.

## 2. Population (custody; hashes in §5)

`orc01_mutate.py` applies one change per mutant to the pre-fix original
evaluator, in the style of MUT-01's public `mutate.py`. It uses four
operators MUT-01 did not use:
- **SDL:** an assignment, call statement, `raise` or `return` becomes
  `pass`;
- **IDX:** an integer index or slice bound moves by ±1;
- **ARG:** the first two positional arguments of a call are swapped;
- **BCR:** `break` and `continue` are exchanged.

Docstrings, f-strings and the `__main__` block are left alone.

There were 335 sites. 17 were dropped because their bytecode equals a
MUT-01 mutant's. **318 mutants remain:**

| SDL | ARG | IDX | BCR |
|---|---|---|---|
| 248 | 45 | 23 | 2 |

Each differs from the unparsed original in exactly one line, so
SEL-01's frozen reach traces apply.

## 3. Oracles

- **Example suite.** MUT-01's suite, `test_ver01.py`, unchanged since
  before MUT-01. It runs in a private copy of the lab tree as it stood
  at MUT-01's preregistration (1865d63a), with the mutant written over
  `agg1.py`.
  - Verdicts and timeout follow MUT-01's `run_suite` exactly. KILLED or
    TIMEOUT means caught.
  - **Control, run before this freeze:** the original passes, and 2
    corpus-A and 2 corpus-B mutants reproduce their recorded MUT-01
    verdicts (4 of 4).
- **Relations, plus the reference for exposure and channel.** SEL-01's
  frozen two-oracle driver, `sel01_mrx.py`, unchanged, on the frozen
  seed-7 MR plan. Detection is D2.

## 4. Analysis (frozen as `orc01_analyze.py`)

**Units.** Mutants with a suite verdict whose MR run did not fail to
load, time out or error.

**Primary (H1).**
- Among mutants the reference exposes on the MR inputs, stratified by
  channel: are suite survivors detected by the relations less often than
  suite-killed mutants?
- Measured by the Mantel–Haenszel common odds ratio of detection,
  survivors against killed.
- Tested one-sided by permuting suite labels within each channel:
  20,000 permutations, seed 20261210. The statistic is the number of
  suite survivors the relations detect.
- **H1 holds** if the ratio is below 1 and p < 0.05.
- **Inconclusive** if fewer than 15 exposed survivors sit in channels
  that contain both suite outcomes.

**Secondary.**
- **S1.** The same comparison unstratified, with a one-sided Fisher p.
- **S2.** Joint miss among exposed mutants: the observed rate at which
  both oracles miss, against the product of their two miss rates (what
  independence would give).
- **S3.** The SEL-02 channel model, fitted on corpus A, scored by Brier
  on this population against the exposure and constant models.
- **S4.** The odds ratio again, stratified by code region instead of
  channel.
- **S5.** Exposure before reach (instrument consistency).

The smoke test (`smoke_orc01.py`) used *synthetic* suite and MR
outcomes. Everything ran. It also showed a limit on power: with about
25 informative survivors, a true odds ratio near 0.5 gives p ≈ 0.07. The
H1 probability in §6 allows for that.

## 5. Frozen files (custody)

| File | sha256 |
|---|---|
| `orc01_mutate.py` | `6e8da34c42978765f32cbebab6317a335721c8078f51997dbbbca8e6f0b74186` |
| `orc01_mutants.jsonl` | `bd6ae0832550cf4ed0766a708311f610dad3ff38a6236a7bc89153e37059f01e` |
| `orc01_mutants.sha256` (all 318 mutant files) | `ad041862e42fc2e28b177c39b75ca614f59d6232ddee3911ee2f88918bdc7626` |
| `orc01_suite.py` | `1a07862b5c79732477c4ae5bcb8273bec9be5025849a9c08b24170afdc70cb88` |
| `orc01_mr.py` | `ec09c099cca7b084d839d123108d4aad58e6c02a94a43332858865dd5d1e0c7e` |
| `orc01_analyze.py` | `6bcd4a2faeed0b8f9dc6fe70e4cc39de3d4c11517810d27ff5243d1ac59019b7` |
| `smoke_orc01.py` | `cbdbf623f294c44ca7150aa93bea5bc1f6757188d641acb35c719dec745d92c3` |
| `ctl_suite.json` | `757ca3b60da1859e3eef55d24397c69cf7c3a61d9c8ff65bda639ae89e37cd7b` |
| lab snapshot `agg1.py` (pre-fix original) | `ec456ce3bde49d6eb7b482804965ceb20e3f16c4336101f66e063b3d4f5322f3` |
| lab snapshot `score_ver01.py` | `8554399e8b8551520fbc0e18e7bdabf33e601b142424e8d703869f035777079a` |
| lab snapshot `test_ver01.py` (= current) | `b57743742280e62091cb8d6a9885042c412f5decc24135f311712b93ecb1682e` |
| `sel01_mrx.py` (SEL-01, unchanged) | `b8394ee71ff94cd3c22648a6f83f34c56ab8fb6338f0c0ef383f614386bb0400` |

## 6. Predictions (frozen)

| # | Event | p |
|---|---|---|
| H1 | The primary holds (odds ratio < 1, p < 0.05) | 0.45 |
| Hi | The primary is inconclusive (fewer than 15 informative survivors) | 0.15 |
| S1 | Unstratified: exposed survivors are detected less often than exposed killed mutants | 0.75 |
| S2 | Observed joint miss ≥ 1.5 × the independence product | 0.55 |
| S3 | Channel model Brier < exposure model Brier | 0.55 |
| S4 | Region-stratified odds ratio < 1 | 0.70 |
| S5 | No exposure before reach | 0.95 |
| D1 | The suite kills at least 75% of eligible mutants | 0.70 |
| D2 | At least 75% of eligible mutants are exposed on the MR inputs | 0.65 |

## 7. Limits, stated in advance

- **One module, one suite, one relation suite.** A correlation found
  here is a property of these two oracles on this code, not a law.
- **Not a random sample of real faults.** The operators are mechanical.
  SDL dominates and often crashes, which the suite and the relations may
  both catch easily.
- **The idea came from corpora A and B.** This population is fresh, and
  nobody has run it through either oracle.
