# Audit of `RESULTS_DRAFT.md` (ARC-18) against the saved outputs

Auditor: a separate instance with no part in the experiment. Scope: this folder only. No model was fitted, no
fitting script of the experiment was run, the network was not used. My scripts and their outputs are in
`audit_work/` (run as `OPENBLAS_NUM_THREADS=1 python3 -I -B`). File paths below are relative to `lab/arc18/`
unless they start with `audit_work/`.

## Summary

**The numbers are right.** Re-running the frozen `analyse18.py` on the saved result files gives
`results/analysis18.txt` byte for byte and `analysis18.json` identical; re-running `readings/read18.py` gives
`readings/read18_out.txt` byte for byte. An independent recomputation with my own code (`audit_work/indep.py`,
`tables.py`, `readings_indep.py`, `ph_check.py`) reproduces every row of the draft's three tables, all 27
expectation rows, R1 to R16 and the post-hoc report. I found no figure, interval, count, probability, commit
hash or commit time in the draft that disagrees with its source.

**The problems are in the sentences around the numbers**: four statements a file contradicts, a set of
readings that say more than the figures carry (most of them in the direction that is kinder to the learner or
tidier than the data), and omissions where the saved outputs show the learner or the reading in a worse light
than the wording suggests.

34 findings: 4 WRONG, 2 UNSUPPORTED, 12 OVERREACH, 8 OMISSION, 8 NIT.

The three that matter most: finding 5 (the registration's sentence about failures is called "true of this
run" although the learner's straight line ran in the cell where the learner failed), finding 8 ("level", "near
tie", "does not say behind" against GAMM, where the saved outputs show the learner behind on 21 of 29 panels
and the mean held level by one panel), and finding 1 with finding 19 (a reading presented as promised before
the run that was not, and a shared-cell split whose leave-outs are applied only where they help the story).

---

## WRONG (a file contradicts the sentence)

### 1. Section 10, heading and first line: "Two readings promised before the run" / "Both were written into `choosers/README.md`"

- **Draft says**: both the reading without the two flagged datasets (R1) and the split into datasets "only in
  part A" and "only in part B" (R2) were promised before the run.
- **Files say**: only R1 was promised. `choosers/README.md` lines 47 to 49 promise "part B's figures against
  GAMM and against the classical chooser without these two". For the nine datasets it promises only that "the
  two parts are then not independent samples of datasets, and the results will say so" (lines 41 to 42): a
  statement, not a split. `readings/read18.py` lines 6 to 7: "R1 was promised before the run … The rest are
  descriptions I chose after seeing the outcome." `readings/read18_out.txt` labels R1 "(promised before the
  run)" (line 3) and R2 not (line 9). Also not promised: R1's third figure, "the search +0.007".
- **Class**: WRONG.
- **Correction**: retitle to "One reading promised before the run, and one statement"; say that the 27/21
  split (+0.037 and -0.008) and the search figure in R1 were chosen after the outcome.

### 2. "Ten things", first bullet: "20 against 16 is no majority"

- **Draft says**: 20 of 36 is no majority.
- **Files say**: 20 of 36 is a majority, and the draft scores it as one: A10, "ahead of SMOOTH on more datasets
  than behind", HOLDS on exactly this count (`results/analysis18.txt` line 87; draft section 6, row A10
  "held").
- **Class**: WRONG (wording; it contradicts the draft's own A10).
- **Correction**: "20 against 16 is a majority no sign test would notice (two-sided p = 0.62)".

### 3. Section 11, last bullet: "Their scripts were committed before they ran, except the readings script"

- **Draft says**: the scripts of diagnostic 1 and post-hoc 1 were committed before they ran; the only exception
  is `readings/read18.py`.
- **Files say**: the post-hoc scripts had run before commit `9df625d3`. `posthoc1/EXPECT.md` lines 33 to 43
  ("What I had seen when writing this") lists the variants' results on the registration's planted worlds
  (`planted_ph1_out.txt`) and on the five development panels (`posthoc1/dev/report.txt`), and says the
  probabilities "were set after it was read". What the commit preceded is the first fit on a *fresh* panel
  (`COMMITS.txt`: "script and expectations, before any fit on a fresh panel"; `posthoc1/fresh/run_log.txt`
  starts 07:45:56Z, two seconds after the commit). There is also a second reading script,
  `posthoc1/read_ph1.py` ("counts made after this outcome", EXPECT.md line 134), which is not the excepted one.
  Section 9 of the draft has it right ("before either variant was fitted to a fresh panel"); section 11 does
  not.
- **Class**: WRONG.
- **Correction**: "Post-hoc 1's script had been run on the planted worlds and on the five development panels
  before its expectations were written; it was committed with them before any fit on a fresh panel.
  Diagnostic 1's script was committed before it ran. The two reading scripts (`readings/read18.py`,
  `posthoc1/read_ph1.py`) fit nothing and were committed with their outputs."

