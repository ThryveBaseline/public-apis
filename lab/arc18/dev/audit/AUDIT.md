# Audit of the ARC-18 draft registration

Scope: the files under `<SCRATCH>/arc18/` and the two frozen files under `arc17/`, read in full and run on the four local development datasets and on small synthetic fleets. Every witness can be re-run from `<SCRATCH>/work/` (script named in each finding; `OPENBLAS_NUM_THREADS=1 python3 -s -B work/<script>` from the audit folder). Nothing under `arc18/` or `arc17/` was changed.

One finding is ranked A, seven B, nine C. The learner's criterion and steps, the rival's restricted likelihood, the scoring and the analysis script are correct as far as the audit could test them. The faults are: the named rival is given a weaker drift than the learner; the learner's design is singular for two kinds of mean; the text says two things the code does not do; the pool rules and the log ratio have gaps.

Not checkable here: the section 2 figures on the 33 datasets and on three of the five panels, the index and its hash, the fetch step, and `arc18/dev/` (empty in the audit copy, so `dev/rehearsal/analysis18.txt`, which PREREG calls "the one to trust", was not seen).

## Findings

**1. [A] The named rival GAMM has a weaker deviation along the order value than the learner, and on the first development panel that alone is the learner's lead.**
Where: `real18.py` `gamm`, lines 155-156 (one drift part, second differences, pseudo-inverse) against `fleet18.py` `drift`, line 160, called with `parts=(1, 2)`.
Witness 1, `work/t7_gamm_drift.py`: GAMM refitted with the learner's two drift parts, same steps and stopping rule (the audit's copy of `gamm` reproduces the coded predictions to 2e-6).

| | T18 | GAMM as coded | GAMM, two-part drift |
|---|---|---|---|
| Grunfeld shared | 1.070 | 1.244 | 1.064 |
| Grunfeld spread 1, 2, 3 | 0.633, 1.052, 0.255 | 0.792, 1.181, 0.348 | 0.547, 0.988, 0.275 |
| Grunfeld, advantage of T18 | | +0.216 | -0.045 |
| Gasoline, advantage of T18 | | +0.157 | +0.160 |

Witness 2, `work/t16_rw.py`: a plane in two inputs plus each subject's own random walk in time (30 subjects, 20 occasions, windows of 8, three draws). GAMM as coded 0.784, 0.682, 0.875. That is worse than RC, which has no drift at all (0.712, 0.579, 0.793). With the two-part drift 0.585, 0.488, 0.793, level with T18 (0.589, 0.488, 0.791). T18's advantage over GAMM: +0.24 as coded, -0.002 with the same drift.
Plainly: GAMM as coded is weaker than an honest version of that rival. A random-walk deviation is a standard component, and the rival was asked for "so the tool cannot win on tuning".
Why A: B1 and B2 are verdicts on this comparison; B3, B4 and B13 pass through it. Section 8 names "two parts against one" as a limit, but no registered form measures it, and `planted18.py` cannot see it (its worlds have no drift).
One other reading does not help GAMM reliably: keeping the deviation's level and slope as random effects, which is how the audit remembers the reference basis (not re-read), gives T18 +0.171 on Grunfeld and +0.266 on Gasoline. The random-walk part is what matters.
Fix: give `gamm` the learner's two drift parts (a second `G` and variance), or register that form beside the coded one and take B1, B2, the chooser and the strongest single form over both. Add T18 with `parts=(2,)` to part B so the drift's share can be read.

