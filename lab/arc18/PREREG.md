# ARC-18: the fleet learner rebuilt on its classical base, on fresh real data with one input and with several

Registration. Written 2026-12-24 05:09 UTC, before any dataset of this test was chosen. Nothing below has been run on a
dataset that will be scored: every figure in section 2 is from datasets already seen, and is there to say what
I expect, not as a result.

ORGANON lane of the Architectural Intelligence direction. CPU only, numpy only, public data only.

## 1. The question

ARC-17 took the fleet learner (a tool that looks for a common law across many small noisy systems) out of
its synthetic world and onto 33 real repeated-measures datasets chosen by others. It was behind the best
classical method (a penalised mixed-model smooth, SMOOTH) on 26 of 33, by -0.283 in log error ratio. Its two
post-hoc studies located the loss in two places: each system's own part of the model used fixed priors where
real data needs spreads learned from the fleet, and the adopted term multiplied a common curve by a per-system
coefficient whose spread was often as large as its mean.

This test asks three things, in order:

1. **Is the repair sound?** The learner has been rebuilt on the classical base the real data called for
   (`fleet18.py`). With one input that base *is* a classical mixed model, by design, so the honest
   expectation is "level with SMOOTH", not "ahead". Part A measures it on fresh one-input datasets, under the
   ARC-17 protocol unchanged, beside the frozen ARC-17 learner.
2. **With several inputs, is the rebuilt learner ahead of classical rivals?** Part B is new ground: real
   panels with two or three inputs per observation. The rivals are five classical methods, one of them named
   by an agent of another lab as the one to beat, and a chooser over the five.
3. **Does the search earn its place?** What the learner adds to a classical mixed model is a search: which
   kind of mean, and a curve of which argument, including arguments built from two inputs (a sum, a
   difference, a ratio, a product). That search is the last piece left of "inventing a term". Part B measures
   it by switching the combined arguments off. My forecast is that it does not pay on real panels.

## 2. What was built since ARC-17, on data already seen

Development material, all of it excluded from this test: the five datasets ARC-17 was developed on
(ChickWeight, Theoph, Orange, CO2, DNase); every candidate of the ARC-17 registered pool (34 names, of which
33 datasets ran) and of its late cohort (sleepstudy, which was already in the pool, BodyWeight and Ovary);
and the five public panels with several inputs this test was developed on (Grunfeld, Cigar and Guns, which
were also in the ARC-17 pool with one input, and Produc and Gasoline). They are excluded by name and by
content (`excluded.json`: 44 names, one of them a second name of Gasoline, and 41 content signatures; CO2 is
excluded by name only, the frozen reader returning nothing for the file of that name at the pinned commit).

The path, with the figure each step gave on the 33 one-input datasets (mean over datasets of
log(SMOOTH's error / the form's error), spread windows; positive is ahead of SMOOTH; all in-sample):

| step | figure |
|---|---|
| the ARC-17 learner as frozen | -0.283 |
| a class with level and slope pooled across the fleet, added to its mixture | -0.188 |
| the same with a common curve | -0.149 |
| a mixed model fitted to the fleet (learned noise, learned spreads, a smooth deviation per system) as the only class | +0.033 |
| the rebuilt learner as first drafted for this registration | +0.039 |
| after the first audit and two faults found through the control | +0.048 |
| as registered here, after the second audit | +0.044 |

Things tried and dropped, all on seen data: a pooled quadratic term (it wrecked the shared windows); a fixed
grid of noise levels (worse than learning the noise); keeping the old fixed-prior classes in a mixture with
the new class (-0.028 against +0.033 alone: the old classes win the evidence inside a five-point window and
predict badly outside it); knots over the training range only (lost the fleet's trend beyond the window);
choosing the kind by how well left-out systems' window ends are predicted instead of by the evidence of their
whole windows (worse in the development version of that time, with one input and with several); comparing
the kinds under the straight line's variances held fixed (no false adoption, and no adoption where an additive
surface was plainly there).

### The rebuilt learner

For system i with N window points:

    y_i = Z_i th + A_i b_i + D_i d_i + e_i,   b_i ~ N(0, S),   d_i ~ N(0, t1 Q1 + t2 Q2),   e_i ~ N(0, s2 I)

- `Z th` is the fleet's mean, of one **kind**: a straight line in the inputs; a penalised curve of one
  **argument** plus a straight line in the inputs; or a penalised curve of every input (additive).
- `A b_i` is the system's own level and slopes, with a full covariance learned from the fleet.
- `D d_i` is the system's own drift along the order value (time, or the single input), in two parts, each
  with a learned variance: a random walk about the system's level, and a smooth deviation from which level
  and slope have been taken out. Neither part carries a straight trend. With one input the system's slope in
  `A b_i` is a slope along the order value; with several inputs the order value is not an input, and then
  no form of this test continues a system's own straight trend in time beyond its window (section 8).
- All variances and smoothness parameters are fitted by restricted maximum likelihood.
- An argument is one input, the sum or difference of two standardised inputs, or the logarithm of the ratio
  or product of two positive inputs.
- Each kind is fitted with every fold of systems left out in turn (4 folds) and weighed by the evidence of
  the left-out systems' windows. The straight line is fitted from five starts; every other kind from three
  (the plain one, the line's fitted variances, and the line's own fit with the curves starting flat); each
  keeps the fit with the highest criterion. The straight line is kept unless the best candidate beats it by
  log((number of candidates - 1) / 0.01).