### 4. Section 9, third bullet: "Both forecasts of Q1 missed on the same side"

- **Draft says**: both forecasts of Q1 missed.
- **Files say**: Q1 failed and both forecasts gave it less than one half (0.35 and 0.40; `posthoc1/EXPECT.md`
  lines 64 to 68, 121 to 122: squared errors 0.1225 and 0.16). Neither missed. Both were higher than the
  outcome, which is a different statement.
- **Class**: WRONG (wording).
- **Correction**: "Both forecasts gave Q1 less than even odds and it failed (squared errors 0.1225 and 0.16)."

---

## OVERREACH (the sentence says more than the evidence carries)

### 5. Section 8, fourth bullet: "So the registration's sentence, 'the learner fails in a cell only if its straight line does', is true of this run"

- **Draft says**: the registered sentence is true of this run; D1 held.
- **Files say**: in the cell where the learner failed, its straight line did not. `results/multi_log.txt` line
  26 (`plm/Parity` spread 3): `T18l 0.856  T18a 0.845  T18s failed  T18 failed  T18f failed  T18d0 1.802`.
  T18l is, in the draft's own table, "the learner's straight line only". The error is raised at `fleet18.py`
  line 316 (`diag1/diag_fail_out.txt` lines 15, 34, 57): `e["line"][te] = evaluate(pl, …)`, the unguarded
  step that weighs the line's cross-fit on left-out systems so that the *other* kinds can be compared with it.
  That step sits inside `if len(cand) > 1:` (line 295), so the line fitted alone never runs it. The reading
  under which the sentence is "true" ("fitted or weighed (to the whole fleet or with a fold left out)") was
  written in `diag1/EXPECT.md` at 07:47, after the outcome and knowing that T18l had run (lines 8 to 9 of that
  file say so). By the plain reading of the registered sentence, this run is a counter-example: the learner
  failed where its straight line ran and gave an error (0.856) lower than GAMM's in the same cell (0.872). The
  registered sentence was a claim about the guards; the run found one unguarded step outside the fit of any
  kind.
- **Class**: OVERREACH (and the one a reader will check first, because the draft quotes the sentence).
- **Correction**: "The registered sentence did not hold as a reader would take it: the learner's straight
  line alone ran in that cell. The error is raised where the line's cross-fit is weighed on the left-out
  systems, a step the learner needs only to compare the other kinds with the line and which has no guard. An
  expectation written after the outcome (D1, 0.70) that the error would be in a step that handles the line
  held." State the same in section 11 as a deviation of the code from the registration, and in the "Ten
  things" bullet.

### 6. Section 12, recommendation 2: "Fix the one defect this run found … it carries a curve beyond the range its windows cover, on evidence that says nothing about that range"; section 2: "the learner's choice of a curve was not safe there"

- **Draft says**: the run found one defect, and names its mechanism.
- **Files say**:
  (i) Not one. Section 8 of the draft itself records an unguarded singular-matrix error that took the learner
  out of a registered cell and the control out of another, and finding 25 below adds a third numerical fault.
  (ii) The mechanism is not shown. Section 13 of the draft: "The shared-window failure in part A is described,
  not explained: no fit was opened." Section 2: "What it does not show is what shape the curve takes out
  there". A recommendation cannot rest on a cause the limits section says was not established.
  (iii) The evidence is two or three datasets. Among the 16 shared cells where the learner took a curve, the
  curve is worse than the learner's own line in 9 and better in 7; without the two lowest datasets the curve
  is *better* than the line by +0.046 on average, without three by +0.126 (`audit_work/extra1.py`, from
  `results/one/real/`). The proposed fix ("fall back to the line outside the covered range") would have lost
  on `nlme/Spruce` (curve +1.536 against the line), `agridat/hanks.sprinkler` (+0.836), `wooldridge/driving`
  (+0.399), `geepack/dietox` (+0.360). Both intervals that bear on it include 0: against SMOOTH [-0.491,
  +0.037], against the line [-0.447, +0.085] (`results/analysis18.txt` lines 60, 68).
  (iv) `PREREG.md` line 58 records that "knots over the training range only" was tried in development and
  "lost the fleet's trend beyond the window".
- **Class**: OVERREACH (cause asserted from the location of two failures; contradicts section 13).
- **Correction**: "Two faults should be fixed before anyone uses the learner: the unguarded step of section 8,
  and whatever makes the curve fail on `agridat/diggle.cow` and `usdatasets/voter_count_spec_tbl_df` when
  every window is at the start. The second has not been diagnosed. Falling back to the line outside the
  covered range is one candidate; on the other 14 curve cells of this run the curve was the better of the
  two." In section 2 replace "was not safe there" with "failed badly on two datasets and was level with the
  line on the rest".

### 7. Section 2, shared cells, third bullet: "So the error is in the fleet's common curve beyond the windows, not in a few subjects"

