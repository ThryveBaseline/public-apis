# Second audit of the ARC-18 code

Scope: `arc18/` as it stands, read in full and run on the four datasets in `data/` and on synthetic fleets. Every witness is a script under `work/`, run from the audit folder as `OPENBLAS_NUM_THREADS=1 python3 -s -B work/<script> [arguments]`; printed output is kept in `work/out_*.log` and `work/out/`. `work/wl.py` holds the helpers and asserts that the code is loaded from `arc18/`. Nothing outside `work/` was changed. About 60 CPU-minutes were used.

The scripts in `before/` were not used: they load `arc18/` (not `before/`), replay the old stopping rule and one-part drift, and `before/lib2.py` no longer imports (it reads `fleet18.ITERS`).

Two findings are ranked A, one B, six C. Seven of the nine claimed changes are made and correct. Change 9 is made and half works (finding 1). Change 1 is exact, but the rival is still weaker than the learner in its grid with three inputs (finding 2).

## The nine claimed changes

| | made | correct | witness |
|---|---|---|---|
| 1 GAMM has the learner's drift | yes | yes: the arrays are identical (largest difference 0.0, two parts each) | `work/t07_gamm_rc.py` (1) |
| 2 `reduce` | yes | yes, see "sound" | `work/t02_reduce.py` |
| 3 RC by `fleet18.fit` | yes | converged in the criterion; finding 5 | `work/t07_gamm_rc.py` (2) |
| 4 floor of 0.001 | yes | yes; one sentence overstates it, finding 6 | `work/t11_analyse.py` |
| 5 pool rules | yes | yes; finding 7 | `work/t10_pool.py` |
| 6 derangement, CV refits, T18d0, planted (g) | yes | derangement yes (1,200 draws); CV refits and (g) by reading only | `work/t12_misc.py` (b), `work/t13_leak.py` |
| 7 failed kind left out | yes | yes; finding 8 | `work/t12_misc.py` (a) |
| 8 `climb` | yes | yes, see "sound" | `work/t03_climb.py` |
| 9 two starts | yes | **half: moving the line works; the candidates' second start does not reach the line's optimum (finding 1)** | `work/t18_moved.py`, `work/t04_optima.py`, `work/t08_guards.py` |

## Findings

**1. [A] `fleet18.tool`: the evidence still depends on which optimum a fit found, and the rehearsal's one control adoption is such a case.**

Where: `arc18/fleet18.py`, `tool` (`two`, lines 246-248, and the fold loop) and `fit` line 175. A given start takes the line's variances but sets the smoothness to 1.0, so the candidate does not start at the line's fit.

Witness: `work/t08_guards.py` part (a) (`work/out_t08.log`). Grunfeld, spread, seed 3, control, additive against the line, margin 6.55. Entries for folds 0 and 2: criterion, fitted spread of levels, evidence of the fold's left-out subjects. For folds 1 and 3: the evidence only.

| fold | line | additive as kept | additive from another start |
|---|---|---|---|
| 0 | 42.81, 1.17, +3.35 | 38.06, 0.87, +6.58 | 38.61, 1.17, +3.36 |
| 2 | 49.50, 1.11, +4.99 | 43.89, 0.69, +8.22 | 45.30, 1.11, +4.99 |
| 1 and 3 | -0.97 and -9.44 | -0.96 and -9.31 | the same within 0.02 |

- Summed evidence: +6.60 as coded (adopted); +0.05 with the additive kind at its highest criterion; +3.30 with the coded rule and tight stops; +0.17 with the repair below.
- In folds 0 and 2 both coded starts of the additive kind ended at the lower of two optima of its own criterion (0.55 and 1.41 under). The start "from the line's variances" went there too (38.03 and 43.88).
- It is "which optimum", not "stopped short": 3,000 plain steps more on every coded fit leave +6.57 (`work/out_t04_c.log`).