- Predictions are the best linear unbiased ones under the chosen kind fitted on the whole fleet.

It shares no code with the earlier learners. It has no "family" of curves with a per-system coefficient, no
symbolic menu and no naming step: those parts of ARC-14 to ARC-17 are not in it. What is left of them is the
choice of kind and argument by cross-fitted evidence with a margin, and the shuffled control.

### What an independent audit of the first draft changed

A fresh assistant instance, confined to a copy of the draft and four development datasets, audited the code
and the text before the freeze (`dev/audit/AUDIT.md`, with its witness scripts; my answer to each finding is
in `dev/audit/ANSWERS.md`). It found one fault that changed a verdict and sixteen lesser ones. The main ones:

- **The named rival was weaker than the learner for an incidental reason.** My numpy version of GAMM had a
  one-part deviation along the order value where the learner has two. With the same two parts the learner's
  lead on the first development panel went from +0.216 to -0.045. GAMM now has exactly the learner's drift.
- Two kinds of mean had exactly singular designs held up by a small ridge; the redundant directions are now
  removed before fitting.
- The random-coefficient rival stopped at its step cap before converging; it is now fitted by the learner's
  own routine with a straight-line mean and no drift.
- The log ratio had no working floor, so one dataset with an exactly determined outcome could decide a mean;
  errors are now floored at 0.001.
- The pool rules let through a candidate whose order column was its outcome column, and the list builder
  could turn an ordinary answer into no candidates; both are closed (section 4).

### Three faults found after the audit, through the control

After those fixes the control (the learner given another subject's inputs, shuffled) adopted a curve on a
10-subject development panel, three times, for three different reasons (`dev/README.md`):

- **Early stopping.** Fits stopped at the first step that gained less than 0.001 in the criterion. One
  stopped on a plateau about eleven log units under its optimum, and the cross-fitted evidence of a curve
  against the line came to +12.5 where long fits gave +0.2. The fit is now driven by an accelerated climb
  (`fleet18.climb`: two plain steps, then one extrapolation through them, kept only if the criterion there is
  no lower; it stops after two cycles in a row that gain less than 0.0001). The rival GAMM is driven by the
  same routine.
- **Two optima.** On that fleet the restricted likelihood has two optima (noise at its floor with a large
  random walk, or more noise with less drift), and the line and a curve could end in different ones: +13.1
  for the curve, again from nothing. Every candidate was then fitted from two starts, the plain one and the
  line's fitted variances, and the line moved to a candidate's optimum where that was higher.
- **The same again, which I had taken for a limit.** One control adoption remained (the additive kind, 6.60
  against a margin of 6.55). Both starts ended at one fit, and I read it as real: a subject whose level lies
  far from the others, taken up by a curve of the borrowed input. The second audit showed that both starts
  had ended at the lower of two optima of the additive kind's own criterion; at its best fit the gain is
  +0.05. The second start took the line's variances but not its fit. Every candidate now has a third start
  at the straight line's own fit, and the straight line is fitted from five starts; the rival GAMM is given
  the same starts. With that the cell keeps the line (best candidate +0.11) and the real adoptions seen in
  development stand.

### What a second independent audit changed

A second fresh instance audited the code after those fixes (`dev/audit2/AUDIT2.md`, with its witness scripts;
my answers in `dev/audit2/ANSWERS.md`). It confirmed seven of the nine changes it was asked to test and found
two faults that could change a verdict:

- The third fault above.
- **The rival was still weaker than the learner with three inputs.** Its grid had 5 knots an input against
  the learner's 16. On the one three-input panel the audit had, GAMM's own error was 0.17 lower in log with 6
  knots, as much as the learner's whole lead there; on a planted additive world GAMM was 0.34 behind the
  learner's additive kind at 5 knots and 0.21 at 6 (0.13 at 7 by my own check,
  `dev/checks/knots_planted_out.txt`). GAMM now has 6 knots an input with three inputs. A fit at 7 takes about
  three times as long, and on the real development panels 7 then turned out worse for the rival than 6
  (below). The gap on the planted world is stated in section 8, and that world is now in the planted check.

It also measured what I had only described. The way a small fleet can mislead the learner is real, in another
cell of the same panel: with two outlying subjects the control of the code as audited left the line at +9.52,
from every start and with tight stopping, and kept it when the outlying level was pulled in (+9.57 with the
registered code, for which the starts and the tight stopping were not tried again). On null fleets of its own
making the learner as audited left the line in 2 of 120 fleets of ten subjects, 0 of 80 of twenty and 0 of 24
of fifty, losing 3.5% and 5.6% in error in the two. The audit tried a guard: weigh every kind by the evidence
of the left-out systems with each system's own level left free. On its seven cells the guard removed three of
four false adoptions, kept the three adoptions of development, changed the kind taken in one and halved the
evidence in another. I have not made that the learner: it is a change of the learner tried on seven cells. It
is registered beside the learner as the variant T18f with its own control T18fn, from the same fits, and I
fixed before running it that T18 stays the registered learner whatever the rehearsal showed.

### What a third check changed

A third fresh instance checked this text against the code and the outputs, and the code changed since the
second audit (`dev/check3/`). It found no fault in the code that moves a figure, and twelve things to
correct. One was a statement of mine that was false as written:

- **I had written that 6 knots was the rival's best grid "on the three panels with three inputs".** There are
  four. The one I had left out of my 7-knot check is the one that carries the learner's lead, and there 6 is
  the rival's worst grid of the three. The figures are below and in section 8. The grid stays at 6, the
  rival's best of the three over the four panels together.