- **Draft says**: the per-subject errors locate the fault in the common curve.
- **Files say**: R15 (`readings/read18_out.txt` lines 93 to 106) shows that every subject is off by a similar
  amount. That rules out "a few subjects". It does not tell a common curve from a common drift, level or scale
  term; the draft says no fit was opened. Also "every held-out point lies beyond the windows" (section 2,
  shared-cells heading) is true subject by subject (held-out points are those outside the subject's own
  window, `PREREG.md` lines 328 to 330); whether they lie beyond every other subject's window in these three
  datasets is not in the saved outputs.
- **Class**: OVERREACH.
- **Correction**: "So the error is common to the fleet, not in a few subjects; which shared term carries it
  was not examined."

### 8. Against GAMM: "a near tie on most panels" ("Ten things", fourth bullet); "the learner is level with it on all three measures" (section 3); "It says 'not ahead'. It does not say 'behind'" (section 13); "It is no longer behind" (section 12)

- **Draft says**: against GAMM the learner is level; the count of 22 behind is an artefact of counting
  differences of one part in a million; within a band of 0.02 it is 5 ahead and 8 behind.
- **Files say** (per-dataset values from `results/multi/real/`; `audit_work/extra1.py`, `extra2.py`,
  `extra3.py`):
  - 8 ahead, 21 behind of the 29 with a value; median -0.0102 (the draft never gives the median of the main
    comparison, though it gives it for part A's shared cells). Two-sided sign test on 8 of 29: p = 0.024.
    Signed-rank: z = -1.98, p about 0.048. Neither is a registered test; both say the direction is not a coin.
  - The band is chosen. `readings/read18_out.txt` line 67, in the same reading the draft cites, gives the
    0.01 band: 9 within, **5 ahead, 15 behind**. At 0.005: 7 within, 5 ahead, 17 behind. The draft reports
    only the 0.02 band (line 68; R16), the first at which the imbalance goes away. The registration's own
    size for "nothing" between T18 and GAMM is 0.0009 (`PREREG.md` lines 545 to 550); one panel is that close.
  - The mean is level because of one panel. Without `wooldridge/prison` (+0.322): **-0.023 [-0.054, -0.001]**,
    7:21 of 28, an interval that excludes 0. Without `Lahman/Pitching` (-0.307): -0.000 [-0.026, +0.031].
    Without both: -0.012 [-0.029, +0.003]. The draft does this leave-out for part A's shared cells ("Two
    datasets carry most of the mean") and for post-hoc 1 ("One panel … carries the mean") but not for the
    figure the verdict rests on.
  - On `wooldridge/prison` the +0.322 is the straight line's: T18l against GAMM there is about +0.64 and the
    learner's own choice of kind cost it -0.318 (R16, `read18_out.txt` line 109).
- **Class**: OVERREACH ("no difference" read from a mean whose interval includes 0, with the count, the
  median and the narrower band left out).
- **Correction**: keep the registered verdict ("not ahead"). Replace the fourth of the ten bullets with: "By
  the mean the learner is level with GAMM; by the count it is behind: on 21 of 29 panels, median -0.010,
  mostly by small amounts (15 of 29 by more than 0.01, 8 by more than 0.02). The mean is held near 0 by one
  panel, `wooldridge/prison` (+0.322), where the gain is the straight line's; without it the figure is -0.023
  [-0.054, -0.001]. Without `Lahman/Pitching` (-0.307) it is -0.000. None of these readings was registered."
  In section 13: "The registered rule says 'not ahead'. The mean does not say 'behind'; the count does." In
  section 12: "It is no longer far behind."

### 9. Section 3, second bullet: "The chooser over the five is weaker than GAMM alone … That is why the learner is ahead of the chooser and not of GAMM, and why the registered main figure takes the lower of the two"; section 6: "against the chooser … the learner did a little better than I thought"

- **Draft says**: the chooser is weaker than GAMM; the learner is ahead of the chooser; that is why the rule
  takes the lower.
- **Files say**: CV against GAMM is -0.038 [-0.103, +0.023], ahead on 4, behind on 13, level on 13
  (`read18_out.txt` R12): the interval includes 0. T18 against CV is +0.028 [-0.021, +0.089] with the learner
  **behind on 17 of 29** (18 with `plm/Parity`), median -0.0045, sign test p = 0.46. The mean is carried by
  `causaldata/texas` (+0.483), `wooldridge/prison` (+0.322), `plm/EmplUK` (+0.315) and
  `fpp3/aus_accommodation` (+0.186): without the top two it is +0.000, without the top three -0.012
  (`audit_work/extra2.py`). And the main figure takes the lower of the two because the rule was fixed that way
  in advance (`PREREG.md` section 5), not because of how the chooser turned out.
- **Class**: OVERREACH (cause asserted; "ahead" from a mean whose interval includes 0 and whose count points
  the other way).
- **Correction**: "The chooser over the five was not better than GAMM alone (-0.038 [-0.103, +0.023]; it took
  GAMM in 57 of 90 cells). Against the chooser the learner's mean is +0.028 with an interval that includes 0;
  it is behind on 17 of 29 panels and the mean comes from four panels." Drop "That is why …". In section 6
  say that B3 held on the mean alone.