Wider, `work/t04_optima.py` on nine cells (Grunfeld's four cells with its own inputs and with the control's, Gasoline spread 1):
- In 33 of 300 fold fits one of four more starts ended more than `MODE` above the coded fit.
- With every fit at the highest criterion of six starts, the evidence of some kind moved by more than 1 in 6 of 9 cells; with tight stops (gain under 1e-6) in 3 of 9. The choice changed in 1 of 9, the cell above.
- Grunfeld shared 1, control, fold 0: the line's coded fit sits at 34.24 where another start reaches 54.65 (left-out evidence -10.75 against -16.73). The candidates sit in the same low basin, so the coded evidence is near 0; at the best of six starts f(x1) reads -22.81.
- Grunfeld spread 3, own inputs: f(z1-z2) is +0.06 as coded and +12.36 at the best of six starts. In fold 3 the extra starts found a higher optimum for the line (90.45 to 92.61, left-out evidence -4.40 to -16.70) and none for this kind. The additive kind stays first (+23.57, +22.12).
- So two optima of one model 2 units apart in criterion differ by 12 in left-out evidence, against a margin of 6.55. The higher optimum is not always the one with the better left-out evidence, so "more starts, highest criterion wins" is not a cure by itself: line and candidate must sit in the same basin.

The other half of change 9 works. `work/t18_moved.py`, four control cells where the line was moved: the audit's copy is identical to the tool, and the move turned two would-be adoptions into the line (Grunfeld spread 7: +8.04 to +5.15; spread 20: +8.02 to +5.03).

Why A: B8. The rehearsal's 19 of 20 is exactly 95%, and this adoption is the one. Adoptions near the margin also feed B10 and T18's errors. The near cases at hand held:
- Gasoline spread 1, f(x1) +7.50 against 6.91: tight +7.14, best of six +7.42.
- The one-input choice on sleepstudy and kenward.cattle: no missed optimum in 64 fold fits (`work/t15_more.py`).

Fix: give every candidate a third start at the line's own fit (the line's S, noise and drift variances, smoothness 1e-4, so the curve begins as the line's straight line) and keep the highest criterion of the three. `work/t09_third_start.py` (`work/out_t09.log`), `work/t15_more.py`:

| cell | coded | with the third start |
|---|---|---|
| Grunfeld spread 3 control | additive +6.60 | line (additive +0.17) |
| Grunfeld spread 3 own | additive +23.57 | additive +23.53 |
| Gasoline spread 1 own | f(x1) +7.50 | f(x1) +7.50 |
| Grunfeld spread 1 own | line | line |
| Grunfeld shared 6 control, two null fleets (finding 3) | adopted | unchanged |

Then run the rehearsal again. The README's "one control adoption remains" and its reading would go.

**2. [A] `real18.gamm` with three inputs: the rival's grid of 5 knots an input costs it as much as the learner's whole advantage on the one three-input panel at hand.**

Where: `arc18/real18.py`, `GK = {1: 12, 2: 7, 3: 5}`, against `fleet18.KNOTS = 16`.

Witness on real data: `work/t19_knots_real.py 1`, `2`, `3`, then `sum` (`work/out_t19.log`). GAMM's held-out error on Gasoline spread cells:

| seed | 5 knots (coded) | 6 knots | log(5 / 6) |
|---|---|---|---|
| 1 | 0.2224 | 0.2374 | -0.065 |
| 2 | 0.3763 | 0.2590 | +0.374 |
| 3 | 0.2350 | 0.1908 | +0.208 |
| mean | | | +0.172 |

The rehearsal's advantage of T18 over GAMM on this dataset is +0.17. Three cells of one dataset, and the sign is not uniform, so this shows sensitivity, not a new estimate.

Witness on a planted world: `work/t12_misc.py` (c), `work/t16_knots.py`. 40 subjects, windows of 8, three inputs, additive truth:

| world | T18a | ADD | GAMM, 5 knots | GAMM, 6 knots | log(GAMM / T18a) |
|---|---|---|---|---|---|
| 1.2 sin(2.5 x1) + x2²/6 - 0.3 x3 | 0.1066 | 0.1055 | 0.1493 | 0.1311 | +0.337, +0.207 with 6 |
| sin(2 x1) + x2²/6 - 0.3 x3 | 0.1201 | 0.1198 | 0.1370 | not run | +0.132 |