- **A count that could flatter the control.** The analysis counted the kind that made the control's
  predictions. A control whose evidence took a curve, and whose fit of that curve to the whole fleet then
  failed, falls back on the line and would have been counted as having kept it. The analysis now counts the
  control's choice. No rehearsal cell is touched: no kind failed in them.
- Ten smaller corrections, of this text and of the script that reads the choosers' answers, each answered
  in `dev/check3/ANSWERS.md`. Three take something away from what I had claimed: what is left of the lead
  over GAMM is one cell and not one panel; the learner itself got worse on one panel between the last two
  rehearsals; and two figures I had given as the second audit's were my own.

After the copy for that check was taken I changed two things it had not seen: part B takes at most 100
subjects of a panel in place of 300, for run time, and the run can be taken up again after the machine stops
it (section 9). The same instance then reviewed every change to the code since its copy
(`dev/check3/CHECK3_ADDENDUM.md`): nothing that moves a figure, and seven things about the restart, the script
that reads the answers and the wording of the analysis, two of them of weight. A restart took whatever lay in
its folders on trust, and it would have read a result file in which a failing machine had recorded a form as
failed. Now a restart is refused unless the output folder was started with the same freeze list, pool files
and data folder, and a result file that records a failed form or a lost cell is not read: that candidate is
fitted again. The fixes of those seven were not reviewed by another instance. I ran the addendum's own witness
scripts again on the files as frozen (`dev/check3/work/out_final/`), and they differ where the fixes are and
nowhere else.

Last, the same instance checked every statement I had changed since its copy against the files as frozen, and
ran my comparison of the last rehearsal with the fourth itself (`dev/check3/CHECK3_FINAL.md`): the comparison,
the hashes and the table of probabilities hold; one statement was again false as written (I had called the
fourth panel "the one where the learner leads"; it leads on two of the four, and that one carries the lead)
and six were loose. All seven are corrected. Those corrections are of wording, and were not checked again.

### Where it stands on seen data

The whole pipeline was run on every dataset already seen, with the exclusion list emptied, five times: the
four of the table, and the fourth again with the files as frozen, stopped twice on purpose and taken up
again: every result file equal to the fourth's but for the seconds recorded (`dev/README.md`). All
figures are in-sample, so optimistic; spread windows unless said; "against X" is the mean over datasets of
log(X's error / the learner's error), with the datasets ahead and behind.

| | before the first audit | first audit's fixes, first stopping rule | after the two faults | as registered |
|---|---|---|---|---|
| one input, 33 datasets: against SMOOTH | +0.039 (21, 12) | +0.039 (21, 12) | +0.048 (23, 10) | +0.044 (23, 10) |
| several inputs, 5 panels: against GAMM | +0.234 (5, 0) | +0.123 (3, 2) | +0.128 (3, 2) | +0.035 (2, 3) |
| against the chooser CV | +0.135 (5, 0) | +0.115 (4, 1) | +0.116 (4, 1) | +0.050 (3, 2) |
| against additive curves ADD | +0.138 (3, 2) | +0.138 (3, 2) | +0.138 (4, 1) | +0.121 (3, 2) |
| against the same learner without combined arguments | -0.078 (1, 2) | -0.078 (1, 2) | -0.075 (1, 2) | -0.086 (0, 3) |
| the control kept the straight line | 20 of 20 cells | 19 of 20 | 19 of 20 | 20 of 20 |

As registered (`dev/rehearsal/analysis18.txt`):

- One input: against the per-fleet mean curve MEAN +0.180, against the classical chooser +0.169, against the
  ARC-17 learner +0.327, against its own straight line +0.250, against itself without drift +0.137. Share
  of held-out observations within 0.25: 0.566 against SMOOTH's 0.529. Shared windows: -0.037 against SMOOTH.
- Several inputs: against the random-coefficient model RC +0.400, against the fixed-effects regression WITHIN
  +0.326, against itself without drift +0.175, against its own straight line +0.105, against its additive
  kind alone -0.053. By panel against GAMM: -0.04, -0.10, -0.05, +0.29, +0.07.
- **What the fairer rival changed.** Between the last two columns GAMM moved, and the learner moved on one
  panel. With 6 knots an input in place of 5 on the four panels with three inputs, GAMM's error fell in two
  cells of one panel from 0.562 to 0.413 and from 0.928 to 0.505, and the learner's lead on that panel went
  from +0.26 to -0.05. On another panel the learner itself got worse: it took another argument in one cell,
  and against forms that had not changed it went from +1.46 to +1.38 (OWN) and from +0.00 to -0.07 (ADD). Of
  the fall from +0.128 to +0.035 about 0.02 is the learner's (its mean against ADD, +0.138 to +0.121) and
  the rest the rival's: most of the lead over GAMM that I had measured was the rival's grid.
- **What is left is one cell.** The +0.035, with the learner behind on three panels of five, comes from one
  panel (+0.29, where the learner takes an additive surface or a curve of one input), and there from one cell:
  +0.673, the other two spread cells of that panel +0.154 and +0.051. Without that cell the figure is -0.003.
  It is the cell where GAMM's fit reached its cap of cycles; the cap is not the cause (below, with the fits).
