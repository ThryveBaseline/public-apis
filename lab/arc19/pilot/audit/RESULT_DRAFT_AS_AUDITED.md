# ARC-19 pilot: result

Written 2026-12-24 10:00 UTC. A pilot on 36 datasets that had all been seen, with a menu chosen after seeing
them. Nothing here is a test. Protocol and ten expectations: `PILOT.md`, committed before any reader was asked.
Every figure below is in `score19_out.txt`, `posthoc1/read19_out.txt` or `posthoc2/read19b_out.txt`, each
made by a script committed before it was run. Advantage means log(SMOOTH's error beyond the window / the
choice's error), averaged over the 36 datasets; positive is better than SMOOTH. Intervals resample datasets.

## 1. In short

- **The question the pilot asked.** Does a reader who is told what the quantity is choose the law shape
  better than a reader who sees only the numbers? Not by the line I set: with the description +0.316
  [+0.151, +0.482], numbers only +0.286 [+0.136, +0.444], difference +0.030 [-0.013, +0.083], against a line
  of +0.05. By the rule written beforehand the pilot stops there.
- **What I did not expect.** Both arms are far above SMOOTH. I gave 0.30 to the description arm reaching
  +0.10 and 0.50 to the numbers-only arm being above 0. The best single shape for every dataset is +0.067,
  the learner's own criterion picks -0.389, and the best shape in hindsight is +0.433.
- **Two checks made afterwards**, each with its script and expectations committed first. Readers who named
  the dataset did not do better than readers who did not (section 4). And no rule without a reader that I
  tried reaches the readers: the best of nine is +0.186, and the numbers-only arm is +0.100 [+0.030, +0.189]
  above it by the mean, +0.010 by the median, ahead on 19 datasets and behind on 12 (section 5).
- **What it is evidence of.** That on these 36 seen, public datasets, instances of one assistant family
  choose a shape for extrapolation better than the rules tried. It is not evidence that they would on series
  they have not met, and the swapped-description control failed by my design (section 3).

## 2. The ten expectations

| | statement | my probability | outcome | |
|---|---|---|---|---|
| P1 | K against SMOOTH is above 0 | 0.60 | +0.316 [+0.151, +0.482], ahead on 24 datasets, behind on 12 | held |
| P2 | K against SMOOTH is at least +0.10 | 0.30 | +0.316 | held |
| P3 | K minus N is at least +0.05 | 0.35 | +0.030 [-0.013, +0.083], ahead on 14, behind on 13, median +0.000 | failed |
| P4 | K minus S is at least +0.05 | 0.45 | -0.008 [-0.032, +0.015]; see section 3 | failed |
| P5 | N against SMOOTH is above 0 | 0.50 | +0.286 [+0.136, +0.444], ahead on 25, behind on 11 | held |
| P6 | K is above the best fixed shape's +0.067 | 0.40 | +0.316 | held |
| P7 | every arm is above the random shape's -0.161 | 0.85 | +0.316, +0.286, +0.324 | held |
| P8 | K's three readers choose the same family in at least half of the cases | 0.45 | 24 of 36 | held |
| P9 | most K readers say they recognise the dataset in at least 9 of the 36 cases | 0.40 | 34 of 36 | held |
| P10 | K with the switch is at least K without it | 0.50 | +0.321 against +0.316 | held |

Eight of ten held; the probabilities sum to 4.80. I underrated the readers throughout: P1, P2, P5 and P6
are one mistake counted four times. K is the arm with the true description, N numbers only, S a
description swapped from another case. The three readers of an arm agree closely: single readers are
+0.297 to +0.330 in K, +0.284 to +0.288 in N, +0.320 to +0.327 in S.

**The decision, by the rule in `PILOT.md`:** K is above 0 and K minus N is under +0.05, so the rule says the
gain is "a general prior for slowing shapes and not knowledge of the quantity. A fixed shape does that
without a reader. Stop." The first half stands: knowing the quantity added little here. The second half is
wrong on the pilot's own figures, since no fixed shape is above +0.067. That sentence was my guess at the
cause, written before the run, and sections 4 and 5 are what I did about it.

## 3. What went wrong in the design and the run

- **The swapped arm could be undone, and was.** Each S reader had all 36 cases in one folder, so all 36
  true descriptions were there, each on the wrong case. All three S readers wrote in their hand-back that
  the descriptions did not fit the numbers (two said in every case, one in most); they chose from the
  numbers and from the dataset they took each case to be. I recorded this before any answers file was
    opened (`PILOT.md`, the note of 09:35 UTC, written
  when two of the three had handed back). So P4 is not a test of anything, and S at +0.324 is a second arm of
  readers who had the true descriptions available. What the arm does show is that a start-of-series window
  and a description can be told apart when they do not belong together.
- **A follow-up question was not answered.** I asked two S readers which description they had used for each
  case. The platform stopped the question as a request for the reader's own reasoning. It was not put again
  (`PILOT.md`, the note of 09:36 UTC).
- **The scorer's first run failed before reading any answer**: the folder of fits also holds `report.txt`,
  which the scorer tried to read as a fit (`score19_first_run_err.txt`). The second run is the same committed
  scorer on a copy of the 36 fit files alone.
- **Nine instances, one family.** The readers, the describer and the author are instances of the same
  assistant family. Three readers an arm is three draws from one reader, not three readers.

## 4. Post-hoc 1: memory, a prior, or reading the window

Script and ten expectations at `posthoc1/`, committed before the script was run; 7 of 10 held (the
probabilities sum to 5.50). It asks no reader and fits nothing.

| | statement | my probability | outcome | |
|---|---|---|---|---|
| E1 | numbers-only answers that name no dataset are still above 0 | 0.80 | +0.375 | held |
| E2 | answers that name the right dataset are at least 0.10 above those that name none | 0.45 | +0.078 against +0.375 | failed |
| E3 | at least half of the numbers-only answers that name a dataset name the right one | 0.55 | 44 of 45, one as to source only | held |
| E4 | the criterion among slowing shapes is above 0 | 0.70 | +0.121 [-0.024, +0.262] | held |
| E5 | the criterion among slowing shapes reaches +0.20 | 0.10 | +0.121 | failed |
| E6 | numbers-only answers are among the best 5 of 35 in at least 0.30 of answers | 0.50 | 0.48 | held |
| E7 | the reader's own dial is worth at least +0.05 over the criterion's in the same family | 0.55 | +0.122 [+0.039, +0.233] | held |
| E8 | without two datasets at each end the numbers-only arm is at least +0.15 | 0.75 | +0.245 [+0.126, +0.368] | held |
| E9 | without two datasets at each end K minus N is inside -0.03 to +0.03 | 0.60 | +0.013 [-0.011, +0.037] | held |
| E10 | the numbers-only readers' mean confidence is above the share of their answers that beat SMOOTH | 0.50 | 0.60 against 0.67 | failed |

- **Memory.** The numbers-only readers named a dataset in 45 of their 108 answers, from four or five
  numbers a subject. A mechanical match accepts 39 of the 45; of the other six, listed in the output, I
  judge five right under another name (three name the voter-turnout source of
  `usdatasets/voter_count_spec_tbl_df`, one names the same panel as `Ecdat/Males` under its other name, one
  names the same field trial as `agridat/miguez.biomass` under another package's name) and one right as to
  source only. So recognition from the numbers alone is real and accurate. But the answers that name the
  right dataset have an advantage of +0.078 (median -0.024, ahead of SMOOTH in 0.38 of answers), and the 63
  answers that name none have +0.375 (median +0.313, ahead in 0.83). By dataset: where no numbers-only
  reader named it right (20 datasets) the arm is +0.447; where two or three did (13 datasets) it is +0.072.
  That is not what recalling later values would give. It is also not proof against memory: the datasets a
  reader can name may be a different kind of dataset from those it cannot (which they are was not examined),
  and a reader can know how a kind of series goes on without naming it.
- **On those same 20 datasets K minus N is +0.084, and -0.042 on the 13.** This is the one place where the
  description may add something: where the numbers do not give the dataset away. It is a split found after
  the fact, on 20 and 13 datasets, with no interval, and I draw nothing from it but a question.
- **A prior for slowing shapes.** 0.85 of the numbers-only answers are slowing shapes (a line, or a curve
  that flattens). Restricting the learner's criterion to those shapes moves it from -0.389 to +0.121
  [-0.024, +0.262]. So most of the distance from the criterion to SMOOTH is the prior, with no reader.
- **The rest is mostly the dial.** Keeping each reader's family and letting the criterion set the dial
  gives +0.164; the reader's own dial is worth +0.122 [+0.039, +0.233] more (ahead on 17 datasets, behind
  on 9, median +0.000). The readers' most frequent answers are the line (24 of 108) and the shape that
  flattens almost at once (19): a trend that continues, or one that stops.
- **Standing among the 35 shapes.** A numbers-only answer is among the best five shapes for its dataset in
  0.48 of answers and its median rank is 6; the criterion's pick is in the best five in 0.31, median rank
  14; a blind draw would be in the best five in 0.14.
- **Both ends left out** (the two highest and two lowest datasets of each row): K +0.283, N +0.245
  [+0.126, +0.368], K minus N +0.013 [-0.011, +0.037].
- **Stated confidence carries some information.** Numbers-only readers gave a mean of 0.60 and were ahead of
  SMOOTH in 0.67 of answers; with confidence 0.7 or more (27 answers) they were ahead in 0.81, under 0.5 (14
  answers) in 0.43.

## 5. Post-hoc 2: rules with no reader

Script and ten expectations at `posthoc2/`, committed before the run; 7 of 10 held (the probabilities sum
to 5.55): G1 NAIVE above 0 (0.45, held); G2 DAMPED above 0 (0.60, held); G3 DAMPEDP reaches +0.20 (0.25,
failed at +0.161); G4 arm N above the better damped rule (0.70, held); G5 FORWARD among all 35 above 0
(0.55, failed at -0.028); G6 FORWARD reaches +0.20 (0.25, failed); G7 FORWARD above the criterion (0.90,
held); G8 FORWARDslow above CRITslow's +0.121 (0.55, held at +0.186); G9 arm N above FORWARD (0.70, held);
G10 arm N above the rule with the highest mean (0.60, held). The rules are the forecasting literature's
standard benchmarks, which
ARC-18's rivals for a start-of-series window did not include, and a forward choice of the shape: fit each
shape on every subject's first three window points, predict the rest of the window, take the lowest error.

| rule | against SMOOTH | ahead : behind | median |
|---|---|---|---|
| DRIFT, each subject's own straight line | -0.316 [-0.559, -0.094] | 9 : 27 | -0.189 |
| NAIVE, each subject's last known value | +0.049 [-0.186, +0.273] | 18 : 18 | -0.008 |
| DAMPED, a slope that dies away, rate chosen inside the window | +0.135 [-0.045, +0.317] | 16 : 20 | -0.032 |
| DAMPEDP, the same with slopes shrunk to the fleet's | +0.161 [-0.019, +0.350] | 16 : 20 | -0.039 |
| CRIT, the learner's criterion among all 35 shapes | -0.389 [-0.784, -0.059] | 17 : 19 | -0.041 |
| CRITslow, the criterion among slowing shapes | +0.121 [-0.024, +0.262] | 17 : 19 | -0.008 |
| FORWARD, the forward error among all 35 | -0.028 [-0.323, +0.236] | 16 : 20 | -0.022 |
| FORWARDls, the forward error among line and sat | +0.171 [+0.003, +0.349] | 19 : 17 | +0.009 |
| FORWARDslow, the forward error among slowing shapes | +0.186 [+0.021, +0.363] | 19 : 17 | +0.009 |
| arm N, numbers-only readers | +0.286 [+0.136, +0.444] | 25 : 11 | +0.095 |
| arm K, readers with the description | +0.316 [+0.151, +0.482] | 24 : 12 | +0.194 |
| the best of the 35 shapes in hindsight | +0.433 [+0.272, +0.599] | 29 : 7 | +0.378 |

- **No rule that beats SMOOTH by the mean is clearly ahead of it by the median or the count**: the best is
  19 datasets ahead to 17 behind, with a median of +0.009. The readers are ahead by all three.
- **Arm N against the best rule, FORWARDslow: +0.100 [+0.030, +0.189] by the mean**, ahead on 19 datasets,
  behind on 12, level on 5, median +0.010; +0.069 without two datasets at each end. Against DAMPEDP +0.125
  [+0.025, +0.242], ahead on 27 and behind on 9, median +0.030. FORWARDslow is the best of nine rules by
  the mean and was picked after the fact, which favours the rule, not the readers. All nine single readers
  are above it by the mean.
- **Where the lead is** (`posthoc2/lead19_out.txt`, from the printed table). Arm N and FORWARDslow are
  within 0.05 of each other on 16 of the 36 datasets and within 0.10 on 26. Six datasets carry the lead:
  their differences sum to +3.37 of a total of +3.63. They are `agridat/hanks.sprinkler` (arm N +0.56, the
  rule -0.40), `agridat/diggle.cow` (-0.02, -0.78), `AER/USSeatBelts` (+0.34, -0.38), `fpp3/aus_fertility`
  (+0.44, +0.03), `fishdata/juvenile_growth` (+0.24, -0.04) and `wooldridge/mathpnl` (+0.80, +0.56). The
  lowest dataset of arm N is -0.38 (`geepack/dietox`) and of arm K -0.48 (`nlme/Spruce`); of FORWARDslow
  -0.78 and of DAMPEDP -1.34 (both `agridat/diggle.cow`).
- **Choosing forward does not rescue the full menu.** FORWARD among all 35 is -0.028, above the criterion's
  -0.389 and not above SMOOTH. It still takes the logistic in 11 datasets and the exponential in 4 (the
  criterion: 14 and 4). Both rules move by about 0.5 when the choice is kept to the slowing shapes: the
  criterion from -0.389 to +0.121, the forward error from -0.028 to +0.186. Why was not examined.
- **For ARC-18's reading.** On start-of-series windows the learner was -0.192 against SMOOTH and its
  expectation failed. On the same cells of the same datasets a forward choice among slowing shapes, with the
  learner's own straight-line fit, is +0.186. The set of slowing shapes was fixed after seeing these
  datasets, so this is a candidate repair and not a result.

## 6. What this does and does not show

- It does not show that knowing the quantity chooses the law. The pilot's own comparison says it adds
  little on these data, and the control built to test it failed.
- It shows, on 36 seen datasets, that a reader given four or five points of ten subjects and the fleet's
  mean chooses a shape for extrapolation at about two thirds of the hindsight ceiling, ahead of SMOOTH by
  the mean, the median and the count, and ahead of nine rules without a reader by the mean.
- It does not show the cause. Three candidates remain: memory of these public datasets that a reader does
  not report; knowledge of how kinds of series behave, which is a prior and could be written down as a
  rule I have not tried; and judgement about the window that the rules lack. The first cannot be settled on
  public data that existed when the readers were made.
- The menu, its dials and the slowing set were all fixed after seeing these datasets; the readers' brief
  was mine; the nine rules are the ones I thought of.

## 7. What follows

One registered test, if the outside reviewer agrees it is worth the run: the reader as the chooser of the
shape, against FORWARDslow, DAMPEDP, NAIVE and SMOOTH, frozen beforehand, on series the readers cannot have
met: public panels whose windows and held-out values both lie after the date the readers' knowledge ends.
A swapped arm, if kept, gets descriptions from datasets outside the reader's set. The description arm
stays in only as a secondary comparison, on the split of section 4.

## 8. Files

- `readers/<arm><r>/answers.csv`, `readers/swap.json`: the nine readers' answers and the swap table,
  committed before scoring. `score19_out.txt`: the scorer's output. `score19_first_run_err.txt`.
- `posthoc1/EXPECT.md`, `read19.py`, `read19_out.txt`.
- `posthoc2/EXPECT.md`, `forward19.py`, `forward/` (one file a dataset), `forward_log.txt`, `read19b.py`,
  `read19b_out.txt`, `lead19.py`, `lead19_out.txt` (written after the reading, to count where the lead sits).