Why A:
- Four of the five rehearsal datasets have three inputs (`data/pool_multi.csv`). T18 against GAMM reads -0.04 on the two-input one and -0.01, +0.26, +0.26, +0.17 on the others (`rehearsal/analysis18.txt`).
- B1 and B2 are verdicts on this comparison; B2's threshold is +0.10 and the rehearsal reads +0.128.
- GAMM is the rehearsal's strongest single form and the chooser can pick it, so B3, B4 and B15 lean on it too.
- The planted check (e) covers two inputs only.

The rest of the rival's fitting is not weaker (`work/t07_gamm_rc.py` on six development cells, output in `work/out_t06_d.log`; `work/t14_rehearsal_scan.py`):
- Starts and stopping: 1,500 plain steps more on every fit move its error by at most 0.017 in log; four more starts by at most 0.022 (criterion gained at most 0.26). T18l's advantage over GAMM is -0.226 coded, -0.223 longer, -0.229 wider.
- Bounds: 0 of 56 smoothing parameters at the lower bound in the rehearsal, 24 at the upper (a straight line, as the learner's floor).
- Cap: 1 of 20 rehearsal fits at the cap (Produc, not here).

Fix: 6 knots for three inputs (11 to 18 s a Gasoline cell against 2 to 14 s), or let GAMM take the grid with the higher restricted criterion per cell, and add a three-input additive world to `planted18.py`. If 5 is kept, register it as a limit and print the 6-knot figure beside every B1 and B2 line.

**3. [B] False adoption: rare on null fleets, but the control can leave the line by absorbing an outlying subject's level, and B8 will turn on how many ten-subject fleets the pool holds.**

(a) `work/t05_null.py` then `sum`: 224 null fleets (own level, own random walk in time, two positive inputs, windows of 8 from 20 occasions). Bounds from `work/t17_bounds.py`.

| subjects | inputs smooth in time | inputs differing in level | all | 95% bounds |
|---|---|---|---|---|
| 10 | 0 of 60 | 2 of 60 | 2 of 120 | 0.2% to 5.9% |
| 20 | 0 of 40 | 0 of 40 | 0 of 80 | 0 to 4.5% |
| 50 | 0 of 12 | 0 of 12 | 0 of 24 | 0 to 14.2% |

- One adoption had well-behaved levels, the other one outlying subject. Evidence +10.73 and +10.10 against 6.55, both stable to starts (+10.64, +9.35) and to tight stops (+10.85, +8.37).
- Held-out error against the line's: -0.035 and -0.056 in log, a loss of 3.5% and 5.6%.
- Nine of 224 were over the margin or within 2 of it; none with inputs smooth in time came within 0.46.

(b) `work/t06_control.py` then `sum`: the registered control, `real18.run("T18n", ...)` on the cell's arrays.

| | left the line | note |
|---|---|---|
| Grunfeld spread, seeds 1-24 | 1 of 24 | seed 3: finding 1 |
| Grunfeld shared, seeds 1-6 | 1 of 6 | seed 6: f(x1) +9.52; best of six starts +9.54; tight +9.80; no missed optimum |
| Gasoline spread 1-9, shared 1-2 | 0 of 11 | closest 2.02 under the margin |
| all | 2 of 41 (4.9%; bounds 0.6% to 16.5%) | Grunfeld 2 of 30, or 1 of 30 without the artefact |

Three more Grunfeld cells ended within 1.6 of the margin (seeds 7, 19, 20), two of them only because the line was moved (finding 1).

The README's reading, tested on seed 3: it describes the fit that was kept, but that fit is not the additive kind's best, so it is not why the line was left.
- Subject 0's window mean is 2.49 against a median of -0.43 for the others.
- Left out, it gained +0.14 and the other nine +6.47.
- The spread of levels fell 1.17 to 0.87 and 1.11 to 0.69 in the two folds, and 1.01 to 0.59 on the whole fleet. The README's 1.38 and 0.76 were not reproduced.
- With its level pulled in to the median the line is kept (best evidence +4.20).

The mechanism is real in the other adoption. Shared seed 6 has two outlying subjects (z +2.59 and +2.29); the first gained +5.99 when left out and one typical subject +3.66. The spread of levels fell 0.90 to 0.75. With the level pulled in, the line is kept (+2.42).

Guards, computed from the coded fits (`work/t08_guards.py` (b)). Level-free: the left-out subject's own level gets a flat prior. Matched: every kind's mean is refitted under the line's variances.

| case | coded | level-free | matched |
|---|---|---|---|
| control, Grunfeld spread 3 | additive +6.60 | line (+3.55) | line (+1.10) |
| control, Grunfeld shared 6 | f(x1) +9.52 | line (+4.06) | line (+0.01) |
| null fleet, well-behaved levels | +10.73 | line (+6.14) | line (+3.46) |
| null fleet, one outlying subject | +10.10 | adopted (+6.81) | adopted (+6.63) |
| Grunfeld spread 3, own inputs | additive +23.57 | f(z1+z2) +18.71 | line (+0.94) |
| Gasoline spread 1, own inputs (margin 6.91) | f(x1) +7.50 | f(x1) +7.51 | line (+5.42) |
| Gasoline spread 3, own inputs (margin 6.91) | f(z2-z3) +29.56 | f(z2-z3) +14.07 | line (+6.66) |

- The matched guard removes the development adoptions too and is not usable.
- Level-free evidence is cheap (ten lines beside `evaluate`) and principled: the subject's level is learned from its window anyway. It removes 3 of the 4 false adoptions and keeps the three development ones, but it changes one kind and halves one evidence. It is a change of the learner, not a repair.

Recommendation: make the repair of finding 1 and let this stand as a stated limit with the rates above, unless you are willing to run the rehearsal again with level-free evidence. Reword the `real18.py` docstring's "nothing to find": the borrowed inputs keep the lender's level. With 80 control cells B8 allows four departures.

**4. [C] The record of the fits says less than the docstring.** `analyse18.py` `part`; `fleet18.tool`, last line. For the learner's forms "at the cap" counts the whole-fleet fit only; the cross-fits that decide the kind are not recorded. By reading; no fit reached the cap in `work/t03_climb.py` (0 of 216). Record the number of capped cross-fits in `info`.

**5. [C] RC is converged in its criterion, but its predictions are not pinned where the criterion is flat.** `real18.rc`, `work/t07_gamm_rc.py`.
- 1,500 plain steps more gain at most 0.013 and move the error by at most 0.006 in log.
- Grunfeld spread 3: 1.9008 coded, 1.8891 longer, 1.7927 from another start whose criterion is 0.02 higher, 1.9605 by the old expectation-maximisation at 40,000 steps (largest difference of a prediction 0.42). T18l is at 0.58 there, so no verdict leans on it.
- Where the old version converged, the two agree within 0.003 in error (largest prediction difference 0.017 to 0.026), as the docstring says.

**6. [C] Two sentences in `analyse18.py` are wider than the code.**
- A control cell that failed leaves both the count and its base (`work/t11_analyse.py`: 46 cells of 48). Neither the docstring nor B8's text says so.
- The floor does not stop one dataset moving a mean "by more than the others can": T18 at 1e-9 against a rival at 0.5 reads +6.21, which is 0.31 on a mean of twenty datasets. It does stop the unbounded case (+20.0 without it; both under the floor read +0.00).

**7. [C] `build_pool18.py` counts lines that are not candidates, and loses real ones in silence.** `work/t10_pool.py`.
- Taken as candidates and counted toward the twelve: a header echoed without blanks (`Package,Item,subject,order,inputs,outcome`), a line in bold, a quoted line, a line ending in a full stop, `1.pk,...` with no blank after the number, a first line behind a byte-order mark. `pool18.py` then drops them as unfetchable or without numbers.
- Passed over in silence: a line with a comment after it, `(1) ...`, a bullet `•`, blanks around `+`, a table row.
- A repeated item counts toward the twelve: 15 lines with one repeat left 11 distinct items.
- An answer that is not UTF-8 stops the build with a traceback.

Fix: strip `*`, quotes, a trailing full stop and a byte-order mark; drop repeats before counting; print the passed-over lines that hold four or more commas.

**8. [C] The guard of change 7 catches two kinds of error only.** `fleet18.tool`. A `ZeroDivisionError` in one candidate fails the learner whole (`work/t12_misc.py` (a)). By reading, a failure of the line's retry from a candidate's variances (line 259) is booked against that candidate.

**9. [C] `pool18.py`: a candidate that reaches the harness and is found not eligible still blocks a later line for the same item.** By reading, under the stated rule; say so in the text.

## Checked and found sound

- **`reduce`** (`work/t02_reduce.py`). 17 designs with removed directions, on Grunfeld and Gasoline.
  - The rank kept equals the numerical rank.
  - The restricted criterion differs from a full-rank form built by hand by one constant per design (spread at most 1.1e-4), and from a dense restricted likelihood written apart (3.8e-5).
  - Fitted values agree to 6e-6, predictions to 7.4e-4 at random parameter values.
  - Nearly redundant designs (log ratio of inputs spanning 0.1% to 50%) keep all 18 columns, fit without a fall and give the same evidence.
- **`climb` and `fit`** (`work/t03_climb.py 0` to `3`, then `sum`). 216 fits; the audit's line-for-line copy returns the driver's criterion and count in all.
  - Stopped short of its own optimum (3,000 plain steps more): median 0.016, largest 0.048.
  - 6,000 plain steps from the same start, minus the driver: -0.059 to +0.124; one above 0.1, none above 0.5.
  - 13,024 cycles: no negative gain, no plain step lowered the criterion, 7,651 of 13,004 extrapolations accepted, no fit at the cap.
  - 120 accepted extrapolations set a drift variance to nothing and 6 took the noise to its floor; in each the long plain run ends at the same place within 0.04. Pack and unpack return within 4e-5.
- **Held-out outcomes** (`work/t13_leak.py`). With every held-out outcome replaced by noise, T18's kind, evidence and predictions, GAMM's and RC's predictions and the chooser's pick are unchanged to 0.0.
- **The control's exchange** (`work/t12_misc.py` (b)). 1,200 draws, fleets of 2 to 50: never a subject's own inputs, always one cycle; held-out inputs come from the same lender.
- **A failed kind** (`work/t12_misc.py` (a)). Left out and recorded, margin and count unchanged. Failing on the whole fleet only, the line is used and recorded.
- **`pool18.py`** (`work/t10_pool.py`, fetch stubbed, 20 lines). Every clash of subject, order, input and outcome columns is dropped and no longer blocks the sound line after it. Name, case, content, failed fetch, missing column, too few subjects, one or four inputs and a path as package are each as documented. Six malformed pool files stop before anything runs.
- **`analyse18.py`** (`work/t11_analyse.py`). Four fabricated sets with failures of T18, of rivals, of the control, of the harness, and a missing shared cell. Every compared figure, interval and count, the strongest form, the main figure, "clearly ahead", the control count, the fits line and all 25 verdicts agree with a reading written apart. `PROB` has 10 A and 15 B entries (sums 7.35 and 7.90).
- **The audit's copy of the choice** (`work/t01_replica.py`, `work/t18_moved.py`): identical kind, evidence and count of moved lines to `fleet18.tool` in eight cells.

## Not checked

- `PREREG.md` is not in the folder: wording was checked against docstrings and printed texts only.
- Produc, Cigar and Guns are not in `data/`. That leaves out the capped GAMM fit, the rehearsal's own cross-fits where the line moved, T18s on Cigar spread 2 (0.28 under its margin), and finding 2 on the three panels where it matters most.
- GAMM with 7 knots, and with 6 on Gasoline's shared cell.
- `planted18.py` was not run again (the rehearsal shows it passing).
- The real fetch, the freeze lists (`run18.sh` needs `FREEZE.sha256`, absent here) and the OLD form.
- Fleets above 50 subjects; only 24 null fleets at 50.
- The third start and level-free evidence beyond the cells listed.

No finding rests on anything but the files in the audit folder.
