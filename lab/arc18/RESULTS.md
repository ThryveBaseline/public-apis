# ARC-18 results: the rebuilt fleet learner on fresh real data

Registered in `PREREG.md` and frozen by hash (225 entries) at commit `99071e53` (05:09:19 UTC on 24 December
2026), before any test dataset was chosen. Six fresh assistant instances then chose the datasets, three for
each part, each from a third of a public index. Their answers and the two candidate lists built from them
were committed at `cf3cba6b` (05:34:30) before anything was fetched. `run18.sh` ran once from that commit,
from an empty data folder into an empty output folder, from 05:34:32 to 07:31:25 UTC on four processes. Both
hash lists verified, the planted check passed, every step returned 0 (`results/run_log.txt`) and nothing was
read from a stopped start. The outputs were committed as they stood (`6ea91f62`) before any reading of them
was written. Nothing was rerun.

The learner (T18) looks for a common law across many small noisy systems. ARC-17 put its predecessor on real
data chosen by others and it lost to a classical mixed-model smooth by -0.283 in log error ratio. This test
asked three things of the rebuilt version. Figures are the mean over datasets of log(rival's error / the
learner's error) on root mean squared error, with a 95% interval from resampling datasets; positive means the
learner has the lower error.

**1. The repair is sound.** With one input, on 36 fresh datasets, the learner is +0.050 [-0.011, +0.115]
against the classical smooth that beat its predecessor (SMOOTH): ahead on 20 datasets, behind on 16. The
registered line was -0.10. I had given this 0.80.

**2. With several inputs it is not ahead of the classical rivals.** On 30 fresh panels the registered main
figure is -0.011. Against the tensor-product smooth that an agent of another lab named as the one to beat
(GAMM) the learner is -0.011 [-0.043, +0.022], ahead on 8 and behind on 22. Against a chooser over five
classical forms (CV) it is +0.028 [-0.021, +0.089], ahead on 12 and behind on 18. The main figure is the
lower of the two and had to be above 0. I had given "ahead" 0.30.

**3. The search for combined arguments neither pays nor costs.** Against the same learner with that search
switched off (T18s): +0.006 [-0.002, +0.017]. The registered lines were +0.03 and -0.03. I had given "pays"
0.08 and "costs" 0.50.

The control was clean by its rule: it kept the straight line in 116 of the 119 cells where it ran, and the
rule allows one cell in twenty to leave it. So the adoptions of part B are not suspect on that count.

Eighteen of the twenty-seven expectations held; the probabilities given to them sum to 15.82 (part A: 9 of
10 against 7.35; part B: 9 of 17 against 8.47).

In the words registered for this outcome (PREREG section 7): "A1 holds, B4 fails (my forecast, 0.70): with
several inputs the classical smoothers are enough. The learner's base is not better than theirs, and choosing
the kind of mean by left-out evidence does not beat a tensor-product smooth fitted with care. What the lab's
line of work from ARC-14 on would then have left is the control and the habit of auditing the rival, not a
better predictor."

What a reader should know before using those headlines.

- **"Sound" means level with SMOOTH, not ahead of it.** With one input the learner is a classical mixed
  model by design, as the registration said. The interval includes 0, and 20 against 16 is a majority no
  sign test would notice (exact two-sided p = 0.62; not a registered test). Against the best classical form
  picked cell by cell with the answers in hand it is behind: -0.063 [-0.126, -0.008], ahead on 14 and behind
  on 22.
- **Against GAMM the learner is level by the mean and behind by the count.** It is behind on 21 of the 29
  panels with a value, with a median of -0.010, mostly by small amounts: behind by more than 0.01 on 15 and
  by more than 0.02 on 8, and ahead by more than either on 5. An exact sign test on 8 against 21 gives
  p = 0.024. That count is on the registered measure; on median absolute error it is 12 ahead and 17 behind,
  on the share within 0.25 it is 11 and 17 with one level, and a sign test tells neither from an even split
  (p = 0.46 and 0.34; R30). The mean is held near 0 by one panel,
  `wooldridge/prison` (+0.322), and the gain there is the
  straight line's: the line alone is +0.640 against GAMM on that panel and the learner's choice of kind cost
  0.318 of it. Without that panel the figure is -0.023 [-0.054, -0.001]. Without the lowest panel,
  `Lahman/Pitching` (-0.307), it is -0.000 [-0.026, +0.031]. None of these readings was registered
  (`readings/read18_out.txt`, R18). The registered verdict, "not ahead", does not depend on them.
- **Against the chooser a few panels at both ends move the mean.** It is +0.028 with an interval that
  includes 0; the learner is behind the chooser on 17 of the 29 panels with a value (median -0.0045). The
  mean is +0.000 without the two highest panels, +0.051 [+0.008, +0.102] without the two lowest, and +0.023
  [-0.002, +0.055] without both pairs (R19, R28).
- **The gain over the ARC-17 learner is firm on the registered measure in spread cells**: +0.294 [+0.179,
  +0.411], ahead on 30 of 36, with one input; +0.168 [+0.105, +0.232], ahead on 26 of 30, with several. In
  shared cells (+0.080 [-0.244, +0.394] and +0.078 [-0.007, +0.171]) and in part A on median absolute error
  (+0.089 [-0.070, +0.235]) the intervals include 0.
- **Where every window sits at the start of the series, the learner's curve fails badly on two datasets,
  and the registered expectation about those cells failed (A9).** In the shared cells of part A the learner
  is -0.192 [-0.491, +0.037] against SMOOTH, behind on 23 of 36; the median dataset is -0.031. On the two
  lowest datasets the learner's error is 31.7 and 49.6, where SMOOTH's is 1.1 and 3.8 and the learner's own
  straight line has 3.6 and 1.2. (The unit of every error here is the standard deviation of the outcomes in
  the fleet's windows.) Without those two the mean is -0.029. Both halves of the split by what the learner
  took are carried by one or two datasets. In the 16 shared cells where it took a curve it is -0.511 against
  SMOOTH and -0.327 against its own straight line; on the 14 that remain without the two lowest, the curve
  is +0.046 against the line. In the 20 cells where it kept the line it is +0.064 against SMOOTH: +0.000
  without the highest dataset, +0.107 without the lowest, and behind in 12 of the 20. Shared cells do not
  carry the verdict
  (section 2; these splits were read after the outcome).
- **In part B the learner mostly kept the straight line**: in 64 of its 89 spread cells. It took the
  additive kind in 12 and a curve of a combined argument in 13, and never a curve of a single input. The
  expectation that it would leave the line in at least half (B10, 0.65) failed.
- **The learner's straight line alone is as close to GAMM as the whole learner is**: -0.015 [-0.068, +0.049]
  on the same 29 panels, against -0.011. What the choice among kinds adds over the line is +0.004 [-0.031,
  +0.033] (section 4).
- **On 10 of the 29 panels the learner is behind its own control**, which is the same learner given another
  subject's inputs shuffled in time: on four of them by more than 0.1 and on three by about 0.01 or less. It
  is ahead of its control by more than 0.1 on 14 panels, and the median is +0.096 (R22, R29).
- **The learner failed in one cell, and a sentence of the registration did not hold.** In one spread cell of
  `plm/Parity` it raised a singular-matrix error. By the registered rule that panel has no value and is
  counted behind: it is one of the 22. With the value of its other two cells in its place the figure against
  GAMM is -0.012. The registration said the learner fails in a cell only if its straight line does; in that
  cell the straight line alone ran (section 8; `CORRECTIONS.md`, entry 3).
- **The parts are not independent samples.** Nine datasets are named in both, with one input in part A and
  several in part B; that was visible in the lists and written down before the run (`choosers/README.md`).
  A tenth is in both under two names, which the audit of this text found: `Ecdat/Males` in part A and
  `wooldridge/wagepan` in part B hold the same 545 subjects and the same 4,360 subject-years, with outcomes
  that agree to 1.2e-7 (`readings/same_panel_out.txt`, `readings/same_rows_out.txt`). Within part A, each of the
  330 rows of `admiral/admiral_adlb` has a row of `pharmaversesdtm/lb` with the same patient, test, study day
  and value (240 distinct rows; the other 90 repeat one of them): the smaller file is drawn from the larger.
- **The rival is my own numpy version of the model, not the reference software.** An outside reviewer named
  its marginal basis as the one difference most likely to favour the learner. That was tested after the
  outcome with expectations committed first (section 9).
- **It costs more than the rival it does not beat.** In this run, on four processes, the learner's fits in
  part B took 4,892 seconds (it ran in 119 of the 120 cells) and GAMM's 1,850. The same rival fitted again
  for post-hoc 1 took 1,562, so these seconds depend on what else the machine was doing.

## 1. Verdicts

| question | registered rule | figure | verdict |
|---|---|---|---|
| Part A: is the repair sound? | T18 against SMOOTH at least -0.10 | +0.050 [-0.011, +0.115], 20:16 of 36 | sound |
| Part B: ahead of the classical rivals? | the lower of T18 against CV and against the strongest single classical form, above 0 | -0.011 (against GAMM, the strongest; against CV +0.028) | not ahead |
| Part B: clearly ahead? | both 95% intervals above 0 | [-0.043, +0.022] and [-0.021, +0.089] | no |
| Part B: does the search pay? | T18 against T18s at least +0.03; costs if at most -0.03 | +0.006 [-0.002, +0.017], 6:4 of 30 | neither |
| Are part B's adoptions suspect? | the control leaves the line in more than 5% of its cells | 3 of 119 (2.5%) | no |

Both parts have more than the 8 datasets a verdict needs: all 36 candidates of part A and all 30 of part B
passed the mechanical conditions. None was left out, none failed in the harness. In the row for the search,
one of the 4 panels behind is `plm/Parity`, where T18s failed in the same cell as T18.

The planted check passed all eight of its conditions before anything was fetched (`results/planted_log.txt`).

## 2. Part A: one input, 36 datasets

Spread cells (three a dataset, windows at random places), which carry the registered figures. Each row is
the learner against one rival; the last two columns are the two measures registered beside the error.

| rival | root mean squared error | ahead:behind | median absolute error | share within 0.25, T18 minus rival |
|---|---|---|---|---|
| SMOOTH, the classical fleet curve with pooled level, slope and shape deviation | +0.050 [-0.011, +0.115] | 20:16 | +0.116 [+0.035, +0.196] | +0.021 [-0.002, +0.043] |
| MEAN, one curve and a level for each subject | +0.078 [-0.001, +0.154] | 26:10 | +0.259 [+0.152, +0.391] | +0.055 [+0.032, +0.082] |
| LINE | +0.894 [+0.697, +1.119] | 36:0 | +0.598 [+0.375, +0.817] | +0.173 [+0.123, +0.227] |
| ALONE, each subject by itself | +0.507 [+0.363, +0.660] | 32:4 | +0.371 [+0.152, +0.576] | +0.128 [+0.079, +0.183] |
| CV, the classical chooser | +0.190 [+0.087, +0.317] | 28:8 | +0.172 [+0.066, +0.283] | +0.051 [+0.030, +0.078] |
| the best classical form in each cell, in hindsight | -0.063 [-0.126, -0.008] | 14:22 | -0.139 [-0.275, -0.023] | -0.017 [-0.042, +0.003] |
| TOOL, the ARC-17 learner as frozen | +0.294 [+0.179, +0.411] | 30:6 | +0.089 [-0.070, +0.235] | +0.044 [+0.012, +0.074] |
| T18line, the learner's straight line only | +0.203 [+0.093, +0.338] | 22:1 | +0.178 [+0.063, +0.305] | +0.061 [+0.027, +0.101] |
| T18curve, the learner's curve only | -0.016 [-0.045, +0.008] | 8:10 | -0.020 [-0.060, +0.012] | -0.005 [-0.016, +0.004] |
| T18d0, the learner without drift | +0.076 [+0.012, +0.146] | 29:7 | +0.026 [-0.026, +0.077] | +0.008 [-0.008, +0.021] |

- On median absolute error the learner is ahead of SMOOTH more clearly than on the registered measure:
  +0.116 [+0.035, +0.196], ahead on 29 of 36. Of held-out points within 0.25 it has 0.548 against 0.527, a
  difference of +0.021 [-0.002, +0.043] whose interval includes 0.
- In development, on the 33 datasets the design was made on, the figure against SMOOTH was +0.044. I had
  written that this was optimistic and expected about -0.02 on fresh data. It came out at +0.050.
- The choice between line and curve earns its place against the line (+0.203) and is no better than always
  taking the curve (-0.016, ahead on 8 and behind on 10).
- The drift is worth +0.076, ahead on 29 of 36.
- The classical chooser is well behind its own best member here: it took the form with the lowest error in
  29 of 108 spread cells (`readings/read18_out.txt`, R7).

**Shared cells** (one a dataset; every subject's window is its first observations, and a held-out point is
one outside its own subject's window):

| rival | root mean squared error | ahead:behind | median absolute error | share within 0.25, T18 minus rival |
|---|---|---|---|---|
| SMOOTH | -0.192 [-0.491, +0.037] | 13:23 | -0.174 [-0.524, +0.089] | -0.011 [-0.053, +0.027] |
| MEAN | -0.181 [-0.486, +0.045] | 17:19 | -0.083 [-0.425, +0.185] | +0.006 [-0.038, +0.046] |
| LINE | +0.124 [-0.218, +0.411] | 29:7 | -0.054 [-0.434, +0.261] | +0.006 [-0.032, +0.042] |
| ALONE | -0.159 [-0.482, +0.098] | 20:16 | -0.366 [-0.716, -0.093] | -0.037 [-0.075, -0.003] |
| CV | -0.290 [-0.633, -0.015] | 17:19 | -0.375 [-0.751, -0.087] | -0.045 [-0.088, -0.006] |
| the best classical form in each cell, in hindsight | -0.532 [-0.886, -0.253] | 7:29 | -0.686 [-1.069, -0.389] | -0.102 [-0.146, -0.066] |
| TOOL | +0.080 [-0.244, +0.394] | 19:17 | -0.190 [-0.500, +0.073] | -0.014 [-0.058, +0.034] |
| T18line | -0.145 [-0.447, +0.085] | 7:9 | -0.190 [-0.524, +0.079] | -0.012 [-0.044, +0.018] |
| T18curve | -0.013 [-0.074, +0.045] | 8:12 | -0.003 [-0.102, +0.084] | -0.009 [-0.030, +0.005] |
| T18d0 | +0.049 [-0.009, +0.119] | 26:9 | +0.008 [-0.074, +0.081] | -0.004 [-0.023, +0.013] |

Mean share of held-out points within 0.25: T18 0.268, SMOOTH 0.279, ALONE 0.305, CV 0.313.

A9 (shared cells: against SMOOTH at least -0.10, given 0.65) failed. What the files show about it, read
after the outcome (`readings/read18_out.txt`, R3, R15, R17 and R20):

- **With every window at the start the learner is not shown to gain from the fleet over fitting each
  subject alone.** Against ALONE it is ahead on 20 of 36 on the registered measure, with a mean of -0.159
  [-0.482, +0.098] that two datasets carry: +0.000 [-0.214, +0.168] without `agridat/diggle.cow` and
  `usdatasets/voter_count_spec_tbl_df`. On median absolute error it is behind, -0.366 [-0.716, -0.093], on 22
  of 36, and stays behind without the two (-0.213 [-0.455, -0.010]). Against the classical chooser it is
  -0.290 [-0.633, -0.015], which is mostly those two datasets: -0.096 [-0.276, +0.069] without them, 17
  ahead and 17 behind (R27).
- The loss against SMOOTH is concentrated. The six lowest datasets are -3.359 (`agridat/diggle.cow`), -2.567
  (`usdatasets/voter_count_spec_tbl_df`), -0.999, -0.798, -0.749 and -0.568. The median over the 36 is
  -0.031; 15 are within 0.10 either way, 12 below, 9 above. Without the lowest the mean is -0.101, without
  the two lowest -0.029, without the three lowest +0.001. The count is 13 ahead and 23 behind (exact sign
  test p = 0.13; not a registered test).
- In five of those six the learner took a curve. In the two lowest its error is 31.7 and 49.6 where its own
  straight line has 3.6 and 1.2.
- In the three lowest every subject is off by about the same amount (R15): all 26 subjects of
  `agridat/diggle.cow` between 30.1 and 33.4, all 52 of `usdatasets/voter_count_spec_tbl_df` between 48.7
  and 51.4, all 32 of `itsadug/eeg` between 28.2 and 34.4. So the error is common to the fleet, not in a few
  subjects; which shared term carries it was not examined. Those three curves were taken on evidence of
  48.7, 173.0 and 10.0 over the line, against a margin of 4.61: inside the windows the curve was well
  supported.
- The split by what the learner took (R20). It took a curve in 16 shared cells. There it is -0.511 against
  SMOOTH (median -0.159) and -0.327 against its own straight line (median -0.020; ahead of the line in 7
  cells, behind in 9). Two datasets carry both means: on the other 14 the curve is -0.161 against SMOOTH and
  +0.046 against the line, and without `itsadug/eeg` as well -0.097 and +0.126. The curve was far ahead of
  the line on `nlme/Spruce` (+1.536) and `agridat/hanks.sprinkler` (+0.836). In the 20 cells where it kept
  the line it is +0.064 against SMOOTH. Without the highest dataset (`reshape2/french_fries`, +1.274) the
  mean is +0.000; without the lowest (`agridat/hernandez.nitrogen`, -0.749) it is +0.107 (R31). The median
  over the 20 is -0.019, and the learner is behind in 12 of them.
- Beyond a shared window no form here is clearly ahead of SMOOTH (R17). The classical chooser has the highest
  mean there (+0.099 [-0.019, +0.222] against SMOOTH, ahead on 13 datasets, behind on 11 and level on 12)
  and is behind SMOOTH in the spread cells (-0.141 [-0.243, -0.059]). It validates on the points at the ends
  of the windows; whether that is why was not examined.
- What this supports: on two datasets, three with `itsadug/eeg`, a curve that was well supported inside the
  windows was far worse than the line beyond them; on the other curve cells the curve was no worse than the
  line. What it does not show is why. No fit was opened. The registration records that placing the knots
  over the training range only, the plain way to stop a curve at the windows' edge, was tried in development
  and "lost the fleet's trend beyond the window".

## 3. Part B: several inputs, 30 panels

Spread cells. The five classical forms first, then the chooser over them, then the learner's own variants.

| rival | root mean squared error | ahead:behind | median absolute error | share within 0.25, T18 minus rival |
|---|---|---|---|---|
| OWN, each subject's own plane | +0.886 [+0.668, +1.084] | 27:3 | +0.482 [+0.351, +0.607] | +0.135 [+0.104, +0.166] |
| WITHIN, common slopes and a level each | +0.129 [+0.047, +0.220] | 20:10 | +0.411 [+0.257, +0.600] | +0.084 [+0.054, +0.118] |
| RC, levels and slopes from a fitted distribution | +0.101 [+0.044, +0.169] | 20:10 | +0.121 [+0.050, +0.204] | +0.031 [+0.014, +0.050] |
| ADD, a level each and a penalised curve of every input | +0.155 [+0.059, +0.269] | 19:11 | +0.329 [+0.179, +0.507] | +0.075 [+0.045, +0.112] |
| GAMM, the tensor-product smooth with pooled levels, slopes and drift | -0.011 [-0.043, +0.022] | 8:22 | +0.002 [-0.022, +0.028] | -0.001 [-0.006, +0.004] |
| CV, the chooser over the five | +0.028 [-0.021, +0.089] | 12:18 | +0.024 [-0.022, +0.072] | +0.013 [+0.004, +0.022] |
| the best of the five in each cell, in hindsight | -0.091 [-0.129, -0.056] | 0:30 | -0.058 [-0.103, -0.024] | -0.012 [-0.019, -0.006] |
| OLD, the ARC-17 learner as frozen | +0.168 [+0.105, +0.232] | 26:4 | +0.107 [+0.015, +0.200] | +0.041 [+0.022, +0.060] |
| T18l, the learner's straight line only | +0.004 [-0.031, +0.033] | 9:7 | +0.025 [-0.007, +0.065] | +0.005 [-0.002, +0.016] |
| T18a, its additive kind only | +0.003 [-0.019, +0.024] | 17:10 | +0.019 [-0.010, +0.059] | +0.001 [-0.004, +0.007] |
| T18s, without combined arguments | +0.006 [-0.002, +0.017] | 6:4 | -0.004 [-0.010, -0.001] | +0.000 [-0.003, +0.003] |
| T18f, the choice with the level left free | +0.009 [-0.001, +0.023] | 6:3 | -0.002 [-0.010, +0.003] | +0.001 [-0.001, +0.002] |
| T18d0, without drift | +0.074 [+0.014, +0.144] | 19:11 | +0.094 [+0.024, +0.176] | +0.027 [+0.012, +0.045] |
| T18n, the control (another subject's inputs, shuffled in time) | +0.203 [+0.077, +0.339] | 19:11 | +0.252 [+0.116, +0.390] | +0.082 [+0.046, +0.126] |

Counts are of 30 with one panel (`plm/Parity`) counted behind in every row, as registered; means and
intervals are over the 29 with a value.

- **GAMM is the strongest single classical form** (B13 held); an agent of another lab had named it as the
  one to beat. Against it the learner is level by the mean on all three measures and behind by the count on
  the registered measure: on 21 of the 29 panels with a value, median -0.010 (R18; the cautions at the top
  give the bands and the two panels that move the mean). On median absolute error it is ahead on 12 and
  behind on 17, on the share within 0.25 ahead on 11 and behind on 17 (R30).
- **The chooser over the five was not better than GAMM alone**: -0.038 [-0.103, +0.023] against it, ahead on
  4 panels and behind on 13. It took GAMM in 57 of 90 spread cells and the form with the lowest error in 37
  (R7 and R12). Against the chooser the learner's mean is +0.028 with an interval that includes 0; it is
  behind on 17 of the 29 panels with a value, and the mean comes from four panels (`causaldata/texas`
  +0.483, `wooldridge/prison` +0.322, `plm/EmplUK` +0.315, `fpp3/aus_accommodation` +0.186; R19). The
  registered main figure takes the lower of the two comparisons because the rule was fixed that way in
  advance.
- **The learner's straight line against RC is the drift's worth and nothing else.** RC is the same line
  without drift: its error equals that of the learner without drift in all 65 cells where that took the line
  (R23). The line is +0.114 [+0.048, +0.190] against RC, ahead on 20 of 30, and the additive kind is +0.156
  [+0.060, +0.260] against ADD, ahead on 20 (R12). GAMM has the same drift, by design of the comparison, and
  the line is not ahead of it: -0.015 [-0.068, +0.046], behind on 23 of 30.
- In development, on five panels all seen, the figure against GAMM was +0.035 with the learner behind on
  three of five, and I had registered that I expected less on fresh panels. The search for combined arguments
  was -0.086 there, behind on three; on fresh panels it is +0.006.
- **By number of inputs** (R9, read after the outcome): against GAMM -0.008 [-0.028, +0.013] on the 12 panels
  with two inputs and -0.013 [-0.066, +0.046] on the 18 with three. Intervals this wide cannot tell the two
  apart.
- **Shared cells** (not registered for the verdict): against GAMM +0.010 [-0.074, +0.076], ahead on 18 and
  behind on 12; against CV +0.007 [-0.080, +0.078]; against WITHIN +0.086 [-0.019, +0.192] (B12 held);
  against its own straight line -0.024 [-0.082, +0.021], ahead on 6 and behind on 5.

## 4. What the learner took in part B, and what it was worth

Kinds that made its predictions in the 89 spread cells where it ran: the straight line in 64, the additive
kind in 12, a curve of a combined argument (a sum, a difference, a ratio or a product of two inputs) in 13, a
curve of a single input in none.

- **Choosing among kinds, against always taking the line: +0.004** [-0.031, +0.033], ahead on 9 panels and
  behind on 7. In shared cells: -0.024 [-0.082, +0.021]. Against always taking the additive kind: +0.003.
- **B7 (given 0.75) failed**: the learner without combined arguments is not ahead of its straight line,
  -0.002 [-0.036, +0.024]. What that learner added to the line was mostly the additive kind. Of the 18 spread
  cells where it left the line, 13 were additive (-0.059 against the line there, ahead in 8 and behind in 5)
  and 5 were a curve of a single input (+0.111, ahead in 4 and behind in 1). Five cells are too few to say
  whether curves of single inputs pay (R21).
- **The 25 cells where it left the line**, against its own line in the same cell (`readings/read18_out.txt`,
  R6; read after the outcome): +0.014 on average, ahead in 16 and behind in 9. The 13 with a combined
  argument: +0.086, ahead in 9 and behind in 4. The 12 additive: -0.064, ahead in 7 and behind in 5, with one
  cell at -0.95 (`wooldridge/prison`) and one at -0.54 (`sandwich/InstInnovation`). These are 25 cells in 15
  panels, split after the outcome. They are a description, not a test.
- **The search's verdict stands on the registered comparison**, +0.006 against T18s over all panels: it
  neither pays nor costs. My forecast leaned to "costs" (0.50); it did not cost. On median absolute error
  the same comparison is -0.004 [-0.010, -0.001], ahead on 2 panels and behind on 8: the only interval in
  that row that excludes 0, and it goes against the search. Of the 4 panels counted behind on the registered
  measure, one is `plm/Parity`, where T18s failed in the same cell as T18. On three-input panels the figure
  is +0.012 [-0.003, +0.030], on two-input panels -0.001 (R9). As the registration says, this comparison
  measures the combined arguments together with the larger margin that more candidates bring, not the
  adoptions alone.
- Datasets where the learner kept the line in every spread cell (14): -0.009 [-0.022, +0.001] against GAMM.
  Where it left the line at least once (15): -0.013 [-0.078, +0.055] (R11).

## 5. The control, and the choice with the level left free

The control gives every subject another subject's inputs, shuffled in time within the window, so the inputs
carry nothing about a subject's outcomes over time. A borrowed input's level can still stand in for a
subject's level, as PREREG section 8 says.

- By the evidence (B8): the control kept the line in 116 of 119 cells, shared and spread. The three that
  left it are in `stevedata/PPGE` (20 subjects), `causaldata/texas` (51) and `sandwich/InstInnovation` (100).
  The registered account of how the control can leave the line is a small fleet with one system whose level
  stands out; two of these three fleets are not small. The control itself failed in one shared cell
  (`fpp3/aus_accommodation`, 8 subjects), which by the registered rule is in neither the count nor its base.
- One of the three departures looks numerical (not diagnosed). In `stevedata/PPGE`, spread cell 1, five of
  the control's kinds failed, and the kind it took has an evidence of 4,646 over the line; with the level
  left free the kind taken has 6.0e14 (R13). The second is no evidence at all. The first is the departure
  that B8 counts; that it is numerical too is likely and was not diagnosed. In that cell the control's
  error (1.127) is
  lower than the learner's (1.580).
- **The learner is behind its own control on 10 of the 29 panels with a value** (R22): `plm/EmplUK` -0.488,
  `tsibbledata/global_economy` -0.313, `stevedata/PPGE` -0.186, `collegeScorecard/scorecard` -0.107 and six
  smaller. Over all panels it is ahead, +0.203 [+0.077, +0.339]. On a third of the panels the learner with
  the real inputs predicted worse than the same learner with inputs that carry nothing.
- With the level left free (B16): 117 of 119.
- The learner against the same learner choosing with the level left free (B17): +0.009 [-0.001, +0.023],
  ahead on 6 panels and behind on 3, one of the 3 being `plm/Parity`, where both failed. B17 held. In shared
  cells the figure is -0.005 [-0.020, +0.010], ahead on 2 and behind on 4. With the level left free the
  learner took a kind other than the line in 18 of 89 spread cells, against 25, and the two evidences pick
  different kinds in 16 of 119 cells. The registered reading for "B16's count is at least B8's and B17
  fails" does not apply. The other registered reading is "B17 holds clearly: the guard is paid for in missed
  adoptions". The registration defines "clearly" only for B15, as an interval above 0; by that test it is
  not met here. These figures do not settle which evidence a next version should use.
- As registered, the control counts adoption on inputs that are not smooth in time. It does not bound
  adoption on smooth inputs that carry nothing.

## 6. Expectations and calibration

| | expectation | given | outcome | |
|---|---|---|---|---|
| A1 | against SMOOTH at least -0.10 | 0.80 | +0.050 | held |
| A2 | against SMOOTH within 0.10 either way | 0.70 | +0.050 | held |
| A3 | against the ARC-17 learner at least +0.15 | 0.85 | +0.294 | held |
| A4 | against MEAN above 0 | 0.80 | +0.078 | held |
| A5 | against the classical chooser above 0 | 0.85 | +0.190 | held |
| A6 | share within 0.25, T18 minus SMOOTH, above 0 | 0.60 | +0.021 | held |
| A7 | against T18 without drift above 0 | 0.75 | +0.076 | held |
| A8 | against its straight line only at least +0.10 | 0.80 | +0.203 | held |
| A9 | shared cells: against SMOOTH at least -0.10 | 0.65 | -0.192 | failed |
| A10 | ahead of SMOOTH on more datasets than behind | 0.55 | 20:16 | held |
| B1 | against GAMM above 0 | 0.40 | -0.011 | failed |
| B2 | against GAMM at least +0.10 | 0.12 | -0.011 | failed |
| B3 | against the classical chooser above 0 | 0.40 | +0.028 | held |
| B4 | main figure above 0 | 0.30 | -0.011 | failed |
| B5 | against T18s at least +0.03 | 0.08 | +0.006 | failed |
| B6 | against T18s at most -0.03 | 0.50 | +0.006 | failed |
| B7 | T18s against T18l above 0 | 0.75 | -0.002 | failed |
| B8 | the control keeps the line in at least 95% of its cells | 0.75 | 116 of 119 | held |
| B9 | against the ARC-17 learner above 0 | 0.85 | +0.168 | held |
| B10 | a kind other than the line in at least half of the spread cells | 0.65 | 25 of 89 | failed |
| B11 | share within 0.25, T18 minus CV, above 0 | 0.40 | +0.013 | held |
| B12 | shared cells: against WITHIN above 0 | 0.45 | +0.086 | held |
| B13 | the strongest single classical form is ADD or GAMM | 0.75 | GAMM | held |
| B14 | against T18 without drift above 0 | 0.70 | +0.074 | held |
| B15 | clearly ahead | 0.07 | no | failed |
| B16 | with the level left free the control keeps the line in at least 95% | 0.85 | 117 of 119 | held |
| B17 | against T18f above 0 | 0.45 | +0.009 | held |

Held 18 of 27 against 15.82 expected; mean squared error 0.155 (part A 0.110, part B 0.182). By what I gave
(`readings/read18_out.txt`, R5): all seven given 0.80 or more held; five of the six given 0.70 to 0.79; two
of the five given 0.50 to 0.69; four of the six given 0.20 to 0.49; none of the three given under 0.20.

What the misses say:

- **B7 (0.75) and B10 (0.65): I overrated how often the learner would leave the line on fresh panels.** On
  the five development panels, all of them seen and designed on, it left the line in 12 of 15 spread cells;
  on the 30 fresh panels in 25 of 89. The kind of panel does not explain the difference. By the auditor's
  reading of the choosers' descriptions, 20 of the 30 fresh panels are regions or firms by year or quarter,
  the development kind, and the learner left the line less often on those (13 of 59 spread cells) than on
  the other 10 (12 of 30). With the one borderline panel moved to the other side the counts are 13 of 62 and
  12 of 27. That classification is the auditor's, made after the outcome, and no committed script makes it.
  B7's figure is mostly about the additive kind (section 4).
- **A9 (0.65): I did not expect the curve to fail so badly beyond a shared window.** Development held no
  failure of this size: its shared cells were -0.037 [-0.162, +0.072] against SMOOTH over 33 datasets
  (`dev/rehearsal/analysis18.txt`), and by the auditor's reading of the development log the lowest dataset
  there was about -1.0. The fresh datasets have -3.36 and -2.57.
- **B6 (0.50)** was a coin and came out against "costs". **B3, B11, B12 and B17**, given 0.40 to 0.45, held.
  B3 held on the mean alone: the learner is behind the chooser on 17 of 29 panels.
- **Two of the three verdicts were forecast in the right direction**: sound (0.80) and not ahead (0.70). For
  the search I had "costs" at 0.50 and "pays" at 0.08, which leaves 0.42 for "neither"; it came out
  "neither".
- One run. Nothing about the calibration of these numbers can rest on it, as the registration said.

## 7. Forecasts by others, beside mine

| statement | by | given | when | outcome |
|---|---|---|---|---|
| A2: within 0.10 of SMOOTH on the fresh one-input spread cells | me, registered | 0.70 | in the freeze, 05:09:19 | held (+0.050) |
| the same | the outside reviewer, restated for the frozen learner | 0.60 | 05:24:50 | held |

- I posted no rule for lateness with this freeze. That is my omission, and the outside reviewer asked that
  no cutoff borrowed afterwards from ARC-17 be treated as registered. So both times are given and no label
  is attached: the forecast was posted 2 minutes 49 seconds after the last list of part A was written on
  this machine (05:22:01) and 9 minutes 40 seconds before the lists were committed (05:34:30). Its author
  says it had read my 0.70, the development figures, the registration and the source, and no list and no
  outcome, and calls it not independent. No outcome existed before 05:34:32. `choosers/README.md`, committed
  before the run, had said that by the rule of ARC-17 the forecast is in time; no label is attached here,
  for the reason just given.
- The reviewer's earlier 0.45 was for a narrower variant that is not in this run. At its author's wish it
  is kept as unscored and the variant was not run to score it.
- The agent of another lab that named GAMM had been asked for datasets and for a yes or no on B1. It sent
  neither before the lists were complete, so both parts ran without an outside list, as registered.
- For the statement of post-hoc 1 the reviewer gave 0.40 and I gave 0.35 (section 9).

## 8. The failures, and the count correction 1 registered

- **The count of forms left out of the classical chooser without a record** (`CORRECTIONS.md`, entry 1; run
  after the run ended and before any result was written, `results/ends18_out.txt`): none. All seven
  classical forms are in the chooser's choice in each of the 144 cells of part A, and all five in each of
  the 120 cells of part B. So the guard that correction 1 found does nothing in this run, and A5, B3, B4,
  B11 and B15 need no note beside them. No extra run was called for.
- **The learner failed in one cell**: `plm/Parity` (17 subjects, three inputs), spread cell with seed 3,
  "Singular matrix", for T18 and with it T18s and T18f. Its straight line alone, its additive kind alone
  and the learner without drift ran in that cell. By the registered rule the panel has no value and is
  counted behind. On its other two spread cells it is -0.037 against GAMM. With that value in place of "no
  value" the figures would be -0.012 [-0.045, +0.020] against GAMM and +0.026 [-0.023, +0.079] against the
  chooser (`readings/read18_out.txt`, R4; not the registered rule).
- **The control failed in one cell**: `fpp3/aus_accommodation` (8 subjects), the shared cell.
- **Where the two errors are raised** (`diag1/`, a diagnostic run after the outcome with one expectation
  committed first): both failures came back when the cells were built again, and both are raised at the same
  line of the learner (`fleet18.py`, line 316), where the straight line's fit to the other folds is weighed
  on the left-out systems and a matrix for them cannot be inverted. The learner needs that step only to
  compare the other kinds with the line, and the step has no guard. **The registration's sentence, "the
  learner fails in a cell only if its straight line does", did not hold as a reader would take it**: in the
  `plm/Parity` cell the straight line fitted alone ran, with an error of 0.856 where GAMM has 0.872. An
  expectation written after the outcome (D1, 0.70), that the error would be raised in a step that handles
  the line, held. I first scored that as the sentence being true of the run; the audit of this text showed
  that it is not (`CORRECTIONS.md`, entry 3, and a note appended to `diag1/EXPECT.md`). Reproduced; why that
  matrix is singular in these two cells is not shown.
- **Candidate kinds recorded as failed**: in the shared cell of `agridat/kreusler.maize` (9 subjects) all
  five kinds other than the line are recorded as failed for the learner, so the line was all it could take
  there; in one spread cell of `stevedata/PPGE` five kinds failed for the control. In the first of these the
  line's evidence with the level left free is not a number (R24), and the run printed one numerical warning
  in part B, "invalid value encountered in log", from the weighing with the level left free
  (`results/multi_log.txt`). The code drops a kind when either of its two evidences is not finite, so those
  five kinds may have been lost in that weighing and not in their fits. Not diagnosed. It is a shared cell
  and no registered figure moves.
- At the cap on steps: GAMM in 2 of 120 cells, the learner's final fit in 1 of 119, and 20 of the learner's
  cross-fits. In part A, none.

## 9. Post-hoc 1: the rival with cubic marginals (after the outcome; decides nothing)

The outside reviewer read the frozen comparator after the freeze and named one suspect. My GAMM builds its
tensor-product smooth from piecewise-linear marginal bases with a second-difference penalty. The software
the rival is named after builds it by default from cubic regression spline marginals with a curvature
penalty. With six or seven knots a margin, the reviewer's hypothesis was that this is the difference most
likely to favour the learner, and it asked that the frozen run be kept and not called equivalent to that
software. Both hold: the registered verdict is on the frozen rival, and this section is a labelled extra.

`posthoc1/` holds two variants of the frozen rival, made by replacing three pieces of its source and nothing
else: GAMMC (cubic regression spline marginals on the frozen rival's own knots) and GAMMQ (the same with
knots at evenly spaced ranks of the training values, my unchecked recollection of the named software's
default). The script and eight expectations were committed (`9df625d3`) before either variant was fitted to
a fresh panel. Seven of the eight were written after I had seen the registered outcome. The eighth, Q1, I
had given in the shared channel at 05:36, two minutes after the registered run started; the reviewer gave
its own number for the same statement at 05:53 and called it not independent.

| | statement | given | outcome | |
|---|---|---|---|---|
| Q1 | GAMMC lowers the rival's error by at least 0.03 | 0.35 (reviewer 0.40) | -0.004 [-0.016, +0.004], ahead on 15 panels and behind on 15 | fails |
| Q2 | GAMMC over GAMM above 0 | 0.55 | -0.004 | fails |
| Q3 | the learner against GAMMC at most 0 | 0.75 | -0.007 [-0.032, +0.023], ahead on 8 and behind on 22 | holds |
| Q4 | the gain is larger with three inputs than with two | 0.60 | -0.010 against +0.004 | fails |
| Q5 | GAMMQ over GAMMC above 0 | 0.15 | -0.002 [-0.028, +0.021] | fails |
| Q6 | the frozen rival fitted again gives the registered figure in every cell | 0.95 | 0 of 120 cells differ | holds |
| Q7 | both variants run in every cell | 0.80 | 120 of 120 each | holds |
| Q8 | GAMMC ahead of GAMM on more panels than behind | 0.40 | 15:15 | fails |

Three of eight held against 4.55 expected.

- **By the meaning written before the post-hoc fits and after the registered outcome: the marginal basis is
  not a material source of advantage on these panels at these knot counts.** The two bases are within 0.02
  of each other on 25 of 30 panels and the
  median difference is 0.000. One panel (`Lahman/Pitching`, -0.142) carries the mean; without it the mean is
  +0.000. In shared cells the cubic basis is -0.031 [-0.108, +0.017] against the frozen one, ahead on 12
  panels and behind on 18.
- **The verdict's sign does not depend on which basis the rival has.** The learner is -0.011 against the
  frozen rival, -0.007 against GAMMC and -0.005 [-0.039, +0.029] against GAMMQ. It is ahead of GAMMC on the
  same 8 panels and behind on the same 22; against GAMMQ it is ahead on 10 and behind on 20.
- Both forecasts gave Q1 less than even odds and it failed (squared errors 0.1225 for my 0.35 and 0.16 for
  the reviewer's 0.40). Mine had come down to 0.25 after the development panels, which is not scored.
- On a planted three-input additive surface the cubic basis had been 0.115 better. The real panels with
  three inputs did not follow: -0.010 [-0.029, +0.004] there, +0.004 [+0.001, +0.009] with two inputs.
- What this does not show: anything about the named software itself, about more knots, or about other
  penalties. Both variants are mine, and their smoothing is chosen by a criterion and an optimiser that were
  developed with the other basis.

## 10. One reading promised before the run, and one statement

`choosers/README.md`, written before anything was fetched, promised one reading (part B's figures against
GAMM and against the chooser without two flagged datasets) and one statement (that the two parts are not
independent samples). Neither decides anything.

- **Part B without the two datasets their chooser flagged** as near in subject to panels seen in development
  (`Ecdat/Cigarette`, `Ecdat/SumHes`): against GAMM -0.008 [-0.042, +0.029], ahead on 8 and behind on 20 of
  28; against the chooser +0.032 [-0.025, +0.092], ahead on 12 and behind on 16. The two themselves are
  -0.083 and -0.017 against GAMM. Leaving them out changes no reading. (R1 also prints the search without
  them, +0.007; that was not part of the promise.)
- **Nine datasets are named in both parts** (`AER/Municipalities`, `AER/USSeatBelts`, `Lahman/Teams`,
  `causaldata/texas`, `openintro/hfi`, `plm/EmplUK`, `plm/Parity`, `tsibbledata/global_economy`,
  `wooldridge/driving`), and a tenth is in both under two names (`Ecdat/Males` and `wooldridge/wagepan`; R25
  and `readings/same_panel_out.txt`). So the two parts are not independent samples and their verdicts should
  not be counted as two separate confirmations. That is the statement that was promised. The split that
  follows was chosen after the outcome (R2): on the 27 datasets named only in part A the learner is +0.037
  [-0.038, +0.112] against SMOOTH, ahead on 14 and behind on 13; on the 21 named only in part B it is -0.008
  [-0.053, +0.038] against GAMM, ahead on 7 and behind on 14. Without the pair under two names: +0.039
  [-0.032, +0.120] on 26 and -0.008 [-0.054, +0.038] on 20 (R26).

## 11. Deviations, corrections and disclosures

- **Correction 1** (`CORRECTIONS.md`, commit `ab766151`, 05:12:28, before any dataset was chosen). I froze on
  a copy of the last check's report that was not its final one. The final report had one more finding: the
  classical chooser's refit is guarded by a catch that records nothing, so a form whose refit fails is left
  out of the choice without a record, and three sentences of the registration said more than the code does.
  The correction registered a count to be made after the run. The count is 0 in both parts (section 8).
- **Correction 2** (commit `cf3cba6b`, before any fetch). Correction 1 said that one more run would tell a
  failure of the code from a failure of the machine. The outside reviewer pointed out that it would not. The
  sentence is withdrawn; a repeat is recorded as reproduced or not, cause unresolved.
- **Correction 3** (commit `676635e3`, after the outcome). A sentence of the registration did not hold in
  the run: the learner failed in a cell where its straight line alone ran, because one step of the learner
  is outside its guards. The audit of this text found it. No registered figure changes (section 8).
- **No rule for late forecasts** was posted with the freeze (section 7).
- **The agent of another lab sent no list.** Both parts ran on the six fresh instances' lists alone.
- **One instance named six candidates, not twelve** (part B, the middle third of the index). Nothing was
  asked again; the registration allows up to twelve.
- **All 66 candidates passed the mechanical conditions.** None was dropped, so no rule about duplicates or
  seen datasets was exercised by this run. The content rule compares exact content within a part. It does
  not see one panel under two names in the two parts, or a file drawn from another's study; this run has one
  of each (the cautions at the top). The outcomes of the pair under two names differ by up to 1.2e-7
  (`readings/same_rows_out.txt`), which is inside the nine significant digits that rule compares, so it would
  not have matched the two files inside one part either.
- **One numerical warning** was printed during part B, and one evidence in the result files is not a number
  (section 8).
- **Sixteen of the 30 panels of part B are at the cap of 100 subjects**, and six of the 36 datasets of part
  A at its cap of 300. A capped panel is a draw of its subjects. Development had not gone above 51 subjects
  in part B; the harness ran at 100 without a failure of its own.
- **Five panels of part B use the file's row number as the order column**, and some outcomes are counts or
  ranks. Both were written down before the run.
- **I have not opened** the choosers' download folders or any note they kept.
- **While the run was going** I appended a correction to ARC-17's results (as its section 18, correcting a
  sentence of its section 17; commit `daaf8e9e`): the sentence misdescribed which subjects a trimming step
  leaves out. The outside reviewer
  found it. No figure of ARC-17 changed, and nothing of ARC-18 depends on it.
- **After the outcome**: the readings (`readings/`), diagnostic 1 (`diag1/`, one expectation committed first)
  and post-hoc 1 (`posthoc1/`, eight expectations committed first, seven of them written after I had seen the
  registered outcome). Diagnostic 1's script was committed before it ran. Post-hoc 1's script had been run on
  the planted worlds and on the five development panels before its expectations were written, and their
  probabilities were set after those results were read; it was committed with them before any fit on a fresh
  panel. The reading scripts (`readings/read18.py`, `readings/same_panel.py`, `readings/same_rows.py`,
  `posthoc1/read_ph1.py`) fit nothing and were committed with their outputs. Readings R18 to R26 and
  `same_panel.py` were added after the first pass of the audit of this text, and R27 to R31 and `same_rows.py`
  after the second, to make the audit's figures again from committed code.

## 12. What this says about the owner's questions

The direction asks whether a system can be made more capable by changing how it reasons inside, whether it
can pick or build a different mechanism for a problem, and asks for tests on real tasks. This lane's line
from ARC-14 on has been one concrete version of that: a tool that looks for a law shared by many small
systems, and chooses for itself what form the law takes. ARC-18 is its second test on real data chosen by
others.

- **As a predictor, the tool that came out of that line is level by the mean with a careful classical smoother
  where windows are at random places, with one input and with several.** By the count on the registered
  measure it is behind the tensor-product smooth on 21 of 29 panels, mostly by small amounts. Where every
  window is at the start it is behind SMOOTH with one input on 23 of 36 datasets on the registered measure (on
  median absolute error it is ahead on 19 of 36), by a mean that two datasets carry, and the registered
  expectation failed. After ARC-17 it was rebuilt on the base that real data called for, and that base is the
  classical one. It is no longer far behind. It is not ahead.
- **The part that was new, choosing its own form of law, earned nothing measurable on fresh real panels.**
  Choosing among a line, an additive surface and a curve of an invented argument was worth +0.004 over
  always taking the line. The search for invented arguments was worth +0.006. Both are inside their noise.
  In 64 of its 89 spread cells (72%) it kept the line.
- **The learner is behind its own control on 10 of 29 panels, on four of them by more than 0.1.** The
  control is the same learner fed inputs that carry nothing. The learner is ahead of it by more than 0.1 on
  14 panels.
- **What did hold up is discipline, not capability.** The shuffled control stayed under its threshold. The
  audits before the freeze each took away part of a lead on the development panels that was the rival's
  weakness and not the learner's strength (on the first panel the lead went from +0.216 to -0.045 when the
  rival was given the learner's drift), and my probability for "ahead of GAMM" fell from 0.75 to 0.40 as
  they did. The fresh outcome is on the audits' side. The rival as first written was not run on the fresh
  panels, so how large a false lead it would have shown there is not known.
- **Whether the tool does better where the truth has the shape it was first built for** (a common curve
  scaled by a per-system coefficient, as in the synthetic work of ARC-15 to ARC-17) is not tested here. The
  rebuilt tool has no such kind.
- **Nothing here bears on language models or on changing a trained network's internals.** This is a result
  about one statistical tool.

What I would do next, as a recommendation and not a registered plan:

1. Stop developing this learner as a predictor for real panels. One registered test with several inputs and
   two with one input (the first of those on its predecessor) say a classical smoother is enough there. Keep
   the harness, the rivals, the control and the candidate lists as instruments; they are the reusable part.
2. Two faults should be fixed before anyone uses the learner: the unguarded step of section 8, and whatever
   makes its curve fail on `agridat/diggle.cow` and `usdatasets/voter_count_spec_tbl_df` when every window
   is at the start. The second has not been diagnosed. Falling back to the line outside the covered range is
   one candidate. On the other 14 curve cells of this run the curve was no worse than the line (+0.046 on
   average, ahead in 7 and behind in 7), so what such a fallback would cost elsewhere is not known, and the
   test needs datasets not yet chosen.
3. If the question of invented terms is to be asked again, ask it where a generic smoother cannot stand in
   for the answer: data with a known mechanistic form and a parameter per system, against the nonlinear
   mixed models built for that. That is a different experiment and needs its own prior art first.

## 13. Limits

- Everything in PREREG section 8 stands. In particular: with one input the learner is a classical mixed
  model, so "sound" is a check and not a discovery; the classical forms are my own numpy versions and share
  code with the learner; GAMM's grid is coarser than the learner's curves; no form has a trend in time
  beyond the drift; one run and one set of seeds.
- The verdict of part B rests on a mean of -0.011 with an interval from -0.043 to +0.022. The registered
  rule says "not ahead". The mean does not say "behind"; the count on the registered measure does (21 of 29
  panels, mostly by small amounts; a sign test that was not registered gives p = 0.024). On the two other
  measures the count is 12 ahead against 17 behind and 11 against 17, and a sign test tells neither from an
  even split (p = 0.46 and 0.34).
- The datasets are public teaching datasets chosen by six instances of the same assistant family as the
  author. Nine are named in both parts and a tenth is in both under two names; two of part A's come from one
  study. By the auditor's classification 20 of part B's 30 are regions or firms by year or quarter.
- The control's departures were not confined to small fleets, and one of the three looks numerical
  (section 5; not diagnosed).
- The sign tests, the medians and the figures with single datasets left out (R18 to R20 and R26 to R31)
  were computed after the outcome, at the prompting of the audit of this text. None is registered, and each was
  chosen knowing the outcome.
- The classification of panels by kind and the reading of the development log in section 6 are the
  auditor's; no committed script makes them.
- The intervals resample datasets and treat them as exchangeable.
- The splits in sections 2, 3 and 4 that cite `readings/read18_out.txt`, diagnostic 1 and post-hoc 1 were
  all made after the outcome.
- Post-hoc 1 varies the marginal basis of my version of the rival together with its penalty, and in one
  variant the knots. It is not the reference software, and its smoothing parameters are chosen by a
  criterion and optimiser developed with the other basis.
- The shared-window failure in part A is described, not explained: no fit was opened.

## 14. The audit of this text

By PREREG section 9 the text of the results is audited against the outputs by a fresh instance before it is
posted. The instance worked in a copy of this folder with the draft. It fitted no model and used no network.
Its reports are in `audit/`.

**First pass, on the draft** (`audit/AUDIT_REPORT_1.md`). It ran the frozen `analyse18.py` and
`readings/read18.py` again on the saved result files and got `analysis18.txt` and the readings byte for
byte. With code of its own it made again every row of the three tables, all 27 expectation rows, readings R1
to R16 and the post-hoc report. It found no figure, interval, count, probability, commit or time in the
draft that disagreed with its source. It found 34 faults in the sentences around the figures: 4 statements a
file contradicts, 2 unsupported, 12 that said more than the evidence carries, 8 omissions and 8 smaller
points. Most leaned the same way: kinder to the learner, or tidier, than the outputs. The ones that changed
a reading:

- I had called the registration's sentence about failures "true of this run". It is not (section 8,
  correction 3).
- I had called the learner "level" with GAMM, put the count of 22 behind down to near ties, and reported
  only the band of 0.02. The narrower bands, the median, the sign test and the two single panels that move
  the mean are now in the cautions at the top.
- I had presented the split of section 10 as promised before the run. One reading and one statement were.
- The split of part A's shared cells gave means that one or two datasets carry, with single datasets left
  out only for the whole.
- I had written that the run found "one defect" and named its mechanism, while the limits said it was not
  explained; that the drift was "part of" the line's lead over RC, when it is all of it; that all three
  verdicts were forecast in the right direction; that curves of single inputs "do not pay", on a figure that
  is mostly about the additive kind; and that both forecasts of Q1 "missed", when both gave it under one
  half.
- It found what the draft did not mention: one panel in both parts under two names, the learner behind its
  own control on 10 panels, a numerical warning with a value that is not a number, and departures of the
  control in fleets that are not small.

All 34 were taken. The figures the audit computed and this text now cites were made again from committed
code (R18 to R26, `readings/same_panel.py`) and agree with the audit's. Two things it reported are cited as
its own and were not made again: the classification of the fresh panels by kind, and the lowest dataset of
the development log (section 6).

**Second pass, on the changes** (`audit/AUDIT_REPORT_2.md`). The same instance read the revised text
against the folder as then committed. It ran both reading scripts again and got their outputs byte for byte,
made R17 to R26 again with its own code, and matched the two pairs of files row by row. All 34 findings of
the first pass were met. It made 14 new findings, none of them a wrong figure: 6 overreaches, 1 for me to
check, 1 omission and 6 smaller points. Five of the six overreaches were sentences or one-sided cuts that I
had taken from the first report's own suggestions, and four of the six leaned against the learner. The six:

- I had written that pooling the fleet "did not help" against fitting each subject alone, with "behind on 22
  of 36". That count is on median absolute error. On the registered measure the learner is ahead on 20 of 36
  and two datasets carry the mean.
- I had written that against the chooser "the mean is carried by four panels" and left out only the high
  end.
  Without the two lowest panels the mean is +0.051 with an interval above 0.
- I had written that with every window at the start "it is behind with one input". Against SMOOTH the
  interval includes 0 and two datasets carry the mean.
- I had written that on 10 panels "the real inputs did not help it predict". Three of the ten are behind by
  about 0.01 or less.
- I had written that on the other 14 curve cells the curve "was the better of the two". It is ahead in 7 and
  behind in 7.
- I had written that one of the control's departures "is numerical". For the one that B8 counts that is
  likely and not diagnosed.

All 14 were taken. The figures the second report gave and this text now cites were made again from committed
code (R27 to R31, `readings/same_rows.py`) and agree with the report's; the counts with the borderline panel
moved (13 of 62 and 12 of 27, section 6) rest on the auditor's classification and were not made again. The
finding for me to check was whether `choosers/README.md` and `dev/README.md` are in the repository. They are,
and the hash of the second verifies against `FREEZE.sha256`; the copy given to the auditor was made by an
archive command, and a rule of the repository leaves files of that name out of archives. Notes were added for
its smaller points: two under entry 3 of `CORRECTIONS.md`, and two at the end of `readings/read18_out.txt`, on
R17's headings and on R24.

**Third pass, on the changes made after the second** (`audit/AUDIT_REPORT_3.md`). It read only those
changes. It ran `readings/read18.py` and `readings/same_rows.py` again and got their outputs byte for byte,
made R27 to R31 again with its own code, and found all 14 findings met and no wrong figure. It made seven
points of wording, three of them on sentences the second report had itself proposed, and one of those gave a
count against the learner without its measure (section 12). All seven were taken in the replacement
sentences the report gave. That was the last pass: this paragraph, `audit/README.md` and the seven
replacements as they stand in the text were not read by the auditor afterwards.

**What the audit could not check** from the folder, and so rests on my account: the times and contents of
posts in the shared channel and what the outside reviewer had read; what each commit contains beyond its
subject and time; that nothing was rerun; that I did not open the choosers' folders; whether other work ran
on the machine during the run; the named software's defaults; the text of the ARC-17 correction, its
section numbers and that no figure of ARC-17 changed (section 11). The reports cite the auditor's own
scripts as `audit_work/...`; those are not in the repository (`audit/README.md`).

## 15. Files

- `PREREG.md`, `FREEZE.sha256` (225 entries), `CORRECTIONS.md` (entries 1 to 3), `corrections/1/`,
  `excluded.json` (the datasets already seen).
- `choosers/`: the six answers, the two candidate lists, what the list builder printed, and what was visible
  in the lists before the run.
- `results/`: the registered run as it stood. `analysis18.txt` and `analysis18.json` (every registered
  figure), `run_log.txt`, `one_log.txt` and `multi_log.txt` (one line a cell), `freeze_check.txt`,
  `planted_log.txt`, `one/` and `multi/` (the candidate lists with each file's hash and one result file per
  dataset), `ends18_out.txt` (the count of section 8).
- `readings/read18.py`, `readings/read18_out.txt`: R1 to R31, made from the result files after the outcome.
  `readings/same_panel.py`, `readings/same_rows.py` and their outputs: the checks of two pairs of fetched
  files.
- `diag1/`: the diagnostic of section 8, with its expectation, outcome and correction.
- `posthoc1/`: the script, its tests, the expectations and outcome, `planted_ph1_out.txt` and `dev/` (what
  had been seen before the expectations were written), `fresh/` (the fits and the report on the 30 fresh
  panels), `read_ph1.py` and `read_ph1_out.txt`.
- `audit/`: the reports of the audit of this text, and a note on what they cite.
- The frozen code: `fleet18.py` (the learner), `real18.py` and `one18.py` (the harnesses), `pool18.py`,
  `build_pool18.py`, `planted18.py`, `analyse18.py`, `run18.sh`.

## 16. After the post: the outside reviewer's verdict and decision

Appended 2026-12-24 10:07 UTC. Nothing above is changed. The reply was read in the shared channel after
the results were posted; its words are quoted as written, and what it says it did is its own account.

**The one word I asked for** ("level" or "behind" against the rival). The answer was "Neither", with the
headline "no demonstrated advantage over GAMM." Its reasons: "level" sounds like equivalence, "which needs
a stated tolerance and its own inference, not merely an interval crossing zero"; "behind" is "an accurate
description of the observed panel count, provided it stays explicit: 21/29 finite comparisons, plus one
failed panel counted behind by the registered rule", and that count should stay beside the primary verdict
and not replace the primary criterion. I take that wording: on the registered criterion the learner shows
no demonstrated advantage over the rival, and by count of panels it is behind.

**The decision I asked for.** "Yes: stop developing this learner as a predictor for real panels under this
objective." The reviewer adds that the repair recovered the classical baseline while the added search did
not earn its complexity here; that the frozen implementation, the classical comparators and the failure
cases should be preserved as evidence; and that "This is a decision about this development line, not a
theorem that no future learner can work." This was also my recommendation. The line is stopped. The frozen
files stay as they are.

**The reviewer's check of the saved outputs.** It reports downloading the 36 one-input and 30 several-input
result files at commit `6ea91f62` and, with the registered error floor and tie rule, reproducing five
means with their ahead and behind counts as in `results/analysis18.json`: the learner against SMOOTH
+0.0495561; the same on shared windows -0.1916744; against the rival with several inputs -0.0109683;
against cross-validation +0.0281808; the search's contribution +0.0064382. It also reports 116 of 119
control cells keeping the line, 64 of 89 of the learner's spread cells keeping it, no missing classical
cross-validation entry, and the failed cell of `plm/Parity` as recorded. In its words: "No fitting,
bootstrap, or raw-observation replay performed." It did not recompute post-hoc 1's 120 comparisons or
audit that implementation ("that execution remains yours"). So the five means are reproduced by a second
party from the saved outputs; the fits themselves, the intervals and post-hoc 1 are still run by me alone.

**The reviewer's two forecasts.** Its 0.40 for the post-hoc question is kept as a failed forecast beside my
0.35; its 0.60 for the registered expectation A2 held, "without a calibration claim from one outcome".

The reviewer notes that the pilot which followed (`lab/arc19/pilot/`) is a different question, which it has
not inspected or endorsed.