**2. [B] Two kinds of mean have an exactly singular design held only by the 1e-8 ridge; rounding noise cuts their fits short and shifts their evidence.**
Where: `fleet18.py` `kinds`, lines 141-149; `fit`, line 100 (`+ 1e-8 * np.eye(q)`) and lines 104-108 (keep-best, stop).
Cause: every hat basis sums to one and contains the straight line of its argument. The additive kind therefore has d - 1 redundant directions. A curve of a combined argument has one whenever the argument is linear in the standardised inputs (`z_a + z_b`, `z_a - z_b` always; the log ratio and product when both inputs are log-scaled), because all d straight-line columns are kept beside it.
Witness, `work/t12_glitch.py` (Gasoline, control, shared cell, additive kind, fold 0): two eigenvalues of H at 1e-8; max |th| between 2e3 and 6e4 where the minimum-norm solution has 0.62; `th' P th` jumps between 0.03 and 0.43 from step to step. J reads 162.105, 162.203, 162.022 and the fit stops there, on a fall of 0.18, while still gaining about 0.02 a step.
Extent on the development panels (`work/t10_scan.py`, `work/t13_fullrank.py`): 10 of 180 fits of the control and 1 of 180 of T18 on Gasoline stop on such a fall, none on Grunfeld. With the redundant directions removed (`work/lib2.py`) none does. The kind taken and the error are the same to four decimals in all 16 cell-by-form cases. Evidence agrees within 0.5 except five entries of Gasoline's control: additive by 1.0, 1.3 and 19.9 (coded -41.0, full rank -60.9), two combined arguments by 0.7 and 0.6. None is near the margin.
It grows as noise falls or the fleet grows. Planted additive world, noise 0.001 (`work/t20_trace.py`): J reads 38.6, 681.8, 1192.8, 1526.6, 1570.5, 1493.9; the fit returns after 5 steps, about 200 log units short of the full-rank fit (53 steps), with a noise estimate of 0.0046 against 0.0030. Evidence of the additive kind (`work/t19_scan_noise.py`): 1551.7 coded against 1576.8 at noise 0.003; 1259.3 against 1261.4 at 0.01; equal from 0.03 up. With 300 subjects at noise 0.1 the additive fit stops at step 71 on a fall of 0.02, against 248 steps in full rank (`work/t14_big.py`). Run on through the falls, the coded J reaches 5.7e11, which keep-best would return (`work/t11_drop.py`).
Why B: no development result changes, but the error is silent and falls on the additive kind and the combined arguments, which B5, B6 and B10 measure.
Fix: remove the redundant directions before fitting (`reduce` in `work/lib2.py` is a dozen lines), or drop one straight-line column for a linear combined argument and centre all but one block of the additive kind.

**3. [B] In part B the drift cannot continue a subject's slope, contrary to the docstring and section 2.**
Where: `fleet18.py` `drift`, docstring lines 154-155 ("an integrated random walk (it continues its last slope)") and line 160 (`pinv`); PREREG section 2, "a random walk plus an integrated random walk". Same construction in `real18.py` line 155.
Cause: the pseudo-inverse removes level and slope from the integrated part. In part A the slope returns through A, because the order value is the input. In part B the order column may not be an input, so nothing carries it.
Witness, `work/t15_trend.py`: 40 subjects, y = own level + own slope x time + noise 0.05, two inputs unrelated to y, window = first 8 of 20 occasions. Each subject's own line in time: 0.093. T18l 1.281, GAMM 1.281, the learner without drift 1.296, the learner with the order value added to A 0.095. Window in the middle: 0.041 against T18l 0.557 and GAMM 0.629.
Why B, not A: every form shares it, so no comparison is tilted. Keeping the slope is also not a clear gain on real panels (`work/t24_slope.py`: T18l on spread cells -0.084 on Grunfeld and -0.092 on Gasoline; Grunfeld shared 1.070 to 0.699). The fault is that the text claims it and section 8 lists only the trend common to the fleet.
Fix: correct the docstring and section 2, and add to section 8 that no form of part B carries a subject's own straight trend along the order value beyond its window. Or add the standardised order value to A in the learner and in GAMM alike.

**4. [B] RC stops at its cap of 500 steps unconverged, and records nothing.**
Where: `real18.py` `rc`, lines 104-113 (`iters=500`; the stop at line 110 watches the noise and the mean, not the spreads).
Witness, `work/t8_rc.py`: the stop condition is met within 500 steps in 1 of 8 development cells (in four at steps 3,801 to 10,943; in three not within 40,000). Error as coded against the same steps run to 40,000 on Grunfeld: 1.052/1.049, 0.634/0.615, 0.785/0.782, 2.007/1.960; on Gasoline within 0.001. In Grunfeld spread 1 the converged RC (0.615) is ahead of T18 (0.633); as coded (0.634) it is level. Converged, RC agrees with the learner's line without drift (0.6145 against 0.6154), so the model itself is right.
Fix: raise the cap or stop on the log likelihood, and record steps and whether the cap was hit, as `gamm` does.