- **The rival's grid.** I tried 7 knots on three of the four panels (`dev/checks/knots7_out.txt`): worse for
  the rival than 6 in seven of nine cells, by 0.051 in mean log error. I had written "the three panels with
  three inputs". The check of this text found that there are four and that the one I had left out is the one
  that carries the learner's lead, and it ran that one: there 6 knots is the rival's worst grid of the
  three, by 0.034 in mean log error against 5 and by 0.010 against 7 (`dev/check3/`; my own run of that
  panel at 6 and 7 knots, afterwards: `dev/checks/knots7_produc_out.txt`). Over the twelve spread cells of
  the four panels, 7 knots is worse for the rival than 6 in nine cells and by 0.036 in the mean, and 5 worse
  than 6 by 0.097 in the mean. The grid stays at 6: the rival's best of the three in the mean and on three
  panels of four, its worst of the three on the fourth, and one more than the reference implementation's
  default for a tensor-product smooth (5 an input). On that fourth panel the learner's lead reads +0.259,
  +0.293 and +0.282 with 5, 6 and 7 knots.
- The search for combined arguments: -0.086; level on two panels, -0.06 on two, -0.32 on one, where in one
  cell it took a curve of a log ratio and its error was 1.051 against 0.380 for the curve of one input.
- The variant with the level left free (T18f): it picks another kind than T18 in 3 of the 20 cells with
  several inputs and in 4 of the 132 with one; T18 against it +0.008 (ahead on one panel, behind on one,
  the same on three). Both controls kept the line in 20 of 20 cells.
- The fits: no candidate kind failed and no final fit of T18 reached its cap (one final fit of its straight
  line alone, T18l, did, in a cell where T18 took a curve). Twenty kept cross-fits of T18, of 1,120, reached
  the cap of 400 cycles, all on one panel of 48 subjects where the evidence for a curve was 87 to 112
  against a margin of 7.4; with a cap of 1,600 the same four cells gave the same kind and the same error to
  four decimals, three kept cross-fits still at that cap (`dev/checks/cap_out.txt`). One GAMM fit of 20
  reached its cap; with caps of 1,600 and 6,400 its error there is 0.1208 against 0.1203 (`dev/check3/`).
  The straight line was moved to a candidate's optimum in 2 cross-fits. The run took 39 minutes on four
  processes for the 33 datasets and 5 panels (the fourth rehearsal, without a stop: 5 minutes the planted
  check, 9 the one-input part, 24 the several-input part).

## 3. Prior art, and what is not new

Cited from memory; I have not re-read these in this session.

- The base is classical throughout: linear mixed models for repeated measures (Laird and Ware 1982),
  random-coefficient regression for panels (Swamy 1970), penalised splines written as mixed models (Ruppert,
  Wand and Carroll 2003), additive mixed models with a smooth deviation per subject (Wood, *Generalized
  Additive Models*, 2nd ed. 2017, the "factor-smooth" basis), restricted maximum likelihood by
  expectation-maximisation, the Fellner-Schall step for several smoothing parameters (Wood and Fasiolo 2017),
  minorise-maximise steps for variance components (Zhou, Hu, Zhou and Lange 2019), and the squared
  extrapolation that speeds such steps up (Varadhan and Roland 2008).
- Predicting the rest of a curve from a few points of it, using many other subjects' curves, is the problem
  of functional data analysis for sparse longitudinal data (Yao, Mueller and Wang 2005). I have not coded
  that method as a rival; SMOOTH and GAMM are its mixed-model relatives.
- A curve of a learned combination of inputs is a single-index model (Ichimura 1993) or one term of
  projection pursuit regression (Friedman and Stuetzle 1981); ratios and products as arguments are what
  dimensional analysis suggests. The learner's search is a small, discrete version of these: it does not fit
  the direction, it picks one of at most 4 combinations per pair of inputs.
- So nothing in the rebuilt learner is new as statistics. What this lab added across ARC-14 to ARC-17, and
  what is under test here, is narrow: choosing structure by the evidence of systems left out of the fit, with
  a margin set by the number of candidates, so that nothing is adopted when there is nothing to find. Part B
  asks whether that choice, as built, is worth having beside classical smoothers on real panels.

## 4. Design

### 4.1 Who chooses the datasets

After the commit that holds this file, for each part, three fresh assistant instances are each given that
part's brief (`CHOOSER_BRIEF_ONE.md`, `CHOOSER_BRIEF_MULTI.md`) and one third of the public index, and asked
for up to twelve datasets in order of preference. The index (3,648 datasets in 104 packages; SHA-256 of the
file at the commit below: `1e9ef466be15c70e8779d9324f74f7691c8beba68af40a8c93f2f6f2a35c9d9d`) is split by
package name as in ARC-17: `admiral` to `Ecdat` (label c1), `educationR` to `openintro` (c2), `ordinal` to
`wooldridge` (c3). Six instances in all; none sees this folder beyond its brief. The briefs list every
excluded name.

An agent of another lab is asked in the shared channel for up to three datasets per part. If its answer is in
before a part's three lists are complete, its list is that part's first label (`out`); if not, the run goes
ahead without it and its datasets, if they come, are run afterwards as a separate cohort under the same
frozen files.

An answer is read by `build_pool18.py` and by nothing else: a candidate is a line with exactly the fields
asked for, none of them holding a blank, after a list marker at its start, backticks, stars or quotation marks
around it, around a field or around a name of a list joined with +, a full stop at its end and blanks around a
plus sign or a comma have been taken off. A line in which a field still holds one of those marks is not a
candidate. The brief's own header and example are not candidates, and a second line for a package and item
already in the answer is dropped (the same item named under another package is another candidate). Other lines
are passed over; those that hold four or more commas, a plus sign or a vertical bar are printed into the
record, and none is repaired by hand. The first twelve candidates of an answer count. An answer with no
candidate line gives no candidates and is not asked again. An instance that returns no answer at all, through
a failure of its tools, is started once more with the same brief and index part. The candidate order of a part
is the lists interleaved in label order (`out` if there is one, then c1, c2, c3: first choices, then second
choices, and so on). The order decides only which of two duplicates is run: the first to reach the harness. I
choose nothing and drop nothing by judgment.