### 10. Section 3, fifth bullet: "By number of inputs … No difference to speak of"

- **Draft says**: -0.008 with two inputs and -0.013 with three; no difference.
- **Files say**: -0.008 [-0.028, +0.013] over 12 panels and -0.013 [-0.066, +0.046] over 17
  (`read18_out.txt` R9). Intervals this wide cannot show the absence of a difference of the size anyone would
  care about here.
- **Class**: OVERREACH ("no difference" from wide intervals).
- **Correction**: give both intervals and say "the split cannot tell the two apart".

### 11. Section 4, second bullet: "Curves of single inputs do not pay (B7, given 0.75, failed)"; section 6: "curves of single inputs earned nothing"

- **Draft says**: B7's figure shows that curves of single inputs do not pay.
- **Files say**: B7 compares T18s with T18l: -0.002 [-0.036, +0.024] (`analysis18.txt` line 176, whose label
  the draft inherits). T18s left the line in 18 of 89 spread cells: the additive kind in 13 and a curve of a
  single input in **5** (`audit_work/extra2.py`). In those 5 cells the single-input curve is +0.111 against
  the line, ahead in 4 and behind in 1; the 13 additive cells are -0.059, with the two large losses
  (`wooldridge/prison` -0.95, `sandwich/InstInnovation` -0.54). The whole learner took a single-input curve in
  no spread cell. So the figure is about the additive kind; single-input curves were taken too rarely to say
  whether they pay, and where taken they were ahead.
- **Class**: OVERREACH (a reading the comparison does not license; the registered label is at fault, the draft
  repeats it).
- **Correction**: "B7 failed: the learner without combined arguments is not ahead of its straight line
  (-0.002). What it added to the line was mostly the additive kind (13 of 18 cells), which cost on two panels;
  it took a curve of a single input in 5 cells (+0.111 there, 4 ahead and 1 behind), too few to read."

### 12. Section 6, fourth bullet: "The verdicts themselves were forecast in the right direction: sound (0.80), not ahead (0.70), the search does not pay (0.92)"