**5. [B] The log ratio has no working floor: one dataset with an exactly determined outcome decides a mean.**
Where: `analyse18.py` `adv`, line 46 (`max(..., 1e-12)`).
Witness, part B, `work/t25_exact.py`: y = 0.8 x1 - 0.5 x2 + own level, no noise. Errors: OWN 1e-15, WITHIN 4e-16, RC 3e-11, ADD 7e-10, GAMM 1.8e-7, T18 1.8e-7. Registered advantage of T18 in that cell: -12.1 against OWN and WITHIN, -8.8 against RC, -5.6 against ADD.
Witness, part A: `one18.py` on sleepstudy with the input column equal to the outcome column (`work/odd/xy.json`). T18 4e-16, SMOOTH 1e-6, TOOL 0.006: +15.0 against SMOOTH and +22.4 against TOOL. One such dataset in twenty moves the mean against SMOOTH by 0.75, where A1 and A2 turn on 0.10.
The part B brief asks choosers to avoid copies and totals of the outcome; the part A brief does not mention it, and nothing mechanical checks either.
Fix: floor every error at a stated resolution before the ratio (`FLOOR` in `fleet18.py` already claims a thousandth of the fleet's spread), or register that a dataset where any form's error is under it is reported apart.

**6. [B] The pool rules pass a line whose columns clash, and that line then blocks a sound line for the same item.**
Where: `pool18.py` `main`, lines 72-82. The only column check is on the inputs of part B. Nothing checks order = outcome (part B), input = outcome (part A), or the subject column among them.
Witness (run of `pool18.py` on local files with `curl` stubbed, `work/sim/`): `plm,Gasoline,country,lgaspcar,lincomep+lrpmg,lgaspcar` reached the harness and is "in". GAMM, T18 and the control then receive the held-out outcome as their drift coordinate: median absolute error 4e-5 to 6e-4 against 0.10 to 0.14 for OWN and RC, with a root mean squared error of 0.36 to 0.65. The later, sound line `plm,Gasoline,country,year,lincomep+lrpmg+lcarpcap,lgaspcar` was dropped as "an earlier candidate with this item name reached the harness". The part A case is the second witness of finding 5.
Fix: drop a candidate unless the subject, order or input, and outcome columns are all distinct.

**7. [B] `build_pool18.py` turns an ordinary answer into no candidates, and the text has no rule for what follows; the order of the lists is not fixed.**
Where: `build_pool18.py` `candidates`, lines 19-29 (`break` at line 27); PREREG 4.1.
Witness (`work/sim/ans/`): an answer that opens with "Here are my choices:" gives "0 candidates". A line `beaver,beaver1 (beavers),day,time,temp` ends its list, so the valid line after it is never read. By reading, a list longer than the twelve asked for is taken whole. The text does not say whether such an answer is asked again, edited or lost, so that is decided after seeing what it costs.
Also: the interleave follows the order of the `LABEL=file` arguments, which the text does not fix. With two labels swapped the other chooser's line for Grunfeld comes first (`work/sim/tmp_/pm2.csv`), and by the rule of 4.2 the first one runs. And "its datasets go first in the order" for the outside agent cannot come from an interleave, which puts its choices first only within each rank.
Fix: skip lines before the first candidate, skip a malformed line instead of ending the list, cap at twelve, and write the label order and the rule for an empty answer into 4.1.

**8. [B] The text's count of datasets already seen does not match the exclusion list's labels, and two named datasets have no content signature.**
Where: PREREG section 2, line 34 ("All 33 ARC-17 datasets, the 3 of its late cohort and the 5 development datasets"); `excluded.json`, `source` and `signatures`.
The list labels 34 names as registered pool (31, plus Cigar, Grunfeld and Guns), 2 as late cohort (BodyWeight, Ovary) and 5 as development; with Gasoline, Produc and the alias OECDGas that is 44. The totals agree (33 + 3 + 5 = 34 + 2 + 5), so one late-cohort dataset may simply be labelled as pool. The files here cannot settle it, and a third late-cohort dataset missing from the list would be a seen dataset open to the choosers.
Separately: 44 names less the alias are 43 datasets against 41 signatures. Two are excluded by name only and the list, being unkeyed, does not say which; a copy of either under another item name would pass.
Fix: name the three late-cohort datasets in the text and key the signatures by name.

**9. [C] Harness failures are counted more narrowly than 4.5 says.** `pool18.py` `fit`, line 51: a cell lost outside the per-form guards makes the dataset "harness failed" only when fewer than two spread cells remain. Otherwise the dataset is in on its remaining cells, and a lost shared cell just leaves A9 and B12. The text says a harness failure "counts as a dataset behind". In part A a failure inside the frozen harness also costs T18 the cell. Make the sentence match.

**10. [C] B8 does not say which cells.** `analyse18.py` lines 131 and 142 count the control over shared and spread cells together. Section 6 says "spread cells unless said" only for part A, and B10 names spread cells. The two readings give different counts (30 of 33 against 23 of 25 in one fabricated set), and at 95% one cell can decide: 20 datasets allow 4 departures in 80 cells, 3 in 60. Write "all cells, shared and spread" into B8.

**11. [C] "Clearly ahead" rests on an interval whose level is not in the text.** `analyse18.py` line 56 uses the 2.5% and 97.5% points of 2,000 resamples; section 4.5 gives the draws and the seed only, and no output line states "clearly ahead". State the level and print the verdict.

**12. [C] Fits stop a little short of their optimum.** `fleet18.py` line 107 and `real18.py` `gamm` stop at a gain under 1e-3. Against the same steps run long, the learner stops 0.04 to 0.26 log units low (`work/t3_converge.py`, `work/t9_partA_conv.py`), and its held-out error moves by up to 6% either way: sleepstudy spread 2, 0.839 to 0.812 for the line and 0.898 to 0.848 for the curve; Grunfeld spread 2 and 3, 1.052 to 1.081 and 0.569 to 0.588. The spread matrix S is the slow part (`work/t21_grad.py`). GAMM stops 0.10 to 0.22 low with errors within 0.008. No direction, so no bias found; say it in section 8.

**13. [C] Details of the control.** `real18.py` lines 199-200. (a) `permutation` leaves some subjects with their own inputs (2, 1 and 0 of 10 for seeds 1 to 3), against the text's "another subject's inputs". (b) With series of unequal length the control is scored at slots holding another subject's padding (15 to 21 of 105 in a test); only its error is affected, which no expectation uses. (c) Its inputs are shuffled in time, so B8 tests adoption on inputs without smoothness. On a null with smooth inputs (inputs and outcome independent random walks, `work/t23_null.py`) T18 left the line in 2 of 40 fleets, passing the margin by up to 6.2; the shuffled control left it in 0 of 40 and never came within 2.3. Forty fleets do not separate 5% from 0%, and where T18 left the line it lost nothing (+0.009, +0.007). It is a reason to word B8 as a check on unsmooth inputs.

**14. [C] The chooser CV judges fits that differ from the ones scored.** `real18.py` line 231: the refit takes its knot ranges and log-scale decision from the window points alone, while the scored fit uses window and held-out inputs. The chooser sees only window outcomes and its rescaling is right. Pass the full ranges to the refit, or state it.

**15. [C] The planted check covers less than 4.4 leans on it for.** It has two inputs that are never log-scaled, no drift, and noise 0.1. So it exercises neither the three-input tensor (125 coefficients), nor any drift, nor the singular designs of finding 2 at low noise. The sentence on the ratio and product laws is reproduced (0.086 against 0.078, 0.125 against 0.125) and holds for drift-free worlds.

**16. [C] Content is recognised only for the same order and outcome columns in the same units.** `pool18.py` `signature`, lines 37-39. A copy of Grunfeld with the outcome divided by 1,000 ran as a new dataset, with errors equal to Grunfeld's within 7e-5. State it as a limit or hash the standardised outcome.

**17. [C] Smaller points.** (a) Section 2, line 54: "+0.012 against +0.027 with one input" uses a figure that is not in the table above it (+0.033, +0.039), so the reader cannot tell which version it measures; "-0.041 with several" has no comparator and names no rival. (b) `fleet18.py` `tool`, lines 170-174: an exception in one candidate kind's fold fit fails T18 whole, and the dataset then leaves every mean; T18 has more kinds than T18s, so is the more exposed. (c) T18 against T18s also carries the larger margin that more candidates bring (6.55 against 5.70 with two positive inputs), not only the adoptions.

## Design remarks, not faults

- Question 2 cannot be separated from the drift with the registered forms. T18a against ADD and T18l against RC both include it and nothing in part B switches it off. Section 7 names the two-part drift among the causes of "B4 holds and B5 fails", but the run cannot apportion it.
- No form of part B has a time effect, common or of the subject's own (finding 3). "Ahead of the classical rivals" is then among rivals that a panel analyst would call incomplete.

## Checked and found sound

- **The learner's criterion.** J equals a dense restricted likelihood (penalised coefficients integrated under their penalty, null space flat) up to a constant for all 8 kinds at random parameter values: spread under 2e-6 (`work/t1_reml.py`).
- **The learner's steps.** The step for S, the variance steps and the smoothness step, alone and together, never lowered J from 30 random states for each kind; the audit's copy reproduces `fit`'s trace (`work/t2_steps.py`). Run long, they reach a point where the numerical gradient in log noise, log drift and log smoothness is under 3e-6 (`work/t21_grad.py`).
- **Floors and caps.** Noise at the floor in Grunfeld's shared cell is the criterion's optimum (the long run agrees). Of 624 fits scanned, 1 reached the step cap and none had a smoothing variance at its floor (`work/t10_scan.py`).
- **Evidence and leakage.** `tool` receives window outcomes only; held-out outcomes enter only the scores. Evidence is the density of left-out systems' windows under parameters fitted without them. Held-out inputs are used for knots and the log-scale decision, as 4.4 says.
- **GAMM's likelihood and steps.** Equal to a dense restricted likelihood up to a constant (spread under 1e-6, two and three inputs). `q - 2 ** d` equals the numerical rank (45 of 49, 117 of 125). The Fellner-Schall and variance steps never lowered it from 25 random states. 3,000 further steps move the error by under 0.008 (`work/t5_gamm.py`, `work/t6_gamm_conv.py`). Start values, tolerance and bounds match the learner's. The pseudo-inverse of the penalty keeps the right rank unless one smoothing parameter sits at 1e-6 while another sits at 1e8.
- **ADD, OWN, WITHIN.** ADD's grid is no handicap (`work/t22_add.py`): a grid from 1e-5 to 1e8 by half decades takes the same penalty in 5 of 8 development cells, gains under 0.02 in two, and does worse in the one where the coded choice is at the grid's end (0.449 against 0.392). OWN and WITHIN are as described, by reading.
- **Protocol.** Scaling by the window's mean and spread is the same in the cells, the chooser's refits and the planted worlds. Padded slots are left out of every score (test with unequal lengths: 105 real slots of 150; error by hand equal to the cell's). In `one18.py` two calls of the frozen `fleet` with the cell's generator give identical arrays, so T18 sees the same windows. The control keeps outcomes, order values, candidate set and margin.
- **Pool.** Exercised: same item name twice, same content under another name (rows shuffled), failed fetch. By reading: exclusion by name, order column among the inputs. The signatures of the four local datasets are in `excluded.json`; both briefs list exactly its 44 names; the ARC-17 list is contained in it. Three odd input choices (a subject attribute, one quantity in two units, ties in the order column) ran without a failure.
- **Analysis.** On fabricated results with failures of T18 and of rivals, a missing shared cell and a failed harness (four draws), all 15 compared figures, the strongest form, the main figure and all 23 verdicts agree with an independent reading of 4.5, 5 and 6 (`work/t17_mock.py`). `PROB` equals the two tables (sums 7.35 and 7.75).
- **Planted check.** Passes in 72 s and reproduces the figures quoted in 4.4.