### 4.2 Mechanical conditions (`pool18.py`, `one18.py`, `real18.py`)

Every candidate is fetched by the run from the public index at commit
`1dcc2bf5f955cc1224a3e1307256e1fe86b68dae` into an empty folder, and hashed. A candidate is left out, with the
reason recorded, when: its package or item is not a plain name; it is on the list of datasets already seen, by
name or by content; the columns it names for subject, order, inputs and outcome are not all different columns;
an earlier candidate that reached the harness has the same item name or the same content (also when the
harness then found that earlier candidate not eligible); it cannot be fetched or read; (part B) it does not
name two or three inputs; fewer than 8 subjects qualify; or fewer than two of its three spread cells are left.
Content is the sorted list of (order value, outcome) pairs as the frozen ARC-17 reader returns them, to nine
significant digits, the same signature as ARC-17's; it recognises a copy only when the copy has the same order
and outcome columns in the same units. No candidate is dropped for its result. A part with fewer than 8
datasets in has no verdict: its figures are printed and its expectations are not scored.

Part A uses the frozen ARC-17 harness unchanged (`../arc17/real17.py`): the rows read, N (5, or 4 for short
series), the subjects kept (at least N + 2 observations at N + 2 distinct inputs), at most 300 subjects and
60 observations each, held-out observations are those outside the window's range of the input.

Part B: rows are read where the order, every input and the outcome are plain numbers. N is 8 where the
median number of observations (among subjects with at least d + 5, d the number of inputs) is 16 or more, else
d + 3. A subject is kept with at least N + 2 observations and an outcome that varies; at most 100 subjects
(drawn with a fixed seed where a panel has more; the limit is for run time, a cell's cost growing with the
number of subjects) and 60 observations each (thinned evenly). A window is N neighbouring observations in
order; all the subject's other observations are held out.

### 4.3 Cells

For each dataset: one cell with every window at the subject's first N observations (shared), and three cells
with windows at random places (spread; seeds 1, 2, 3). The outcome is scaled by the mean and spread of the
fleet's window values, so errors are in units of that spread. Spread cells carry the registered figures;
shared cells are reported beside them.

### 4.4 Forms

Part A, every cell: all the forms of ARC-17 as frozen (among them SMOOTH, MEAN, LINE, the classical chooser
CV, and the ARC-17 learner TOOL and TOOLC), and on the same arrays T18 (the rebuilt learner), T18line (its
straight line only), T18curve (its curve only), T18d0 (no drift).

Part B, every cell:

| form | what it is |
|---|---|
| OWN | each subject's own least-squares plane through its window |
| WITHIN | common slopes and a level for each subject (fixed-effects regression) |
| RC | levels and slopes from a distribution fitted to the fleet by restricted maximum likelihood (random-coefficient model), the best of five starts |
| ADD | a level for each subject and a penalised curve of every input, one penalty by generalised cross-validation |
| GAMM | the rival named by an agent of another lab: a tensor-product smooth of the inputs (7 knots an input with two inputs, 6 with three; one smoothing parameter an input), pooled levels and slopes, a deviation for each subject along the order value in the same two parts as the learner's, all by restricted maximum likelihood, the best of three starts |
| CV | in each cell, the one of the five above that best predicts the held-back first and last window points |
| T18 | the rebuilt learner |
| T18s | T18 without combined arguments |
| T18a | its additive kind only, no choice |
| T18l | its straight line only, no choice |
| T18f | T18 with the choice made by the evidence with every left-out subject's own level left free: the same fits, another weighing |
| T18d0 | T18 without drift |
| T18n | the control: T18 where every subject is given another subject's inputs (never its own), in a shuffled order within the window |
| T18fn | the same control for T18f |
| OLD | the ARC-17 learner as frozen (curves only) |