- **Draft says**: all three verdicts were forecast in the right direction.
- **Files say**: the search verdict has three outcomes (`PREREG.md` line 423). The forecast was pays 0.08,
  costs 0.50 (B6, line 462), which leaves 0.42 for the outcome that happened, "neither". The most probable
  forecast, "costs", was wrong. Section 4 of the draft says so ("My forecast leaned to 'costs' (0.50); it did
  not cost"); section 6 recasts it as a hit by merging two outcomes.
- **Class**: OVERREACH.
- **Correction**: "Two of the three verdicts were forecast in the right direction: sound (0.80) and not ahead
  (0.70). For the search I had 'costs' at 0.50, 'neither' at 0.42 and 'pays' at 0.08; it came out 'neither'."

### 13. Section 3, third bullet: "Against the classical forms with the same kind of mean, the learner's base is ahead … The drift is part of that"

- **Draft says**: the learner's line beats RC by +0.114 and the drift is part of that.
- **Files say**: the drift is all of it. RC is the learner's own routine (`PREREG.md` line 525) and its error
  equals that of the learner without drift in every one of the 65 cells where T18d0 took the line (maximum
  difference 0.0; `audit_work/rc_check.py`). Against the rival that has the same drift the base has no edge:
  T18l against GAMM is -0.015 [-0.068, +0.046], behind on 23 of 30. The bold sentence also sits oddly beside
  the registered reading the draft quotes at the top, "The learner's base is not better than theirs".
- **Class**: OVERREACH.
- **Correction**: "The learner's straight line against RC, which is the same line without drift: +0.114. That
  is the drift's worth and nothing else. GAMM has the same drift and the line is not ahead of it (-0.015)."

### 14. Section 5, first sentence: "so nothing in the inputs can explain the outcomes"

- **Draft says**: under the control nothing in the inputs can explain the outcomes.
- **Files say**: `PREREG.md` lines 555 to 558 say how a borrowed input can: "a curve of an input's level takes
  that system up, the fitted spread of levels falls, and the other left-out systems gain evidence". The
  control did leave the line three times, and not only in small fleets (finding 21).
- **Class**: OVERREACH (minor).
- **Correction**: "so the inputs carry nothing about a subject's outcomes over time; a borrowed input's level
  can still stand in for a subject's level (PREREG section 8)."

### 15. Section 12: "level with a careful classical smoother, with one input and with several"; recommendation 1: "Two registered tests on data chosen by others say a classical smoother is enough there"

- **Draft says**: level with one input; two registered tests support the conclusion about real panels.
- **Files say**: with one input "level" is the spread cells. In the shared cells the learner is behind SMOOTH
  on 23 of 36 and the registered expectation failed (A9); behind the classical chooser by -0.290 [-0.633,
  -0.015]; behind each subject alone on median absolute error, -0.366 [-0.716, -0.093] (`analysis18.txt` lines
  60 to 64). On "two registered tests": ARC-17 tested the predecessor with one input (`PREREG.md` lines 10 to
  13, 22); panels with several inputs have been tested once, here, and part B shares nine or ten datasets
  with part A (finding 24).
- **Class**: OVERREACH.
- **Correction**: "level … on windows at random places, with one input and with several; where every window
  is at the start it is behind with one input." And: "One registered test with several inputs and two with
  one say …".

### 16. "Ten things", second bullet: "The gain over the ARC-17 learner is firm"

- **Draft says**: firm, with the two spread-cell figures on root mean squared error.
- **Files say**: firm on that measure in spread cells. Part A, median absolute error: +0.089 [-0.070, +0.235]
  (the draft's own table). Part A, shared cells: +0.080 [-0.244, +0.394], 19:17, and on median absolute error
  -0.190 [-0.500, +0.073], 14:22 (`analysis18.txt` line 66). Part B, shared cells: +0.078 [-0.007, +0.171]
  (line 151).
- **Class**: OVERREACH.
- **Correction**: add "on the registered measure in spread cells; in shared cells, and in part A on median
  absolute error, the intervals include 0."

---

## UNSUPPORTED

### 17. Section 6, on A9: "I registered the expectation from the development mean, which hid how much two or three datasets can carry"

- **Draft says**: the development mean hid a concentration like the one seen here.
- **Files say**: there was nothing of that size to hide. Development shared cells against SMOOTH: -0.037
  [-0.162, +0.072], 19:14 of 33 (`dev/rehearsal/analysis18.txt` line 60). The lowest per-dataset values in
  `dev/rehearsal/one_log.txt` are about -0.99, -0.96 and -0.66. The fresh run has -3.36 and -2.57.
- **Class**: UNSUPPORTED.
- **Correction**: "Development held no failure of this size (its lowest shared cell was about -1.0); the fresh
  datasets did."

### 18. Section 6, on B7 and B10: "those five were all regions or firms by year. On 30 panels from many fields it kept the line in 72%"

- **Draft says** (by implication): the development panels left the line more often because of their kind, and
  the fresh panels are from many fields.
- **Files say**: by the choosers' own descriptions (`choosers/multi_c1.txt`, `multi_c2.txt`, `multi_c3.txt`),
  20 of the 30 fresh panels are regions (municipalities, states, countries) or firms by year or quarter, the
  development kind; seven are US states by year. Section 13 of the draft says as much ("Many of part B's are
  countries, states or firms by year"), against "many fields" here. On those 20 the learner left the line in
  13 of 59 spread cells (22%); on the other 10 in 12 of 30 (40%) (`audit_work/fields.py`; the classification
  is mine, made after the outcome, and `collegeScorecard/scorecard` could be put on either side). So the kind
  of panel does not account for development's 12 of 15; the direction is the other way.
- **Class**: UNSUPPORTED.
- **Correction**: "On the five development panels, all of them seen and designed on, the learner left the line
  in 12 of 15 spread cells; on 30 fresh panels, 20 of them of the same kind, in 25 of 89."

---

## OMISSION

### 19. Section 2 and "Ten things", third bullet: the shared-cell split ("-0.511 against SMOOTH and -0.327 against its own straight line" in 16 curve cells; "+0.064 against SMOOTH" in 20 line cells)

- **Draft says**: where it took a curve the learner is far behind; where it kept the line it is ahead of
  SMOOTH.
- **Files say** (`audit_work/extra1.py`, `extra2.py`, from `results/one/real/`): both halves are carried by
  one or two datasets, and the draft applies the leave-out only to the whole.
  - Curve cells: medians -0.159 against SMOOTH and **-0.020 against the line**. Without the two lowest
    (`diggle.cow`, `voter_count_spec_tbl_df`) the other 14 are -0.161 against SMOOTH and **+0.046 against the
    line**; without three, -0.097 and +0.126.
  - Line cells: the +0.064 is one dataset, `reshape2/french_fries` (+1.274). Without it the mean is **+0.000**;
    the median is -0.019; the learner is ahead in 8 and **behind in 12**.
  - The whole: 13 ahead, 23 behind; sign test p = 0.13.
- **Class**: OMISSION (it changes the reading: the line cells are not "ahead", and the curve is not worse than
  the line outside two datasets).
- **Correction**: add the medians and both leave-outs; replace "in the 20 where it kept the line it is +0.064
  against SMOOTH" with "… +0.064 (one dataset; +0.000 without it, behind in 12 of 20)".

### 20. Section 2, shared-cells table: rows and measures left out

- **Draft says**: five rows, root mean squared error only.
- **Files say** (`analysis18.txt` lines 60 to 72): the rows left out are the ones where the learner looks
  worst. ALONE (each subject by itself): -0.159 [-0.482, +0.098]; on median absolute error -0.366 [-0.716,
  -0.093], 14:22; share within 0.25 -0.037 [-0.075, -0.003]. The best classical form in hindsight: -0.532
  [-0.886, -0.253], 7:29. CV on median absolute error: -0.375 [-0.751, -0.087]. Mean share within 0.25: T18
  0.268, SMOOTH 0.279, ALONE 0.305, CV 0.313. With every window at the start, pooling across the fleet did
  not help the learner against fitting each subject alone.
- **Class**: OMISSION.
- **Correction**: give the full shared table with all three measures, as for the spread cells, or at least the
  ALONE and hindsight rows.

### 21. Section 5 and the part B table, row T18n: the control

- **Draft says**: the control kept the line in 116 of 119; three departures named with their fleet sizes; the
  learner against the control +0.203, 19:11, without comment.
- **Files say**:
  - The learner is **behind its own control** (the learner fed another subject's inputs, shuffled) on 10 of
    the 29 panels with a value: `plm/EmplUK` -0.488, `tsibbledata/global_economy` -0.313, `stevedata/PPGE`
    -0.186, `collegeScorecard/scorecard` -0.107, and six smaller (`audit_work/extra3.py`). On a third of the
    panels the learner with the real inputs predicts worse than the same learner with inputs that carry
    nothing. The draft's headline for part B and its section 12 do not mention it.
  - The departures are in fleets of 20, 51 and 100 subjects. The registered account of how the control can
    leave the line is "a small fleet" (`PREREG.md` line 555). Two of the three are not small.
  - In `stevedata/PPGE` spread 1 the control's evidence is 4646.04 with five kinds failed, and with the level
    left free 600610230385328.8 (`read18_out.txt` lines 82 to 83): a numerical blow-up, not evidence. In that
    cell the control's error (1.127) is lower than the learner's (1.580).
- **Class**: OMISSION.
- **Correction**: add a bullet to section 5 with the three points; in the limits, say the control's departures
  were not confined to small fleets and one of them is numerical.

### 22. Headline 3 and section 4: the search, other measure and the count

- **Draft says**: +0.006 [-0.002, +0.017], 6:4; "neither pays nor costs".
- **Files say**: on median absolute error the same comparison is -0.004 [-0.010, -0.001], 2 ahead and 8
  behind (the draft's own table; `analysis18.txt` part B spread table). It is the only interval in that row
  that excludes 0 and it goes against the search; the text never mentions it. Of the "4 behind", one is
  `plm/Parity`, where T18s failed in the same cell as T18: with a value the count is 6:3 (and 6:2 for T18f,
  not 6:3). The registration's own limit on this comparison (`PREREG.md` lines 573 to 574: it "measures the
  combined arguments together with the larger margin that more candidates bring") is not repeated.
- **Class**: OMISSION.
- **Correction**: add one sentence with the median-absolute-error figure, and note that one "behind" in the
  T18s and T18f rows is the panel where both forms failed.

### 23. Sections 4 and 5: figures on the choice of kind that are in the outputs and not in the text

- **Files say**: in part B's shared cells the learner against its own line is -0.024 [-0.082, +0.021], 6:5,
  and against T18f -0.005 [-0.020, +0.010], 2:4 (`analysis18.txt` lines 152, 155); the draft gives only the
  spread-cell +0.004 and +0.009. T18f took a kind other than the line in 18 of 89 spread cells against the
  learner's 25, and the two evidences pick different kinds in 16 of 119 cells (lines 167, and the "fits"
  block). These bear on "Nothing here says the next version should change which evidence it uses".
- **Class**: OMISSION (minor).
- **Correction**: add the shared-cell figures beside the spread-cell ones in sections 4 and 5.

### 24. "Nine datasets are in both" ("Ten things", section 10, section 13)

- **Draft says**: nine datasets are in both parts.
- **Files say**: nine are *named* in both (`choosers/README.md` line 39 says "named"). A tenth is very probably
  in both under two names: `Ecdat/Males` in part A and `wooldridge/wagepan` in part B. Both result files
  record 545 subjects and 4,360 observations read; `choosers/one_c1.txt` line 23 describes "log hourly wage of
  545 young US men from the NLS Youth sample, each observed in the 8 years 1980-1987", and
  `choosers/multi_c3.txt` line 25 "the Vella-Verbeek panel of 545 young men over 8 years (1980-1987) … with
  the log wage as outcome". The data files are not in this folder, so the values could not be compared. The
  split of section 10 changes little: without the pair, +0.039 [-0.032, +0.120], 14:12 of 26, in part A and
  -0.008 [-0.054, +0.038], 7:13 of 20, in part B (`audit_work/overlap.py`). Within part A,
  `pharmaversesdtm/lb` and `admiral/admiral_adlb` are both described as laboratory data of a pilot clinical
  trial and may be one study under two names; that I could not check either.
- **Class**: OMISSION (the count is right by name only).
- **Correction**: "Nine datasets are named in both parts, and a tenth (`Ecdat/Males`, `wooldridge/wagepan`)
  appears to be the same panel under two names."

### 25. Section 8: a numerical warning and a non-finite evidence in the registered run

- **Draft says**: lists the failures; "every step returned 0".
- **Files say**: `results/multi_log.txt` line 119 holds `fleet18.py:194: RuntimeWarning: invalid value
  encountered in log` (the weighing with the level left free). The only non-finite value in part B's result
  files is in `agridat/kreusler.maize`, shared cell: `evidence_level_free` of the line is NaN for T18, T18s and
  T18f, and this is the cell where "every kind but the line failed" (`audit_work/warn.py`). The code drops a
  candidate when either of its two evidences is not finite (`fleet18.py` lines 323 to 326) and does not make
  that check for the line (line 316). So in that cell the kinds were probably not lost to "a failed fit", as
  the draft's bullet is headed, but to a weighing the learner does not use for its choice. Not shown without a
  rerun; it is a shared cell and no registered figure moves.
- **Class**: OMISSION.
- **Correction**: add to section 8: "One numerical warning was printed in part B (invalid value in the
  weighing with the level left free). In the shared cell of `agridat/kreusler.maize` the line's evidence with
  the level left free is not a number; the kinds lost there may have been lost in that weighing and not in
  their fits. Not diagnosed."

### 26. Section 9: post-hoc 1, two figures in its own outcome file and not in the draft

- **Files say**: in shared cells the cubic basis is -0.031 [-0.108, +0.017] against the frozen one, 12:18
  (`posthoc1/EXPECT.md` lines 144 to 145). Against GAMMQ the learner is ahead on 10 and behind on 20
  (`audit_work/ph_check.py`): two panels change side (`causaldata/texas`, `stevedata/PPGE`), which the draft's
  "the same 8 panels" (true of GAMMC) could be read to cover. The refitted frozen rival took 1,562 seconds
  there against 1,850 in the registered run (line 146), which says how far the seconds in the tenth of the
  "Ten things" depend on what else the machine was doing.
- **Class**: OMISSION (minor).
- **Correction**: add the shared-cell figure and the 10:20, and qualify the timing comparison as "in this run,
  on four processes".

---

## NIT

### 27. Section 5, third bullet: misquotation
The draft quotes "B16's count at least B8's and B17 fails". `PREREG.md` line 516: "B16's count **is** at least
B8's and B17 fails". Restore the word. (The test "interval above 0" for "holds clearly" is the draft's own;
the registration defines "clearly" only for B15. Say so.)

### 28. Bases of counts
- "Ten things", sixth bullet: "-0.015 [-0.068, +0.046] against -0.011" compares 30 panels with 29. On the same
  29: -0.015 [-0.068, +0.049], 7:22.
- "Ten things", tenth bullet: "Over the 120 cells of part B the learner's fits took 4,892 seconds": the
  learner ran in 119.
- Section 12: "On three in four cells": 64 of 89 is 72% (83 of 119 over all cells, 70%). "found nothing it
  trusted" is a gloss; in one cell it had no kind left to take.

### 29. Section 2, first bullet: "ahead of SMOOTH more clearly" on the other two measures
True of the median absolute error. The share within 0.25 is +0.021 [-0.002, +0.043]; its interval includes 0.

### 30. Section 13: "Post-hoc 1 varies one thing"; section 9: "By the meaning written before the run"
GAMMC changes the basis and the penalty, GAMMQ also the knots; `posthoc1/EXPECT.md` line 17 says "three pieces
are replaced". And "before the run" there means before the post-hoc fits and after the registered outcome; say
"written before the post-hoc fits".

### 31. Section 11: "its section 18"
`COMMITS.txt` line 6 has "ARC-17: correction to section 17 (what the trimming of post-hoc 2 leaves out)". One
of the two numbers is wrong, or the text should say "appended as section 18, correcting section 17". The
ARC-17 file is not in this folder.

### 32. Section 7
The heading is "Forecasts by others"; its first row is the author's own. `choosers/README.md` lines 31 to 32,
committed before the run, said "By the rule of ARC-17 … it is in time"; the draft now attaches no label,
which is the better course, but should say that the README had attached one.

### 33. Section 11, correction 1: "a bare catch"; section 15
The guard is `except Exception:` (`CORRECTIONS.md` line 29, `real18.py` line 291), not a bare `except:`; "a
catch that records nothing" would be exact. Section 15 does not list `posthoc1/dev/`,
`posthoc1/planted_ph1_out.txt`, `posthoc1/read_ph1.py`, `excluded.json` or `results/multi_log.txt` and
`one_log.txt`, all of which the text relies on or this audit used.

### 34. Section 3: "as the agent of another lab had said"
What the registration records is that the agent named GAMM "as the one to beat" (`PREREG.md` line 26), not
that it said GAMM would be the strongest of the five. Use the registration's words.

---

## Checked and found correct

- **Reproduction**: `analysis18.txt` and `analysis18.json` from the frozen `analyse18.py`; `read18_out.txt`
  from `read18.py`; both identical to the saved files. Own-code recomputation of every figure in the three
  tables (part A spread 10 rows, part A shared 5 rows, part B spread 14 rows; three measures, intervals,
  counts), of the main figure, the kinds (64, 12, 13, 0 of 89), the control counts (116 and 117 of 119), R1,
  R2, R4, R5, R6, R7, R9, R11, R12, R15 and R16.
- **All 27 expectations**: statement, probability and held/failed against `PREREG.md` section 6 and
  `analysis18.txt`; sums 7.35 + 8.47 = 15.82; 9 of 10 and 9 of 17; mean squared error 0.155 (0.110, 0.182);
  the five calibration bins.
- **Post-hoc 1**: all eight rows; -0.004 [-0.016, +0.004] 15:15; -0.007 [-0.032, +0.023] 8:22; -0.005
  [-0.039, +0.029]; +0.004 [+0.001, +0.009] and -0.010 [-0.029, +0.004]; 0 of 120 cells differ; 25 of 30
  within 0.02; `Lahman/Pitching` -0.142 and +0.000 without it; the same 8 panels against GAMMC; 3 of 8 against
  4.55; the planted 0.115.
- **Quotations**: the passage of PREREG section 7 at the top is verbatim; "the learner fails in a cell only if
  its straight line does" is verbatim (line 398); the registered limits repeated in sections 5 and 13 are in
  PREREG section 8.
- **Commits and times** against `COMMITS.txt` and `results/run_log.txt`: `99071e53` 05:09:19, `ab766151`
  05:12:28, `cf3cba6b` 05:34:30, `daaf8e9e` 05:36:04, `6ea91f62` 07:33:07, `9df625d3` 07:45:54; run 05:34:32
  to 07:31:25, every step 0, step seconds sum to the interval (7,013); 2 min 49 s and 9 min 40 s; four
  processes (`run18.sh`); post-hoc fits started 07:45:56, after their commit.
- **Counts of procedure**: 225 freeze entries, all OK; eight planted conditions passed; 36 and 30 candidates,
  all in, none dropped; choosers 12/12/12 and 12/6/12; 16 of 30 panels at 100 subjects and 6 of 36 at 300;
  five panels with the row number as order column; 12 two-input and 18 three-input panels; the nine names;
  development panels of at most 51 subjects; `ends18_out.txt` (7 of 7 in 144 cells, 5 of 5 in 120); caps (GAMM
  2 of 120, the learner's final fit 1 of 119, 20 cross-fits; none in part A); 4,892 and 1,850 seconds; the
  failures of `plm/Parity` spread 3 and `fpp3/aus_accommodation` shared with the forms named; -0.037, -0.012
  [-0.045, +0.020], +0.026 [-0.023, +0.079] of R4.
- **Development figures** against `PREREG.md` and `dev/rehearsal/`: +0.044, "about -0.02", +0.035 behind on
  three of five, -0.086, +0.216 to -0.045, 0.75 to 0.40, the -0.283 of ARC-17, 12 of 15 development spread
  cells off the line.
- Every other number in the draft was traced to a source line or is a correct rounding of a saved value
  (`audit_work/numscan.py`).

## Not checkable here (not errors)

- Times and contents of posts in the shared channel: 05:13 (freeze post), 05:24:50, 05:36, 05:53; what the
  outside reviewer said, asked or had read (the 0.60, the earlier 0.45 and its author's wish, "not
  independent", the request about a borrowed cutoff, the hypothesis about the marginal basis and the request
  not to call the frozen rival equivalent to the named software, the finding in ARC-17); that the other lab's
  agent was asked for a yes or no on B1 and sent nothing.
- What each commit contains: `COMMITS.txt` has subjects only, so "committed before anything was fetched",
  "committed as they stood" and "committed with its output" rest on the subjects and times. The times of
  05:22:01 and 05:32:12 for the lists are in `choosers/README.md` only.
- "Nothing was rerun"; "nothing was read from a stopped start" beyond what `run_log.txt` shows; "I have not
  opened the choosers' download folders"; whether other work ran on the machine during the run.
- The ARC-17 correction: its text, its section number and "No figure of ARC-17 changed".
- Whether `Ecdat/Males` and `wooldridge/wagepan` hold the same values, and whether the two clinical
  laboratory datasets of part A are one study (finding 24): no data file is in this folder.
- Whether, in the three lowest shared cells of part A, the held-out points lie beyond every subject's window
  and not only their own (finding 7).
- The named software's defaults (section 9 calls its own account of them an "unchecked recollection").
- The first paragraph of section 12 on what "the direction asks".