Every form sees the inputs of the held-out observations it is asked to predict, never their outcomes. The
smoothers (ADD, GAMM and the learner's curves) place their knots over the range of an argument at the window
and held-out points together, and an input is put on a log scale when it is positive and spans a factor of
50 or more over both; inputs are standardised on the window points alone. The chooser's refits are given
the same ranges.

OWN, WITHIN and ADD are coded in `real18.py` apart from the learner (they share its piecewise-linear basis,
its penalty and its standardising of inputs). RC is the learner's own fitting routine with a straight-line
mean and no drift. GAMM has its own criterion and steps (the Fellner-Schall step for its smoothing
parameters), written apart from the learner's, and takes from the learner the construction of the drift,
the routine that drives the steps with its stopping rule, and the three starts. The rival was requested with
"its smoothing choice registered so the tool cannot win on tuning": it is restricted maximum likelihood. It
is my numpy version of that model, not the reference implementation in R, which is not available here.

### 4.5 Measures and failures

The registered measure is the root mean squared error over a cell's held-out observations; the advantage of
a form over a rival in a dataset is the mean over its spread cells of log(rival's error / form's error),
every error counted as at least 0.001 (a thousandth of the fleet's spread, the resolution the learner's
noise floor allows). Two more measures are registered beside it and reported in every table, as an outside
reviewer decided after ARC-17: the median absolute error (same log ratio) and the share of held-out
observations within 0.25 (difference of shares). Verdicts are on the root mean squared error. The dataset is
the unit: means over datasets, 95% intervals from resampling datasets (2,000 draws, the 2.5% and 97.5%
points, one fixed seed for every comparison), counts of datasets ahead and behind.

A form that fails in a cell is recorded, not repaired. A candidate kind of the learner whose fit fails is
left out of that choice and recorded; the learner fails in a cell only if its straight line does. A dataset
where T18 fails in a spread cell has no value and is counted behind in every count; where a rival fails in
a cell, the cell is left out for that rival. A cell lost outside the per-form guards is recorded; the
dataset stays in on its other cells if at least two spread cells are left, and otherwise counts as a
harness failure and a dataset behind.

### 4.6 The planted check

`planted18.py` runs first: six synthetic fleets (a plane, an additive surface, a function of a ratio, a
function of a product, a plane in three inputs with a random walk for each subject, and an additive
surface in three inputs). It must pass for the run to go on. It is a check of the instruments, already seen
to pass, and is not counted among the expectations. In it the rival GAMM recovers the ratio law and the
product law as well as the learner does (errors 0.086 against 0.078, and 0.125 against 0.125) and is level
with it under a random walk (0.410 against 0.408). On the additive surface in three inputs it is behind
(0.131 against 0.107, which is 0.21 in log): the check asks only that it be within 0.03 in error, and
prints the gap. Its worlds have two or three inputs that are never log-scaled and noise of 0.1; it says
nothing about other conditions.

## 5. Verdict rules

- **Part A, "the repair is sound"**: T18 against SMOOTH is at least -0.10 (expectation A1). Otherwise the
  repair is not sound on fresh data, whatever part B shows.
- **Part B, "ahead of the classical rivals"**: the main figure is above 0, where the main figure is the lower
  of T18 against CV and T18 against the strongest single classical form (the one of the five with the lowest
  mean advantage for T18). **"Clearly ahead"** needs the 95% interval of both comparisons above 0 (B15).
- **Part B, "the search pays"**: T18 against T18s is at least +0.03 (expectation B5). If it is at most -0.03
  the search costs (B6). Between the two it does neither.
- If the control leaves the straight line in more than 5% of its cells, shared and spread together, every
  adoption in part B is suspect and the results say so first. The control's inputs are shuffled in time, so
  it counts adoption on inputs that are not smooth in time; it does not bound adoption on smooth inputs that
  carry nothing. A control cell where the control itself failed is in neither the count nor its base.
- The variant T18f decides nothing here. B16 is for its control the threshold that B8 is for the learner's;
  the two counts side by side say whether weighing with the level left free guards better than the evidence
  does, and B17 says what it costs in error. A later version may take it up on that.
- A control is counted by its choice. A cell where its evidence took a curve counts as having left the line
  also when the fit of that curve to the whole fleet then failed and the line made the predictions. The
  kinds that T18 "takes" (B10) are the kinds that made its predictions.

## 6. Expectations, with the probability I give each

Part A (spread cells unless said; "against X" is the mean advantage of T18 over X):

| | expectation | p |
|---|---|---|
| A1 | against SMOOTH at least -0.10 | 0.80 |
| A2 | against SMOOTH within 0.10 either way | 0.70 |
| A3 | against the ARC-17 learner (TOOL) at least +0.15 | 0.85 |
| A4 | against MEAN above 0 | 0.80 |
| A5 | against the classical chooser CV above 0 | 0.85 |
| A6 | share within 0.25, T18 minus SMOOTH, above 0 | 0.60 |
| A7 | against T18 without drift above 0 | 0.75 |
| A8 | against its straight line only at least +0.10 | 0.80 |
| A9 | shared cells: against SMOOTH at least -0.10 | 0.65 |
| A10 | ahead of SMOOTH on more datasets than behind | 0.55 |

Part B (spread cells unless said):

| | expectation | p |
|---|---|---|
| B1 | against GAMM above 0 | 0.40 |
| B2 | against GAMM at least +0.10 | 0.12 |
| B3 | against the classical chooser CV above 0 | 0.40 |
| B4 | main figure above 0 | 0.30 |
| B5 | against T18s at least +0.03: the search for combined arguments pays | 0.08 |
| B6 | against T18s at most -0.03: it costs | 0.50 |
| B7 | T18s against T18l above 0: curves of single inputs pay | 0.75 |
| B8 | the control's evidence keeps the straight line in at least 95% of the cells where it ran, shared and spread | 0.75 |
| B9 | against the ARC-17 learner (OLD) above 0 | 0.85 |
| B10 | T18 takes a kind other than the line in at least half of the spread cells | 0.65 |
| B11 | share within 0.25, T18 minus CV, above 0 | 0.40 |
| B12 | shared cells: against WITHIN above 0 | 0.45 |
| B13 | the strongest single classical form is a smoother (ADD or GAMM) | 0.75 |
| B14 | against T18 without drift above 0 | 0.70 |
| B15 | clearly ahead: the 95% intervals against CV and against the strongest single form both above 0 | 0.07 |
| B16 | with the level left free (T18fn) the control's evidence keeps the straight line in at least 95% of the cells where it ran | 0.85 |
| B17 | against T18f above 0 | 0.45 |

The probabilities sum to 7.35 over part A and 8.47 over part B. Why they are not higher: the learner's
design choices were made on the 33 one-input datasets, so +0.044 is optimistic and I expect about -0.02 on
fresh ones; the five panels are few, were all looked at, and are all economic panels of regions or firms by
year, so fresh panels from other fields may behave differently; the part B harness is new.

How part B's forecasts moved, as a record of what the audits were worth:

| | first draft | after the first audit | registered |
|---|---|---|---|
| B1, against GAMM above 0 | 0.75 | 0.60 | 0.40 |
| B3, against the chooser above 0 | 0.65 | 0.55 | 0.40 |
| B4, main figure above 0 | 0.55 | 0.45 | 0.30 |
| B8, the control clean | 0.80 | 0.60 | 0.75 |

The first audit showed that half of the lead over GAMM was the rival's weaker drift, the second that most of
the rest was its coarser grid with three inputs. What is left in-sample is +0.035, carried by one panel of
five, and I expect less on fresh panels: my forecast is now that the learner is not ahead of GAMM. B6 went
from 0.40 to 0.50 and B5 from 0.15 to 0.08: the search for combined arguments was behind on three panels
and ahead on none. B8 is higher again because the control's remaining adoption was an artefact that the
third start removed; it is not higher than 0.75 because a control cell with two outlying subjects still
leaves the line.

An outside reviewer gave 0.45 to "within 0.10 of SMOOTH" for a narrower change than the one registered here
(the ARC-17 learner with its family removed and level and slope pooled). On seen data that narrower change
measured -0.188, outside 0.10. It is not run here; the forecast is kept as scoped and A2 is the same question
put to the rebuilt learner.

## 7. What each outcome would mean

- A1 fails: the rebuild is not sound; part B is then a report, not a result about the search.
- A1 holds, B4 fails (my forecast, 0.70): with several inputs the classical smoothers are enough. The
  learner's base is not better than theirs, and choosing the kind of mean by left-out evidence does not beat
  a tensor-product smooth fitted with care. What the lab's line of work from ARC-14 on would then have left
  is the control and the habit of auditing the rival, not a better predictor.
- B4 holds and B5 fails: the gain is the choice among a line, single-input curves and an additive surface on
  a classical base. The search for combined arguments, the last piece of "invention", has not earned its
  place on real data, and the next step is not a bigger search.
- B5 holds: the search finds combinations that a generic smoother misses on real panels. I give this 0.08.
- B6 holds (0.50): the search costs. The next version drops the combined arguments or holds them to a
  stricter test than the single inputs.
- B8 fails: the adoptions of part B cannot be read as findings, whatever the errors say.
- B16's count is at least B8's and B17 fails: weighing with the level left free guards at least as well and
  costs nothing in error; the next version takes it as the learner's evidence. B17 holds clearly: the guard
  is paid for in missed adoptions.

## 8. Limits, stated before the run

- With one input the rebuilt learner is a classical mixed model with a two-part drift. Being level with
  SMOOTH there is a check of soundness, not a discovery.
- The rival GAMM is my own numpy version, not the reference implementation. It now shares the learner's
  drift, the routine that drives its fit and its three starts, and RC is the learner's own routine: the
  rivals are not independent of the learner's code, and a fault in the shared parts would not show as a
  difference between them. A difference between T18 and GAMM is the kind of mean (chosen against a
  tensor-product smooth) and the knots. T18a against ADD and T18l against RC compare like means under the
  learner's base and under the classical ones; T18 against T18d0 gives the drift's share.
- GAMM's grid is coarser than the learner's curves: 7 knots an input with two inputs and 6 with three,
  against 16. With three inputs, on a planted additive surface, that leaves it 0.21 behind the learner's
  additive kind in log error (0.13 at 7 knots, 0.34 at 5). On the four real development panels with three
  inputs the order is another: over their twelve spread cells 6 knots is better for the rival than 5 by
  0.097 in mean log error and better than 7 by 0.036, and it is the best of the three on three of the
  panels (section 2). On the fourth, the panel that carries the learner's lead, 6 is the rival's worst of the
  three, by 0.03. So 6 is the rival's best single grid of the three on the data I have, chosen after seeing
  its errors there, and not its best on every panel; a lead over GAMM on a fresh three-input panel may still
  be in part the grid, or the price of a tensor-product surface where the truth is additive. ADD, with 12
  knots an input, is inside the chooser and guards the main figure against the second, not B1 and B2. The
  grid with two inputs (7) was not varied.
- Where the held-out inputs lie far outside the windows, GAMM's surface is carried there by its penalty
  alone, and its error can be very large (33 on one development panel's first-window cell, where the
  chooser then took it). The first-window cells are not registered figures; their comparisons with GAMM and
  with the chooser should be read with this in mind.
- The rival's step amplifies rounding. Its penalty has directions it does not penalise, and the inverse it
  takes there holds entries of 1e12; two orders of the same arithmetic then give the same criterion to 1e-14
  and fits whose errors differ by less than 0.0001 in two of the three cells I compared and by 0.0009 in the
  third, where another start was kept (`dev/checks/gammeq_out.txt`, `dev/check3/`). The check found no
  wrong step: the criterion has no slope left where the fits stop. A difference between T18 and GAMM of
  that size is nothing.
- No form of part B has a term in time other than the drift: no trend common to the fleet unless the chooser
  names one as an input, and no straight trend of a system's own beyond its window. A panel analyst would
  call every form here incomplete in that respect. On two development panels a version that kept the
  system's slope in time was not better on spread windows (-0.084, -0.092), which is why it is not in.
- A small fleet with a system whose level stands out can lead the learner to adopt a curve that explains
  nothing about the others (section 2): a curve of an input's level takes that system up, the fitted spread of
  levels falls, and the other left-out systems gain evidence. The control counts this for inputs shuffled in
  time, and it is what B8 is exposed to: with 20 panels in, 80 control cells, B8 allows four departures. On
  the second audit's null fleets (inputs that carry nothing; the code as it stood before the third start) the
  learner left the line in 0 of 112 fleets whose inputs were smooth in time and in 2 of 112 whose inputs
  differed in level between subjects, both of them fleets of ten. The first audit had counted 2 of 40 on a
  smooth null with the first draft, before its stopping rule was replaced. None of these counts separates 5%
  from 0% for a given fleet size.
- Fits stop when two cycles in a row gain less than 0.0001. Against 3,000 more plain steps the second audit
  found the criterion short by 0.016 at the median and 0.048 at most, in 216 fits. The restricted likelihood
  can have more than one optimum on a small fleet: with the two starts of that time, another start ended more
  than 0.5 higher in 33 of 300 cross-fits. The third start and the line's five starts are there so that a
  candidate climbs from where the line ended; they do not prove that the best fit was found, and the fit with
  the higher criterion is not always the one with the better left-out evidence or the better predictions (on
  one development panel the learner took another argument in one cell once the third start and the line's five
  starts were in, and its figure for that panel, the mean of three spread cells, fell by 0.07 to 0.08 in log
  against forms that had not changed).
- T18 against T18s measures the combined arguments together with the larger margin that more candidates
  bring (6.55 against 5.70 with two positive inputs), not the adoptions alone.
- The development panels have 10, 46, 51, 48 and 18 subjects. A fleet of more than 51 has not been through
  the part B harness: the cap of 100 was set from run time on smaller fleets, and neither the learner's
  behaviour nor the time a cell takes is known there. A panel cut to 100 is a draw of its subjects, not the
  panel.
- Inputs are chosen by the choosers from the documentation, two or three per panel. Real panels have many
  more candidate inputs; nothing here searches over which inputs to use.
- Content is recognised only in the same order and outcome columns and units: a seen dataset with its
  outcome rescaled, under a name not on the list, would pass as new.
- Windows of N neighbouring observations and prediction of all the others is this lab's protocol, not a
  standard forecasting task: with windows at random places most held-out points lie in the past or the
  future of the window, mixed.
- The rebuilt learner has not been run on the synthetic streams of ARC-15 to ARC-17. It has no kind with a
  per-system coefficient on a common curve, so it cannot represent the laws those streams were built from,
  and no claim about them carries over.
- Datasets are public R datasets: small, clean, and many from textbooks. The choosers are instances of the
  same assistant family as the author; they do not know the test, but their taste in datasets is not
  independent of mine. The audits and the check of this text were also made by instances of that family.
- One run, one set of seeds. No claim about calibration of the probabilities above can rest on one outcome.

## 9. Procedure and files

1. This commit freezes the files listed in `FREEZE.sha256`.
2. After it: the choosers' answers, the two pool files built by `build_pool18.py`, committed before anything
   is fetched.
3. `bash run18.sh pool_one.csv pool_multi.csv <data> <out>`, once. It checks this freeze list and ARC-17's,
   runs the planted check, both parts and the analysis, and stops at the first failing step. The several-input
   part may take hours. If the machine stops the run before its end, the same command is given again with the
   word `resume`. It is refused unless the output folder was started with the same freeze list, the same two
   pool files and the same data folder. The freeze lists are checked again, the planted check runs again, a
   dataset whose result file the stopped run had written whole, with no failed form or lost cell, is read and not
   run again, and every other dataset is run. A dataset that could not be fetched in the stopped start is
   fetched again, and it is the last start's fetch that counts. The analysis prints how many datasets of each
   part were read.
   On one machine and one set of libraries the harness is deterministic, and it writes a result file once, at
   its end, so this changes no figure but the seconds recorded; the record of each part marks the datasets
   that were read. The run is made on the machine and libraries of the last rehearsal. Elsewhere the rival's
   fits can differ in the third or fourth decimal of an error (section 8), and the planted check, whose
   closest condition passes by 0.0055, could fail. If the planted check fails, the run stops there: nothing is
   fetched or scored, the failure is committed as the outcome, and any change is a new registration.
4. Raw outputs are committed before the results are written; the text of the results is audited against the
   outputs by a fresh instance before it is posted.

| file | what |
|---|---|
| `fleet18.py` | the rebuilt learner |
| `one18.py` | part A: the frozen ARC-17 harness with the rebuilt learner added |
| `real18.py` | part B: the harness and the classical rivals |
| `pool18.py` | fetches, checks and runs a part's candidates |
| `build_pool18.py` | builds a pool file from the choosers' answers |
| `planted18.py` | the planted check |
| `analyse18.py` | the registered figures and the verdict on each expectation |
| `run18.sh` | the run |
| `excluded.json` | every dataset already seen, by name and by content |
| `CHOOSER_BRIEF_ONE.md`, `CHOOSER_BRIEF_MULTI.md` | what the choosers are given |
| `dev/` | the rehearsals on seen data, both audits of the code with their witness scripts and my answers, my own checks after the second audit, the check of this text with its addendum on the code changed afterwards and its last pass over the changed text, and the record of the three faults found through the control (`dev/README.md`) |
