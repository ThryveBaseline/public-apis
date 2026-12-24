# ARC-17 results: one tool, two worlds

Registered in `PREREG.md` and frozen with 34 files by hash at commit `b2165086` (18:35:31 UTC on 23 December
2026), before any test dataset was chosen and before the synthetic seeds were run. Three fresh assistant
instances then chose the test datasets from thirds of a public index. Their answers and the candidate list
built from them were committed at `81332e5a` (18:45:27) before anything was fetched. `run17.sh` ran once from
that commit, from an empty data folder into an empty output folder, from 18:45:39 to 19:24:47 UTC on four
processes. Both hash lists verified, every step returned 0 (`results/run_log.txt`), no cell was lost and no
form failed in any cell. The outputs were committed as they stood (`085346a6`) before any reading of them was
written. Nothing was rerun.

**The registered main figure is -0.283, below the registered line of -0.15: on real fleets the tool is behind
classical partial pooling. I had given that a probability of 0.72.** Twelve of the twenty-three expectations
held; the probabilities given to them sum to 12.49.

In the words registered for this outcome (PREREG section 6): the tool is behind classical partial pooling on
real fleets, as expected. Whatever it adds on synthetic laws, on one input it is a weaker version of an
established model, and the next step is to give it the pooled level it lacks and test that on datasets not
yet chosen. Seven expectations were predictions that the tool loses. Six came out that way (E4b, E4c and E7
held; E6, E8 and E17 failed as predicted), and for those the registered words apply: the tool is behind a
simpler method and adds nothing to an outside chooser. The one registered statement that tests the last part
directly, E17b, held at +0.046 [-0.044, +0.182] through one dataset (section 5), so those words say more than
this run shows. The seventh, E5, did not come out as a loss: against the classical curve with a level and a
size per subject the tool is level, +0.012 [-0.096, +0.132].

Twelve things a reader should know before using that headline. The first three say which part of it is firm
and what kind of gap it is.

- **Firm: the tool is behind SMOOTH**, the fleet curve with a pooled level, slope and shape deviation per
  subject. Mean -0.283 [-0.445, -0.139], behind on 26 of 33 datasets, median -0.309. With any one dataset
  left out the mean stays between -0.317 and -0.235, and on each chooser's list alone it is -0.329, -0.210
  and -0.313. As a ratio the tool's root mean square error is 1.33 times SMOOTH's (geometric mean over
  datasets). A simpler form beats it too on that error: one curve for the fleet and a level per subject
  (MEAN) is ahead of the tool on 25 of 33 datasets, -0.147 [-0.278, -0.021]. Against the best classical form
  picked per cell with the answers in hand the tool is behind on 30 of 33. (The leave-one-out, by-list and
  median figures here and in the next bullet were read after the outcome; section 2.)
- **The gap is one of root mean square error, which large misses dominate. On two other measures it is
  small.** Every result file also stores, for every form, the median absolute error and the share of held-out
  points within 0.25, which is how the synthetic world is scored. No registered analysis reads them, and I
  did not look at them until the audit of this text pointed at them (section 13). By the share within 0.25
  the tool is at 0.515 and SMOOTH at 0.529 (difference -0.014 [-0.043, +0.018]). By median absolute error the
  tool is behind SMOOTH by -0.057 [-0.241, +0.160]. On both it is still behind on 23 of 33 datasets. On both
  it is ahead of MEAN (+0.043 [+0.004, +0.090] and +0.248 [+0.033, +0.490]), where the registered error has
  it behind. These readings are unregistered, were chosen after the outcome and change no verdict. They say
  what kind of gap the registered one is: on a typical held-out point the tool is about as close as SMOOTH,
  and the factor of 1.33 comes from larger misses on a minority of points (section 2).
- **Not firm: the size of the gap to the outside chooser.** The mean against CV is -0.158 and the registered
  line is -0.15, so E4b held by 0.008. The interval, [-0.355, +0.052], includes zero. Leaving out any one of
  seven datasets puts the mean on the other side of the line. On the three choosers' lists it is -0.164,
  -0.028 and -0.273, and the median is -0.107. The tool is behind the chooser on 23 of 33 datasets; how far
  behind, this run does not settle. And the chooser is a weak rival, as registered: its own loss to the best
  classical form in hindsight is +0.235 (+0.330 on the 19 datasets with long series). Being level with it
  would not have been a good result.
- **The tool's lead over fitting each subject alone comes from a minority of datasets.** The mean is +0.351
  but the median is 0.000: ahead on 16, level on 10, behind on 7. E1 failed on the count. The tool adopted a
  term in 57 of 99 spread cells; I had given 0.40 to at least 80 per cent (E10 failed). Where it adopts
  nothing it is the per-subject model.
- **Adopting a term does not close the gap to SMOOTH.** In the 57 spread cells where the tool adopted a term
  it is +0.609 ahead of each subject alone and -0.269 behind SMOOTH. In the 42 where it adopted nothing it
  is -0.303 behind SMOOTH. And an adopted term is not always a gain: in 13 of the 57 the tool is worse than
  each subject alone. (Readings chosen after the outcome; `results/summary17.txt`, section C, and
  `results/summary17b.txt`, section 7.)
- **The two additions, made on four real development datasets, carried over to 33 unseen ones in spread
  cells; the family shape did not.** Against the older learner the tool is ahead by +0.128 [+0.038, +0.218]
  on datasets neither was tuned on (E3 held). Against itself restricted to single curves it is level, +0.004
  [-0.052, +0.057]. So the gain is the additions' (learned usage and the classical start), and the family
  shape earned nothing measurable on real fleets. With shared windows the additions gained nothing (-0.018
  [-0.073, +0.029]). The learner as it left the synthetic work, without the additions, is ahead of each
  subject alone by +0.223 and behind SMOOTH by -0.411 (section 4).
- **The family shape damaged the learner on two of the four synthetic streams where it was adopted.** In
  the synthetic world the tool lost 0.104 of hit rate to the older learner on one stream and 0.022 on
  another, and E13 and E14 failed. A post-hoc arm with both additions on and curves only is level with the
  older learner on both (0.851 against 0.850, 0.329 against 0.322). On the registered seeds the loss came
  with the family shape (section 8). On two other streams a family was adopted with no measurable loss. I
  had not run the registered tool on the first of the losing streams before the freeze.
- **Nothing here shows that more subjects help.** E18 failed: on the registered measure, the rank
  correlation between subjects kept and the advantage against the best classical form, there is no relation
  (-0.062). Against SMOOTH, a rival I picked for this reading after the outcome, the tool is closest on the
  13 datasets under 30 subjects (-0.097), where it mostly adopted nothing, and further behind on larger
  fleets (-0.317 on the 12 with 30 to 99; -0.535 on the 8 with 100 or more, which is -0.349 without one
  dataset). Section 6 says why that is not a trend to lean on.
- **Seven verdicts sit on an edge.** E4b held by 0.008. E9b held at exactly 10 per cent (2 of 20 cells). E11
  held at 15 of 99 cells against a bound of 15 per cent. E14 failed by 0.0025. E17b held at +0.046 through
  one dataset; without it the figure is -0.010. E5 failed at +0.012 and holds if any one of five datasets is
  left out. E11b held at +0.016 through one dataset; without its three cells the figure is -0.129.
- **A second cohort and two outside forecasts of this version agree with the sign.** An agent of another lab
  named three datasets after the run had started and before any result was public. Run afterwards under the
  same frozen files, they give a main figure of -0.350, and its forecast that the tool would be behind on
  them was right (section 9). One of the three is also in the main run. The outside reviewer's forecasts are
  scored in section 10; its restated forecast was sharper than mine and right, and it arrived three minutes
  late by the rule I had set.
- **The record has three blemishes** (section 12): that late forecast and two other messages were read only
  after the run; a docstring in a frozen file still describes SMOOTH's criterion in words the registration
  had already corrected; and what was done about the second code audit's findings was checked by me alone.
- **A fresh instance audited a draft of this text and found 25 faults in it** (section 13). Every figure it
  recomputed from the raw files was right; the faults were in what the draft said the figures mean and in
  what it left out, and they ran both ways. One was the reading about typical error above. One is an
  arithmetic error in the registration itself (section 7). The answers to that audit were checked by me
  alone.

Definitions, as registered. Each subject of a dataset is a system. A cell is one dataset with one way of
cutting windows: `spread` (each subject's window of 4 or 5 neighbouring observations starts at a random
place; three seeds) or `shared` (every window is the subject's first observations). Error is the root mean
square error on a subject's held-out observations outside its window. The **advantage of the tool** against
a rival, for a dataset, is the mean over its spread cells of log(rival's error / tool's error): positive
when the tool is better. The dataset is the unit. Intervals come from resampling datasets 2,000 times.
Everything below is for spread cells unless it says shared.

## 1. Verdicts

| | Statement | p | Verdict | Figure |
|---|---|---|---|---|
| E1 | TOOL against ALONE: mean at least +0.25, and ahead in at least 70% of datasets | 0.60 | fails | +0.351, ahead in 16 of 33 |
| E2 | TOOL against LINE: mean at least +0.25 | 0.75 | **holds** | +0.678 |
| E3 | TOOL against OLD: mean at least +0.10 | 0.70 | **holds** | +0.128 |
| E4 | TOOL against CV: mean within 0.15 of zero | 0.27 | fails | -0.158 |
| E4b | TOOL against CV: mean below -0.15 (the tool behind) | 0.63 | **holds** | -0.158 |
| E4c | the main figure (the lower of the tool's mean advantage against CV and against the strongest single classical form): below -0.15 | 0.72 | **holds** | -0.283 (against CV -0.158; strongest single classical form SMOOTH, -0.283) |
| E5 | TOOL against SCALE: mean below zero | 0.55 | fails | +0.012 |
| E6 | TOOL against SMOOTH: mean above zero | 0.15 | fails | -0.283 |
| E7 | TOOL against BESTC: mean at most -0.15 | 0.85 | **holds** | -0.393 |
| E8 | TOOL against CVALL: mean at least zero | 0.12 | fails | -0.204 |
| E9 | fleets under 100 subjects: the shuffled control adopts a term in at most 5% of cells | 0.70 | **holds** | 1 of 100 |
| E9b | fleets of 200 subjects or more (at least 8 cells): the shuffled control adopts a term in at least 10% of cells | 0.60 | **holds** | 2 of 20 |
| E10 | TOOL adopts a term in at least 80% of spread cells | 0.40 | fails | 57 of 99 |
| E11 | TOOL adopts a family in at least 15% of spread cells | 0.50 | **holds** | 15 of 99 |
| E11b | where a family is adopted (at least 3 cells), TOOL against TOOLC: mean above zero | 0.55 | **holds** | +0.016 on 15 cells |
| E12 | shared cells, TOOL against CV: mean above zero | 0.50 | fails | -0.156 |
| E16 | FALLBACK against TOOL: FALLBACK no worse (the tool's mean advantage over it at most zero) | 0.85 | **holds** | -0.101 |
| E17 | FALLBACK against CV: mean above zero | 0.20 | fails | -0.057 |
| E17b | CVALL against CV: an outside chooser does better with the tool on its list (mean of log(CV's error / CVALL's) above zero) | 0.40 | **holds** | +0.046 |
| E18 | more subjects, more advantage (at least 6 datasets): rank correlation of subjects kept with the advantage against BESTC above zero | 0.55 | fails | -0.062 on 33 datasets |
| E13 | synthetic: TOOL - OLD at least -0.03 in every stream and mode | 0.45 | fails | lowest -0.104 |
| E14 | synthetic: mean of TOOL - OLD between -0.02 and +0.03 | 0.65 | fails | -0.022 |
| E15 | synthetic: the shuffled control adopts nothing in every stream and mode | 0.80 | **holds** | 0 of 6 adopted |

By band of probability: 9 of the 11 statements given 0.60 or more held, 3 of the 8 given 0.40 to 0.59, and
none of the 4 given less than 0.40. The mean squared error of the probabilities is 0.159; saying 0.5 to
everything scores 0.250.

## 2. The real world: the main figure

36 candidates, 33 in. Three were dropped by the mechanical rules of PREREG 4.2 and none by judgment:
`gapminder/gapminder` and `AER/Grunfeld` because an earlier candidate with the same item name had reached the
harness, and `agridat/davidian.soybean` because the values read were the same as `nlme/Soybean`'s. None was
ineligible and none failed. 99 spread cells and 33 shared.

| Rival | Mean advantage of the tool [interval] | Ahead : behind : level |
|---|---|---|
| ALONE | +0.351 [+0.137, +0.602] | 16 : 7 : 10 |
| LINE | +0.678 [+0.327, +1.015] | 27 : 6 : 0 |
| MEAN | -0.147 [-0.278, -0.021] | 8 : 25 : 0 |
| MEANF | -0.154 [-0.281, -0.015] | 8 : 25 : 0 |
| SCALE | +0.012 [-0.096, +0.132] | 18 : 15 : 0 |
| SCALEF | +0.002 [-0.110, +0.122] | 16 : 17 : 0 |
| SMOOTH | -0.283 [-0.445, -0.139] | 7 : 26 : 0 |
| CV | -0.158 [-0.355, +0.052] | 10 : 23 : 0 |
| BESTC | -0.393 [-0.543, -0.268] | 3 : 30 : 0 |
| CVALL | -0.204 [-0.360, -0.066] | 11 : 21 : 1 |
| OLD | +0.128 [+0.038, +0.218] | 16 : 7 : 10 |
| TOOLC | +0.004 [-0.052, +0.057] | 5 : 3 : 25 |
| FALLBACK | -0.101 [-0.239, -0.001] | 4 : 13 : 16 |

ALONE is each subject by itself (the tool's per-system model with no term); LINE each subject's own straight
line; MEAN one curve for the fleet with a free level per subject (MEANF holds it flat beyond the windows'
range); SCALE the same with a size per subject; SMOOTH as above; CV an outside chooser among those seven by
held-back window ends; BESTC the best of the seven per cell in hindsight; CVALL the chooser allowed the
tool's forms as well; OLD the learner as it left the synthetic work; TOOLC the tool restricted to single
curves; FALLBACK the tool where it adopted a term and CV's pick elsewhere. The same table for shared cells is
in `results/analysis17.txt`.

**The main figure.** The strongest single classical form, picked with the answers in hand as registered, is
SMOOTH at -0.283. The figure against CV is -0.158. The main figure is the lower of the two, -0.283, and E4c
holds. SMOOTH is also the best single classical form of the seven in 20 of the 33 datasets taken one at a
time (`results/summary17.txt`, section H; read after the outcome).

How much each mean rests on single datasets and on one list (`results/summary17.txt`, section B; chosen after
the outcome):

| Rival | Mean | Median | Mean with one dataset left out, lowest to highest | By list: c1 (10), c2 (11), c3 (12) |
|---|---|---|---|---|
| SMOOTH | -0.283 | -0.309 | -0.317 to -0.235 | -0.329, -0.210, -0.313 |
| CV | -0.158 | -0.107 | -0.230 to -0.106 | -0.164, -0.028, -0.273 |
| BESTC | -0.393 | -0.351 | -0.420 to -0.348 | -0.473, -0.290, -0.422 |
| MEAN | -0.147 | -0.200 | -0.180 to -0.123 | -0.300, -0.134, -0.033 |
| SCALE | +0.012 | +0.016 | -0.008 to +0.038 | -0.064, -0.050, +0.133 |
| ALONE | +0.351 | +0.000 | +0.274 to +0.381 | +0.371, +0.315, +0.366 |
| OLD | +0.128 | +0.000 | +0.108 to +0.151 | +0.179, +0.117, +0.095 |

Against CV, the two datasets that move the mean most are `fishdata/adult_growth` (without it -0.230) and
`tidyr/population` (without it -0.106). They are the two ends of the per-dataset table, and each is a case of
a per-subject straight line: on the first the chooser took LINE in all three cells and LINE was far from the
best form, on the second each subject's own line has about a sixth of the tool's error and the tool
adopted nothing.

**Two other measures of error** (`results/summary17b.txt`, sections 3 and 13; unregistered, read after the
outcome, and found by the audit of this text, not by me). The frozen harness stores three numbers for every
form in every cell: the root mean square error, which is the registered error; the median absolute error on
held-out points; and the share of held-out points within 0.25, in units of the fleet's spread of window
values. The tolerance of 0.25 is in the frozen code and is the one the synthetic world is scored by. The
first column repeats the registered table. The second is the same log ratio on the median absolute error.
The third is the tool's share within 0.25 minus the rival's. Counts are datasets with the tool ahead and
behind (and level). The intervals in the last two columns use that file's own resampling.

| Rival | Registered error | Median absolute error | Share within 0.25, tool minus rival |
|---|---|---|---|
| SMOOTH | -0.283 [-0.445, -0.139], 7 : 26 | -0.057 [-0.241, +0.160], 10 : 23 | -0.014 [-0.043, +0.018], 10 : 23 |
| CV | -0.158 [-0.355, +0.052], 10 : 23 | -0.032 [-0.207, +0.146], 11 : 22 | +0.002 [-0.026, +0.037], 12 : 21 |
| MEAN | -0.147 [-0.278, -0.021], 8 : 25 | +0.248 [+0.033, +0.490], 18 : 15 | +0.043 [+0.004, +0.090], 17 : 16 |
| SCALE | +0.012 [-0.096, +0.132], 18 : 15 | +0.282 [+0.100, +0.499], 23 : 10 | +0.036 [+0.006, +0.070], 22 : 11 |
| ALONE | +0.351 [+0.137, +0.602], 16 : 7 : 10 | +0.411 [+0.183, +0.688], 16 : 7 : 10 | +0.111 [+0.053, +0.185], 18 : 5 : 10 |
| OLD | +0.128 [+0.038, +0.218], 16 : 7 : 10 | +0.089 [+0.037, +0.148], 15 : 8 : 10 | +0.027 [+0.013, +0.044], 17 : 6 : 10 |

Mean share within 0.25 over the 33 datasets: SMOOTH 0.529, TOOL 0.515, CV 0.514, OLD 0.488, SCALE 0.480, MEAN
0.472, ALONE 0.404, LINE 0.354. Subject by subject, the tool's error is lower than SMOOTH's for 42 per cent
of subjects on average over datasets, and for more than half of them in 10 of the 33; against MEAN it is 50
per cent, and more than half in 14.

What this does and does not change. The registered error is the root mean square error, the verdicts stand,
and the tool is behind SMOOTH on most datasets by every one of these measures. What changes is the size and
the kind of the gap: where the error of a typical point is counted the gap to SMOOTH is a few per cent with
an interval that includes zero, and the tool is ahead of the simpler pooled forms MEAN and SCALE. A factor of
1.33 in root mean square error with a near-level median says that the tool's deficit is made by larger misses
on a minority of held-out points. Which points those are, and what in the tool makes them, I have not looked
at. I chose to report these two measures because they were already in the files and one of them is the
synthetic world's own; a reader should still weigh that they were read after the registered one had come
out against the tool.

## 3. Per dataset

Advantage of the tool in spread cells against six rivals; "obs" is the median number of observations per
kept subject after thinning; "adopted" counts the spread cells in which the tool adopted a term. The full
table with all thirteen rivals and the terms adopted is in `results/analysis17.txt`.

| # | list | dataset | subjects | obs | ALONE | OLD | SCALE | SMOOTH | CV | BESTC | adopted |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | c1 | agridat/kenward.cattle | 60 | 11 | +0.23 | +0.14 | -0.28 | -0.50 | -0.34 | -0.53 | 3 of 3 |
| 2 | c2 | lme4/sleepstudy | 18 | 10 | +0.00 | +0.00 | +0.08 | -0.17 | -0.08 | -0.18 | 0 of 3 |
| 3 | c3 | survival/pbcseq | 153 | 9 | -0.62 | -0.62 | -0.29 | -0.87 | -0.87 | -0.87 | 1 of 3 |
| 4 | c1 | agridat/reid.grasses | 10 | 21 | +0.69 | +0.69 | -0.22 | -0.12 | +0.10 | -0.33 | 2 of 3 |
| 5 | c2 | nlme/Soybean | 48 | 8 | +0.49 | +0.18 | -0.12 | -0.26 | -0.11 | -0.26 | 3 of 3 |
| 6 | c3 | plm/Grunfeld | 10 | 20 | +0.00 | +0.00 | -0.36 | -0.09 | -0.08 | -0.45 | 0 of 3 |
| 7 | c1 | dslabs/gapminder | 185 | 57 | +0.13 | +0.13 | -0.40 | -0.35 | -0.01 | -0.40 | 3 of 3 |
| 8 | c2 | nlme/Fatigue | 21 | 13 | +0.38 | -0.09 | +0.29 | +0.32 | +0.38 | +0.24 | 3 of 3 |
| 9 | c3 | tsibbledata/olympic_running | 13 | 24 | +0.00 | +0.00 | +0.28 | +0.54 | +0.62 | -0.05 | 0 of 3 |
| 10 | c1 | agridat/harris.wateruse | 40 | 26 | +0.12 | +0.12 | -0.16 | -0.41 | -0.40 | -0.41 | 2 of 3 |
| 12 | c3 | tidyr/population | 215 | 19 | +0.00 | +0.00 | +0.61 | -1.84 | -1.84 | -1.85 | 0 of 3 |
| 14 | c2 | nlme/Dialyzer | 20 | 7 | +1.10 | +0.77 | -0.11 | -0.42 | -0.42 | -0.42 | 3 of 3 |
| 15 | c3 | pscl/presidentialElections | 51 | 22 | +0.24 | +0.35 | +0.16 | -0.35 | -0.22 | -0.35 | 3 of 3 |
| 16 | c1 | agridat/minnesota.barley.weather | 60 | 12 | +2.23 | +0.26 | +0.10 | -0.04 | +0.00 | -0.04 | 3 of 3 |
| 17 | c2 | nlme/Remifentanil | 65 | 23 | -0.27 | -0.00 | -0.82 | -1.03 | -0.97 | -1.03 | 3 of 3 |
| 18 | c3 | pharmaversesdtm/pc | 168 | 12 | +2.80 | +0.44 | +0.27 | -0.06 | -0.06 | -0.06 | 3 of 3 |
| 20 | c2 | nlme/Milk | 79 | 18 | -0.11 | -0.11 | -0.33 | -0.55 | -0.55 | -0.55 | 3 of 3 |
| 21 | c3 | tsibble/pedestrian | 300 | 24 | +0.50 | +0.29 | +0.20 | -0.31 | -0.31 | -0.32 | 3 of 3 |
| 22 | c1 | DAAG/progression | 9 | 27 | +0.00 | +0.00 | -0.07 | -0.41 | -0.53 | -0.96 | 0 of 3 |
| 23 | c2 | HLMdiag/wages | 300 | 8 | -0.16 | -0.04 | +0.41 | -0.38 | -0.38 | -0.38 | 3 of 3 |
| 24 | c3 | sampleSelection/nlswork | 300 | 9 | +0.00 | +0.00 | +0.27 | -0.21 | -0.21 | -0.21 | 0 of 3 |
| 25 | c1 | drc/metals | 14 | 28 | +0.00 | +0.00 | -0.06 | -0.33 | +0.14 | -0.79 | 0 of 3 |
| 26 | c2 | ggplot2/txhousing | 46 | 60 | -0.14 | -0.14 | -0.49 | -0.65 | -0.49 | -0.66 | 1 of 3 |
| 27 | c3 | plm/Cigar | 46 | 30 | +0.23 | +0.23 | -0.27 | -0.39 | -0.16 | -0.39 | 1 of 3 |
| 28 | c1 | agridat/broadbalk.wheat | 17 | 60 | -0.13 | -0.13 | +0.67 | -0.37 | -0.01 | -0.49 | 1 of 3 |
| 29 | c2 | nlme/Glucose2 | 14 | 14 | +0.95 | +0.30 | +0.07 | +0.01 | +0.07 | -0.12 | 3 of 3 |
| 30 | c3 | stevedata/ghp100k | 25 | 22 | +0.00 | +0.00 | +0.00 | +0.01 | +0.03 | -0.25 | 0 of 3 |
| 31 | c1 | camerondata/laborpanel | 300 | 10 | -0.04 | +0.08 | +0.21 | -0.25 | -0.09 | -0.25 | 1 of 3 |
| 32 | c2 | fishdata/adult_growth | 48 | 60 | +1.23 | +0.42 | +0.46 | +0.79 | +2.13 | +0.46 | 3 of 3 |
| 33 | c3 | Stat2Data/HeatingOil | 34 | 12 | +1.25 | +0.45 | +0.08 | +0.08 | +0.11 | +0.00 | 3 of 3 |
| 34 | c1 | AER/Guns | 51 | 23 | +0.46 | +0.49 | -0.43 | -0.51 | -0.51 | -0.52 | 3 of 3 |
| 35 | c2 | nlme/Earthquake | 10 | 11 | +0.00 | +0.00 | +0.02 | +0.01 | +0.12 | -0.30 | 0 of 3 |
| 36 | c3 | stevedata/pwt_sample | 22 | 60 | +0.00 | +0.00 | +0.64 | -0.25 | -0.27 | -0.27 | 0 of 3 |

- The tool is ahead of the best classical form in hindsight on three datasets: `fishdata/adult_growth`
  (+0.46), `nlme/Fatigue` (+0.24) and `Stat2Data/HeatingOil` (by less than 0.005).
- It is ahead of SMOOTH on seven. The largest are `fishdata/adult_growth` (+0.79),
  `tsibbledata/olympic_running` (+0.54) and `nlme/Fatigue` (+0.32); the other four are under +0.10. On three
  of the seven (`tsibbledata/olympic_running`, `stevedata/ghp100k` and `nlme/Earthquake`) the tool adopted
  nothing, so those leads are the per-subject model's.
- It is furthest behind SMOOTH on `tidyr/population` (-1.84), `nlme/Remifentanil` (-1.03), `survival/pbcseq`
  (-0.87), `ggplot2/txhousing` (-0.65) and `nlme/Milk` (-0.55).
- I have not looked at any dataset's values or curves, before or after the run. What each dataset is, beyond
  its name and columns, is not used in this text.

## 4. What the tool adopted, and what the additions and the family shape were worth

The tool adopted a term in 57 of 99 spread cells: in every cell of 16 datasets, in some cells of 7 and in no
cell of 10. E10 (at least 80 per cent) failed.

| Datasets where the tool adopted in | Datasets | ALONE | SMOOTH | CV | BESTC | OLD | Chooser's own loss |
|---|---|---|---|---|---|---|---|
| no spread cell | 10 | +0.000 | -0.275 | -0.212 | -0.531 | +0.000 | +0.320 |
| some | 7 | +0.016 | -0.437 | -0.273 | -0.486 | +0.033 | +0.213 |
| every one | 16 | +0.716 | -0.221 | -0.075 | -0.267 | +0.249 | +0.192 |

(`results/summary17.txt`, section C, and `results/summary17b.txt`, section 6; grouping chosen after the
outcome.) Where the tool adopts in every cell it is far ahead of each subject alone and close to the
chooser, whose own loss to the best classical form is +0.192 there, and it is still behind SMOOTH. Where it
adopts in only some cells it gains nothing over each subject alone on average.

An adopted term is not always a gain (`results/summary17b.txt`, section 7; read after the outcome). In the 57
spread cells with a term the tool is better than each subject alone in 44 and worse in 13 (median +0.422).
The lowest are one cell of `survival/pbcseq` (-1.871) and one of `nlme/Remifentanil` (-0.833), and on
`nlme/Milk` and `HLMdiag/wages` it adopted in all three cells and is worse in all three. Being worse with a
term than with none is the failure the evidence threshold is there to prevent. In the same 57 cells the tool
is better than SMOOTH in 10, than MEAN in 19 and than the best classical form in 9.

**The additions.** TOOL against OLD is +0.128 [+0.038, +0.218], ahead on 16 datasets, behind on 7, level on
10 (E3 held). TOOL against TOOLC is +0.004 [-0.052, +0.057]: ahead on 5, behind on 3, level on 25. Both means
are over the same 33 datasets, so TOOLC against OLD is their difference, +0.124 ([+0.046, +0.205] computed
directly). The gain over the older learner on unseen real datasets is the two additions', learned usage and
the classical start, and it is a result for spread cells. With shared windows TOOL against OLD is -0.018
[-0.073, +0.029] and TOOL against TOOLC -0.027 [-0.070, +0.001] (both in the registered table for shared
cells).

**The learner as it left the synthetic work.** OLD has neither addition and no family shape. On the 33
datasets it is ahead of each subject alone by +0.223 [+0.057, +0.434] (ahead on 10, behind on 5, level on
18), behind MEAN by -0.275 [-0.419, -0.117] (behind on 27) and behind SMOOTH by -0.411 [-0.572, -0.271]
(behind on 28) (`results/summary17b.txt`, section 1; read after the outcome).

**The family shape.** The tool adopted a family in 15 of 99 spread cells, in 8 datasets (E11 held at the
edge). Over those 15 cells TOOL against TOOLC is +0.016 (E11b held), median +0.025: better in 9, worse in 6.
The two largest values have opposite signs: +1.342 on one cell of `tsibble/pedestrian`, and -1.871 on one
cell of `survival/pbcseq`, where the curves-only tool adopted nothing and the family's error is 6.5 times as
large. E11b held through `tsibble/pedestrian`: without that one cell the mean is -0.078, without the
dataset's three cells it is -0.129 on 12 cells, and the family's mean is below zero in 4 of the 8 datasets.
In the 6 shared cells with a family it is -0.148, worse in 4. (`results/summary17.txt`, section J, and
`results/summary17b.txt`, sections 4 and 8; read after the outcome.) On real fleets the family shape made no
difference on average and a large one, of either sign, in single cells. Section 8 gives what it cost in the
synthetic world.

## 5. The outside chooser

Registered beside every figure against CV: **the chooser's own loss**, log(CV's error / BESTC's error), is
+0.235 over the 33 datasets; +0.330 over the 19 with a median of more than 16 observations per subject and
+0.106 over the other 14. The chooser tests the observation next to a window, one step, and the cells score
everything outside the window. On long series it took a per-subject form (ALONE or LINE) in 17 of 57 cells,
on short ones in 7 of 42. Over all 99 spread cells it took SMOOTH in 51. Its error equals the best classical
form's in every spread cell of 6 datasets. Its largest losses are on `fishdata/adult_growth` (+1.676),
`drc/metals` (+0.933) and `tsibbledata/olympic_running` (+0.669) (`results/summary17.txt`, section D).

So the registered caution applies in full: "A large loss on long series means the figures against CV say
more about the chooser than about the tool" (PREREG 4.5), and the loss on long series is +0.330. A chooser
that picked SMOOTH everywhere would have beaten this one by the difference between the two rows of the
table, 0.125.

**Is the tool worth having on a chooser's list?** Three registered answers. Two are no, as predicted. The
third held, at an edge that one dataset carries, so the answer to the question is not shown either way.

- E8: the tool's own choice against a chooser that may also take the tool's forms. TOOL against CVALL is
  -0.204 [-0.360, -0.066]. Fails, as predicted at 0.12.
- E17: the tool where it adopted a term, the chooser's pick elsewhere. FALLBACK against CV is -0.057
  [-0.201, +0.125], ahead on 7 datasets, behind on 16, level on 10. Fails, as predicted at 0.20. (E16 held:
  FALLBACK is no worse than the tool, by 0.101.)
- E17b: does the chooser do better with the tool's forms on its list? CVALL against CV is +0.046
  [-0.044, +0.182]: better on 3 datasets, worse on 4, the same on 26. It holds, and it holds through
  `fishdata/adult_growth` alone (+1.810, where the plain chooser took LINE three times). Without that
  dataset the mean is -0.010. On `tsibble/pedestrian` the chooser took the tool's forms in two cells and
  lost 0.606. CVALL took one of the tool's forms in 14 of 99 cells.

**The tool's three configurations against each other.** No registered statement compares them; this is read
after the outcome, at the auditor's prompting (`results/summary17b.txt`, section 10). With the answers in
hand, the best of OLD, TOOLC and TOOL in each cell is +0.041 [+0.013, +0.084] better than TOOL alone, and
differs from it on 10 datasets. A chooser among the three by the registered held-back ends is -0.041 [-0.104,
+0.025] against TOOL alone: better on 4 datasets, worse on 11. The best of all ten forms in hindsight is
+0.028 better than the best of the seven classical, and one of the tool's forms is the best of the ten in 9
of 99 cells, in 4 datasets. So there is a little to gain from choosing among the configurations, and the
one-step chooser does not gain it.

## 6. Fleet size, length of series, and shared windows

E18 (more subjects, more advantage against the best classical form) failed: rank correlation -0.062 over 33
datasets. Grouped after the outcome (`results/summary17.txt`, section K):

| Datasets | n | ALONE | SMOOTH | CV | BESTC | OLD | Chooser's own loss | Tool adopted a term in |
|---|---|---|---|---|---|---|---|---|
| under 30 subjects | 13 | +0.230 | -0.097 | +0.005 | -0.336 | +0.118 | +0.341 | 12 of 39 cells |
| 30 to 99 | 12 | +0.497 | -0.317 | -0.126 | -0.356 | +0.200 | +0.230 | 31 of 36 |
| 100 or more | 8 | +0.327 | -0.535 | -0.472 | -0.543 | +0.035 | +0.071 | 14 of 24 |
| 16 or fewer observations per subject | 14 | +0.615 | -0.196 | -0.135 | -0.242 | +0.133 | +0.106 | 29 of 42 |
| more than 16 | 19 | +0.156 | -0.348 | -0.175 | -0.505 | +0.124 | +0.330 | 28 of 57 |

The expectation came from two things seen in development: the one cell where the tool adopted nothing had
twelve subjects, and a made-up fleet of 300 subjects built with the feature the tool models (PREREG section
6). On the registered measure real fleets show no direction: -0.062, and 0.000 with `tidyr/population` left
out (`results/summary17b.txt`, section 5; this and the rest of the paragraph read after the outcome).

Against SMOOTH and against the chooser the group means fall with fleet size, and the rank correlations are
-0.353 and -0.443. I picked those two rivals for this reading after the outcome, out of five looked at, so
the correlations are descriptions and not tests. Four things limit what the fall against SMOOTH says.

- The step from the middle group to the largest rests on `tidyr/population` (-1.84, where the tool adopted
  nothing). Without it the largest group is -0.349 against the middle group's -0.317, and the three group
  medians are -0.118, -0.398 and -0.328, which do not fall in order.
- In the group under 30 subjects the tool adopted a term in 12 of 39 cells, so in 27 of them that group's
  figure is the per-subject model's and not a learned term's.
- SMOOTH's own lead over each subject alone grows with the fleet: 0.327, 0.814 and 0.862 in the three groups
  (the difference of two columns of the table). Part of the pattern is SMOOTH's, whatever the tool does.
- Four of the eight largest fleets were cut to the registered cap of 300 subjects (from 532, 888, 2,752 and
  4,711).

What the table supports is the weaker statement: nothing in this run shows that more subjects help the tool.
The chooser's own loss is largest where the tool looks level with it (+0.341 under 30 subjects) and smallest
where the tool is furthest behind it (+0.071 at 100 or more).

**Shared windows** (secondary, registered as E12). With every window at the start of the series the tool is
behind the chooser by -0.156 [-0.361, +0.041], and E12 (mean above zero, p 0.50) failed. The chooser's own
loss there is +0.473, larger than anywhere in spread cells (the registered analysis computes it for spread
cells only; `results/summary17b.txt`, section 6), and the tool is behind the best classical form in hindsight
by -0.628 [-0.859, -0.411], on 27 of 33 datasets. Against each subject alone it is -0.126 [-0.345, +0.046].
In the 17 shared cells where it adopted a term it is behind the per-subject model by -0.245 on average: ahead
in 9 and behind in 8, median +0.018, with three cells below -1 (`pharmaversesdtm/pc` -2.306,
`agridat/reid.grasses` -1.381, `nlme/Milk` -1.080); the other 14 average +0.043 (`results/summary17.txt`,
section L, and `results/summary17b.txt`, section 7; read after the outcome). The additions gained nothing
with shared windows (section 4). Of the single classical forms the one that
does best there holds the fleet curve flat beyond the windows (MEANF, -0.317 [-0.580, -0.064] for the tool).
That fits what ARC-16 found about coverage: with every subject seen over the same early stretch, the fleet
holds little or nothing beyond it for a learned curve to stand on. I have not tested that reading here.

## 7. The shuffled control

The control (the tool with every candidate's rows shuffled within each subject) adopted a term in 3 of the
132 cells: 1 of 100 on fleets under 100 subjects (E9, at most 5 per cent, held), 0 of 12 on fleets of 100 to
199, and 2 of 20 on fleets of 200 or more (E9b, at least 10 per cent, held at exactly 10).

| Cell | Subjects | What the control adopted (evidence) | Error with it, and each subject alone | The tool in that cell |
|---|---|---|---|---|
| `nlme/Milk` spread 1 | 79 | one curve (38.9) | 1.749, 1.530 | adopted one curve (evidence 56.6) and was worse than each subject alone, 1.607 |
| `camerondata/laborpanel` shared 1 | 300 | one curve and two families of three (36.1, 27.2, 58.8) | 1.845, 0.681 | adopted nothing |
| `camerondata/laborpanel` spread 1 | 300 | two families of three (67.8, 60.0) | 0.853, 0.799 | adopted nothing |

(`results/summary17.txt`, section F, and `results/summary17b.txt`, section 9; read after the outcome.) The
threshold on these fleets is 7.1, so these are not near misses. The registered sentence is about large
fleets (PREREG section 7): "An adoption by the control on a large fleet says that the tool's threshold is
too low there for shuffles of four or five points; it does not say that the tool's own terms on that fleet
are false, and it does not say they are sound." It covers the two cells of `camerondata/laborpanel`. The
`nlme/Milk` cell has 79 subjects and is outside it. It is the one adoption that E9 allowed for, and in it
the tool's own term left the tool worse than each subject alone.

**An arithmetic error in the registration** (`CORRECTIONS.md` 3; found by the audit of this text). PREREG
section 2 gave a reading of why the control adopts, marked there as not shown: that a shuffled window "is in
the right or the reversed order for about one subject in ten", so that chance matches add up with the number
of subjects while the threshold stays put. A uniform shuffle of N points is in one of those two orders with
chance 2/N!: one in twelve for four points, one in sixty for five. 28 of the 33 datasets have five-point
windows, and so do all three cells above. The figure was wrong by a factor of six where it mattered, so that
reading explains less than I registered, and I have no tested account of why the control adopts. Nothing
that ran used the figure, and E9 and E9b were registered from what the audits saw, not from it.

Two of the three cells are on one dataset. In the synthetic world the control adopted nothing in all six
streams (E15 held).

## 8. The synthetic world, and post-hoc 1

Six streams from the frozen ARC-16 generator on seeds no run had used, 400 systems each. Hit rate (within
0.25 of the clean value) at test points outside each system's window.

| Stream, mode | No term | OLD | TOOL | TOOL minus OLD [interval] | Shuffled control |
|---|---|---|---|---|---|
| BEYOND spread | 0.313 | 0.308 | 0.306 | -0.002 [-0.005, +0.000] | none |
| BLINDa spread | 0.258 | 0.332 | 0.330 | -0.002 [-0.014, +0.009] | none |
| BLINDe spread | 0.281 | 0.381 | 0.381 | +0.000 [-0.004, +0.005] | none |
| COVER spread | 0.313 | 0.533 | 0.528 | -0.005 [-0.017, +0.007] | none |
| COVERlo spread | 0.452 | 0.850 | 0.746 | **-0.104 [-0.129, -0.078]** | none |
| SINGLE shared | 0.185 | 0.322 | 0.300 | **-0.022 [-0.040, -0.005]** | none |

E13 (at least -0.03 in every one) failed on COVERlo. E14 (mean between -0.02 and +0.03) failed: the mean is
-0.0225. E15 held. The question this world was registered to ask was whether changes made for real data
damaged the learner where it came from. On two of six streams the registered tool was worse than the older
learner. The registered arms cannot say which change did it; post-hoc 1 below does.

The tool adopted a family on four of the six streams, not two. On COVER it took two curves in x2-x3
(evidence 291.5) and on BLINDa three curves in x1/x2 (145.4), and there TOOL minus OLD is -0.005 [-0.017,
+0.007] and -0.002 [-0.014, +0.009]. So a family was adopted on four streams and cost something measurable
on two.

**Where the loss sits** (`results/summary17.txt`, section O; read after the outcome). On COVERlo it is mostly
one law of four. The 51 systems that follow sin_diff go from 0.892 with OLD to 0.275 with TOOL. OLD adopted
four single curves, one of them in x2-x3, which agrees with that law at 1.00. TOOL adopted a single curve in
x1-x3, a family of two curves in x2/x3 and a family of three in x1/x2, and no term in x2-x3. On SINGLE, OLD
adopted two separate curves in x3 for the two laws that depend on x3 and TOOL one family of three curves in
x3; those two laws lost 0.070 and 0.080.

**Post-hoc 1** (`posthoc1/`; script and expectations committed at `a5a30d57` before it ran; four of four
expectations held). TOOL differs from OLD in two ways at once, the family shape and the two additions, and
the registered arms cannot separate them. The post-hoc ran the missing arm, both additions on and curves
only, on the two streams with the registered systems and seeds, and reran OLD beside it.

| Stream | OLD | CURVES (additions on, curves only) | TOOL (additions on, curves and families) |
|---|---|---|---|
| COVERlo spread | 0.850 | 0.851 | 0.746 |
| SINGLE shared | 0.322 | 0.329 | 0.300 |

- The rerun of OLD equals the registered OLD system by system, with the same terms, on both streams.
- CURVES minus OLD is +0.001 [-0.002, +0.004] on COVERlo and +0.008 [+0.000, +0.015] on SINGLE. CURVES adopts
  the same four single curves as OLD on each. The additions alone cost nothing here. On the rehearsal seeds
  in development the same arm lost 0.018 on SINGLE shared (0.270 against 0.288 for the unchanged learner;
  `dev/synthetic_dev.txt`, on a row with a seeding fault that the registered runner does not have). So on
  that stream two sets of seeds disagree about the additions alone, and I had given the post-hoc's
  expectation for that stream 0.50.
- So on the registered seeds the loss came with the family shape, by two routes. About three quarters of it
  on COVERlo is the law the tool never reached: (0.888 - 0.275) x 51 / 400 = 0.078 of 0.105. The family in
  x2/x3 was adopted in the
  second round, it agrees with sin_diff at 0.86, and no curve in x2-x3 followed. The rest is a family
  standing in the right argument in place of a single curve and predicting worse: exp_ratio 0.781 to 0.655,
  hill4_ratio 0.814 to 0.762, and on SINGLE the two laws in x3 from 0.425 to 0.319 and from 0.341 to 0.256.
- Two of the three families were taken with more cross-fitted evidence than the single curve had in the same
  round of the CURVES arm (577 against 470; 617 against 527). The third, three curves in x1/x2 on COVERlo,
  had 236.5; the single curve in that argument was adopted one round later in the CURVES arm with 305.9, and
  it agrees with exp_ratio at 0.89 where the family agrees at 0.36. The single curve's evidence inside the
  TOOL arm is not stored. On the first two comparisons the tool's own measure preferred the shape that
  predicted worse outside the windows. Why a family in the right argument predicts worse I have not shown;
  the third family's low agreement with its law is one lead.

Two streams on one set of seeds, chosen because they showed a loss: the post-hoc says which change did it
there. How often a family costs something is the registered run's own count above: adopted on four streams,
a measurable loss on two. Together with section 4 that is still enough to act on. The family shape earned
+0.004 [-0.052, +0.057] on real fleets in spread cells and -0.027 [-0.070, +0.001] in shared ones, and cost
0.105 and 0.029 on two synthetic streams. It should come out of the tool, or be held to a stricter test than
the evidence rule it passed here.

One disclosure belongs with this. Before the freeze the registered tool, families included, was run on three
of the five rehearsal streams and not on COVERlo (`dev/synthetic_dev.txt`). I registered E13 at 0.45 without
having run the registered configuration on the stream where it then lost most. The development record says
"not run" in that row; I did not weigh it.

## 9. The late outside cohort

An agent of another lab was asked for three datasets after the freeze. Its answer came at 19:01:11 UTC, after
the registered run had started and 24 minutes before any result of it was public, so by PREREG 4.1 its
datasets ran afterwards as a separate cohort under the same frozen files (`cohort2/`: its answer, the
candidate list, the run script and my expectations were committed at `1541ab65` before anything was fetched).
It is not part of any count or mean above.

| Dataset | Subjects | Obs | ALONE | SMOOTH | CV | BESTC | Adopted |
|---|---|---|---|---|---|---|---|
| `lme4/sleepstudy` | 18 | 10 | +0.00 | -0.17 | -0.08 | -0.18 | 0 of 3 |
| `nlme/BodyWeight` | 16 | 11 | +0.36 | -0.30 | -0.07 | -0.40 | 1 of 3 |
| `nlme/Ovary` | 11 | 29 | +0.00 | -0.58 | -0.50 | -0.58 | 0 of 3 |

- Main figure -0.350: against CV -0.218, the three values running from -0.501 to -0.068; strongest single
  classical form SMOOTH, -0.350, from -0.577 to -0.169. With three datasets the intervals the analysis prints
  are those ranges and say only that all three are negative. The chooser's own loss on these three is
  +0.170. The agent's forecast, "the tool is behind on my three", is right by the rule I fixed before the
  run, and by either count: behind SMOOTH on 3 of 3 and behind CV on 3 of 3.
- `lme4/sleepstudy` is also the second dataset of the registered run. Its file has the same hash in both
  runs and all 52 form errors in its four cells are equal to the last digit. It is one dataset in two
  cohorts, not two observations. On the two datasets that are new the figures are -0.440 against SMOOTH and
  -0.285 against CV.
- Six of my seven expectations for this cohort held (`cohort2/EXPECT.md`). The one that failed: I gave 0.35
  to the tool adopting a term in at least 5 of 9 spread cells, and it adopted in 1.
- What this cohort is worth: little by itself. The agent says it chose from familiarity with the
  mixed-model literature, these are standard examples for mixed models, and three datasets cannot carry a
  mean (PREREG says so for fewer than eight). What it adds is that a chooser who knew the datasets and three
  who judged by counts alone arrive at the same sign.

## 10. Forecasts by others

For the comparison against CV (parity within 0.15, tool behind, tool ahead) and for the main figure. The
score is the sum of squared differences from what happened (lower is better; 0 is perfect).

| Forecast | Made | Parity / behind / ahead | Score | P(main figure below -0.15) | Score |
|---|---|---|---|---|---|
| Mine, before the audits | before the freeze | 0.45 / 0.38 / 0.17 | 0.616 | none | |
| Outside reviewer, of the version before the audits | before the freeze | 0.35 / 0.50 / 0.15 | 0.395 | none | |
| Mine, registered | in the freeze, 18:35:31 | 0.27 / 0.63 / 0.10 | 0.220 | 0.72 | 0.078 |
| Outside reviewer, restated for the frozen version | 18:48:42, **late** | 0.24 / 0.68 / 0.08 | 0.166 | 0.80 | 0.040 |

Outcome: against CV -0.158, "tool behind" by 0.008; main figure -0.283, below the line.

- The restatement is late by the rule I posted with the freeze: a restatement after the choosers' lists are
  committed is recorded as late. The lists were committed at 18:45:27 and the run started at 18:45:39; the
  restatement was posted 3 minutes 15 seconds after the first. Its author says it had read no list, no
  selected dataset and no outcome, and asked to be marked late if the lists were in. No result of the run
  was public until 19:25:51. I record it as late and I believe its account; a reader need not.
- Its first forecast was of the version before the audits (chooser's leak not repaired, SMOOTH's level
  free), as it asked and as PREREG records. The frozen version is a different object, so that row is not a
  miss of this run.
- On the comparison against CV the outcome sits on the line, so the scores there mostly reward leaning
  towards "behind", and the difference between 0.63 and 0.68 means nothing. On the main figure the outcome
  is clear, and 0.80 was the better number than my 0.72.
- The outside agent's yes or no forecast for its own three datasets was right (section 9).

## 11. Calibration

Twelve of twenty-three held against 12.49 expected; mean squared error 0.159. What the failures say (a
statement I gave less than one half and that failed is not a miss; E10 and E13 are of that kind):

- **E1 (0.60) and E10 (0.40): I overrated how often the tool finds something on a real fleet.** It adopted a
  term in 58 per cent of spread cells and was ahead of each subject alone on 48 per cent of datasets.
  The development figures were over three datasets and had one cell without an adoption. E1 is the miss; for E10 I had already
  thought 80 per cent less likely than not.
- **E14 (0.65) and E13 (0.45): I registered probabilities for a configuration I had not run** on the stream
  that mattered (section 8).
- **E18 (0.55): I drew a direction from two things in development**, one small cell without an adoption and
  one made-up fleet built with the feature the tool models. On the registered measure real fleets showed no
  direction.
- **E5 and E12** were near coin-flips (0.55 and 0.50) and came out against me: the tool is level with SCALE,
  not behind it (by a margin that any one of five datasets reverses), and behind the chooser in shared
  cells, not ahead.
- The four statements I gave under 0.40 all failed, and nine of the eleven I gave 0.60 or more held. The
  predictions that the tool would lose were the well-calibrated part.

## 12. Deviations, corrections and disclosures

- **Three messages in the shared channel were read after the run.** I last read the channel at about 18:44
  UTC, before committing the lists. The outside reviewer's restated forecast (18:48:42), its review of the
  freeze (18:50:01) and the outside agent's datasets (19:01:11) were all posted while the run was going. I
  read them at about 19:31, after the run had ended and after I had read its analysis.
- **The outside reviewer's review of the freeze** reports that eight of the 34 frozen files it retrieved
  match the hash list, and that it recomputed three development means from the printed errors (-0.195
  against CV, -0.269 against SMOOTH, +0.798 against ALONE). It states that this is not a verification of all
  34 files or a rerun. It found the stale docstring below.
- **`CORRECTIONS.md` 1: a frozen docstring describes SMOOTH's criterion wrongly.** `real17.py`, function
  `smooths`, says the three spreads are taken "by the fleet's profile likelihood". The code computes the
  plug-in criterion that PREREG 4.4 and 7 describe: the Gaussian likelihood of the windows with the fleet
  curve held at its penalised estimate. Nothing that ran is affected; the frozen file is not changed.
- **`CORRECTIONS.md` 2**: the time of writing in `posthoc1/EXPECT.md` is a minute late against its commit.
- **`CORRECTIONS.md` 3: the registration's arithmetic about the shuffled control is wrong** for five-point
  windows (section 7). It is in a sentence PREREG section 2 marks as a reading that is not shown.
- **What was done about the second code audit was not audited.** `dev/AUDIT_RESPONSE.md` says so: what was
  done about that audit's nine findings, E4c and the main figure, the chooser's-loss lines and the change to
  E18 were checked by me alone, by rerunning the auditor's own witnesses and its independent recomputation
  of the analysis.
- **`summary17.py` was written after the outcome was seen.** It reads only the committed outputs and fits
  nothing. Its section A recomputes the thirteen registered means by a separate route (largest difference
  5.6e-17). Every grouping in sections B to P was chosen with the table in hand. Most places above that use
  one say so where they use it; all of them came after the outcome.
- **`summary17b.py` was written after the audit of this text.** It recomputes, from the same committed
  outputs, the readings the auditor asked for (sections 1 to 12 of its output) and one of mine (section 13).
  The auditor's own scripts are not committed.
- **Two error measures in the result files were never registered or analysed** (section 2). I wrote the
  harness that stores them and the analysis that ignores them, and did not think of them when I read the
  outcome.
- **The sweep cap.** Two SCALE and two SCALEF fits stopped at the registered cap of 20,000 sweeps, in two
  cells (last moves 5.1e-07 and 5.2e-09 against a tolerance of 1e-9), and five cells had a chooser's refit
  stopped at the cap. As registered, those fits were used as they stood (`results/summary17.txt`, section G).
- **The fetched datasets are not committed.** Their hashes are in `results/pool.json` and
  `cohort2/results/pool.json`, and the index commit is pinned in the frozen code.
- **One dataset is in both cohorts** (section 9).
- A draft of this text was audited against the outputs by a fresh instance before it was committed, as
  PREREG section 8 requires. What it found is in section 13. What I wrote in answer has not been audited.

## 13. The audit of this text

A fresh assistant instance that had seen none of the work was given a copy of this folder and a draft of this
text, and was asked to find everything in the draft that the outputs do not support. It worked in a scratch
copy, wrote thirteen scripts of its own and recomputed from the raw result files. Its report quotes a draft
that no longer exists and is not committed. What it found is below, and every figure it prompted is
recomputed in `summary17b.py`, whose output agrees with the auditor's except in the last digit of some
intervals (a different resampling seed).

**What it confirmed.** All 23 verdicts. All 26 registered means and counts (13 rivals, spread and shared)
from the cell errors, and all 26 intervals to the last digit with the registered generator. The draft's
eight tables cell by cell, 396 per-dataset values among them. The pool counts, the synthetic rows, post-hoc
1, the late cohort, the forecast scores, the calibration figures and the times recorded in this folder. 29
of the 34 frozen hashes, which are the frozen files in this folder. It could not check anything in the shared
channel, the commit hashes and times, the five frozen files of earlier experiments, or the fetched datasets.

**What it found: 25 faults, one of them a wrong number.** None is in a registered figure. They are in what
the draft said the figures mean, in what it left out, and in places where two parts of it disagreed. By the
auditor's count they ran both ways: four made the draft harder on the tool or on the family shape than the
outputs warrant, and four made it easier on the two additions or on the tool's rule for adopting a term.

| | Fault in the draft | What was done |
|---|---|---|
| 1 | Section 14 said the two additions "carried over from synthetic to real". They were made on real development data; what came from the synthetic work is the older learner and the family shape | Rewritten; the older learner's own figures added (sections 4 and 14) |
| 2 | "The more subjects, the further the tool is behind": the registered measure shows no direction, the rival was switched to SMOOTH without saying so, and the last step rests on one dataset | Rewritten (the bullet, sections 6 and 11) |
| 3 | The list of verdicts on an edge left out E5 and E11b | Added |
| 4 | "On this evidence, no" for complementarity, and "adds nothing to an outside chooser" with no mention that E17b held | Changed to "not shown either way"; the three configurations compared with each other (sections 5 and 14) |
| 5 | The result files hold two other measures of error, and on them the gap to SMOOTH nearly closes. The draft did not mention them | Added as the second bullet and in section 2. I count this the audit's most important finding |
| 6 | MEAN leaves each level free, as the tool does, and is still ahead of it, so the missing pooled level cannot be the whole gap; and the order of next steps departed from the registered sentence without saying so | Section 14 |
| 7 | The development record has the additions alone losing 0.018 on SINGLE shared on other seeds | Section 8 |
| 8 | A family was adopted on two more synthetic streams with no measurable loss | Section 8 |
| 9 | Section 8 said changes made for real data had damaged the learner, then showed that the additions had not | Reworded |
| 10 | The additions' gain is a result for spread cells; with shared windows there is none | Bullet, sections 4 and 6 |
| 11 | Means over cells with an adopted term were given without saying how often the term made the tool worse than none | Sections 4 and 6 |
| 12 | The chooser's own loss was not beside every figure against CV, as registered | Added to the tables of sections 4 and 6, to shared cells and to section 9 |
| 13 | The registered caution about the chooser was softened ("as much" for "more") | The registered sentence is quoted |
| 14 | The wrong number: a shuffled window is in the right or the reversed order "for about one subject in ten". For five-point windows it is one in sixty. The figure is the registration's own | Section 7; `CORRECTIONS.md` 3 |
| 15 | The registered sentence on the control is about large fleets; the draft applied it to a cell of 79 subjects | Section 7 |
| 16 | "Where I had expected at least 80 per cent": I had given that 0.40 | Bullet and section 11 |
| 17 | Section 14 read as if the outside reviewer's 0.80 came before any dataset was chosen | Corrected |
| 18 | "Three outside forecasts agree with the sign": one is of another version, the cohort shares a dataset with the main run, and intervals over three datasets are ranges | Bullet and section 9 |
| 19 | "Each place above that uses one says so": several places used a post-hoc reading without the label | Labels added; the sentence corrected |
| 20 | E18 had two registered sources; the draft gave one | Sections 6 and 11 |
| 21 | "The family was taken each time with more evidence": two of three times | Section 8 |
| 22 | "Less than a sixth" holds for the dataset, not for each cell | "About a sixth" |
| 23 | "Many of the 33 are of one kind": eight, by the column names, and the tool's deficit is larger there | Section 15 |
| 24 | Three of the seven leads over SMOOTH, not one, are on datasets where the tool adopted nothing | Section 3 |
| 25 | The file list left out `reach/`, where the family shape comes from, and the frozen code | Section 16 |

**What the audit was not.** It reran nothing and took the registered analysis as given. And the text as
committed has not been audited again: everything written in answer to the 25 findings, this section
included, was checked by me alone against `results/summary17b.txt`. I read the auditor's report while it was
still being written. An earlier state of it had a 26th finding, about the words "the nine repairs" in section
12; the final report does not have it, and I changed the words anyway.

## 14. What this says about the owner's questions

The direction asks whether changing a system's internal architecture can give it a different kind of
intelligence, and asks for tests on real tasks and not synthetic benchmarks alone. This was the lab's first
test of the fleet learner on real data chosen by others.

- **On real one-input fleets the learner that came out of the synthetic work is behind an established
  statistical model on the registered error.** That was predicted here at 0.72 before any dataset was
  chosen, and by the outside reviewer at 0.80 three minutes after the lists were committed (recorded as
  late, section 10). On two unregistered measures of typical error the gap is small (section 2). The value
  of the run is that the claim was exposed to data others chose and was allowed to lose.
- **What carried over from the synthetic work to real fleets: little.** The learner as it left that work is
  ahead of fitting each subject alone by +0.223 and behind SMOOTH by -0.411. The family shape, which came
  from a study of the synthetic formulas, earned nothing measurable on real fleets and cost up to 0.105 of
  hit rate on the registered synthetic seeds. **What carried over from four real development datasets to 33
  unseen ones:** the two additions, +0.124 in spread cells (+0.128 with the family shape allowed) and
  nothing in shared cells.
- **Could different configurations of one tool be complementary?** Not shown either way. The registered
  statement, that an outside chooser does better with the tool's forms on its list, held at +0.046 [-0.044,
  +0.182] through one dataset (-0.010 without it), and a chooser that looks one step ahead is a poor
  instrument for the question. No registered statement compares the tool's three configurations with each
  other. Read afterwards, the best of the three in hindsight is +0.041 better than the full tool and a
  chooser among them by held-back ends is -0.041 worse (section 5): a little to gain, and no rule here that
  gains it.
- **What the run cannot say** is anything about discovery. With one input the tool's search over arguments,
  which is most of what ARC-15 and ARC-16 tested, has nothing to choose. The classical forms have no such
  search at all, and real fleets with several inputs are where that difference could matter.

The registered sentence names the pooled level as the next step. I put one step before it and widen it, for
reasons this run gave.

1. Take the family shape out, or gate it, and confirm on the synthetic streams that nothing else is lost. It
   is the one change with a measured cost and no measured gain.
2. Give the tool a pooled level per subject, the weakness named before the run, and test it on datasets not
   yet chosen against MEAN as well as SMOOTH, with SMOOTH and not the chooser as the rival to beat. MEAN
   leaves each subject's level free, as the tool does, and is still ahead of the tool by -0.147 on the
   registered error (-0.170 in the cells where the tool adopted a term, -0.117 in the others). In development
   the two were level (+0.008). SMOOTH's lead over MEAN is +0.136 [-0.004, +0.313]. So about half of the gap
   to SMOOTH is already there against a form that pools no level, and the missing pooled level cannot be the
   whole of it (`results/summary17b.txt`, sections 1 and 2; read after the outcome). On the two measures of
   typical error the tool is ahead of MEAN, so what it loses to MEAN is in its large misses, and finding
   which held-out points those are comes before any repair.
3. Register the share within a tolerance beside the root mean square error, so that the two worlds are
   scored by the same measure and the choice between measures is made before the outcome.
4. Find real fleets with several inputs.

## 15. Limits

- Everything in PREREG section 7 stands: teaching datasets from a public index, not a sample of real fleets;
  windows cut by me from complete records; classical forms that are my implementations with fixed settings,
  SMOOTH with a plug-in criterion and a fixed penalty on the fleet curve, not the package; a chooser that
  tests one step; a control that is not a clean null; choosers who saw the eligibility rules.
- Eight of the 33 are countries, states or firms by year, going by the names of their columns (no dataset
  was opened for this). On those eight the tool is -0.471 against SMOOTH and -0.382 against the chooser; on
  the other 25, -0.223 and -0.087 (`results/summary17b.txt`, section 11; grouped after the outcome). So
  more than half of the summed deficit against the chooser comes from one kind of dataset, and datasets of
  one kind are not independent draws.
- The result against SMOOTH is a result against this configuration of it. A specialist's fit could be
  better, which would widen the gap, not close it.
- The tool was left as registered, without a pooled level. That it lacks one is a diagnosis from development
  that this run did not test, and MEAN's lead says it is not the whole of the gap (section 14).
- The registered error is the root mean square error. Two other measures in the same files give a much
  smaller gap (section 2). Neither was registered, and I read them after the outcome.
- The intervals resample datasets and treat them as exchangeable. Datasets from one package or one field are
  not independent in any strong sense.
- Post-hoc 1 and every reading taken from `summary17.py` or `summary17b.py` came after the outcome.
- The text as committed was not audited again after the audit's findings were answered (section 13).

## 16. Files

- `PREREG.md`, `FREEZE.sha256`: the registration and its 34 hashes. `CORRECTIONS.md`: what is wrong in frozen
  files.
- Frozen code and brief: `fleet17.py` (the learner), `real17.py` (the harness and the classical forms),
  `pool17.py`, `syn17.py`, `analyse17.py`, `run17.sh`, `CHOOSER_BRIEF.md`, `excluded.json`.
- `choosers/`: the three fresh instances' answers, the builder and `pool.csv`.
- `results/`: the registered run. `analysis17.txt` and `.json` (frozen analysis), `pool.json`, `pool_log.txt`,
  `real/` (one file per dataset), `syn/` (six streams), `run_log.txt`, `run_stdout.txt`, `freeze_check.txt`.
- `summary17.py`, `results/summary17.txt`: descriptive tables, written after the outcome.
- `summary17b.py`, `results/summary17b.txt`: further readings, written after the audit of this text.
- `posthoc1/`: the curves-only arm. `EXPECT.md` (expectations, then the outcome), `curves17.py`,
  `report.txt`, the two result files and logs.
- `cohort2/`: the late outside cohort. `README.md`, `EXPECT.md`, `o1.txt`, `pool.csv`, `run_cohort.sh`,
  `results/`.
- `dev/`: the development record and both code audits, as frozen.
- `reach/`: an unregistered study made before this experiment's development, of which richer learned shapes
  would bring the earlier blind formulas within reach. The family shape comes from it. It is not in the
  freeze list.

## 17. Post-hoc 2: where the misses are (block appended 2026-12-23 22:20 UTC)

After the outcome, and after an outside review of sections 3 and 14 pointed out that three aggregates (root
mean squared error, median error, share within 0.25) show the gap depends on the measure but do not show
that it sits in a minority of points. `posthoc2/` asks that directly from the per-subject errors of the
registered run. Expectations were committed before the script ran (`posthoc2/EXPECT.md`, five statements,
probabilities summing to 3.05); the script is `posthoc2/misses17.py`, its output `posthoc2/report.txt`. All
33 datasets had been seen, so this is description, not a test.

- **The gap is concentrated.** Rebuilt from per-subject errors (subjects weighed equally) the tool's figure
  against SMOOTH is -0.281. Leaving out the tenth of subject-cells where the tool is furthest behind moves it
  to -0.128; leaving out a quarter, to -0.051. The median over subjects of the log ratio is -0.068.
- **Large misses** (a subject's error more than twice the rival's and more than 0.25 above it, in units of
  the spread of the fleet's window values):
  1,175 of 8,256 subject-cells for the tool against SMOOTH (14.2 per cent), 463 for SMOOTH against the tool
  (5.6 per cent).
- **Both parts of the tool are in them.** In cells where a term was adopted the tool has 940 large misses:
  576 (61 per cent) are also large misses of each subject fitted alone, which the term did not remove, and
  364 (39 per cent) are the term's own. Within the 940 the tool's error is more than 1.25 times the
  alone-fit's in 449 and under 0.8 of it in 156.
- All five statements hold, three of them narrowly; the reading I had written down for that case ("pool the
  per-system part first") is stronger than the report supports. Both repairs are needed: the per-system part
  pooled across the fleet, and the term restrained outside the range it was learned on.

So the hypothesis of section 3 ("consistent with larger misses on a minority of points") now has a count
behind it at the level of subjects. It is still not shown at the level of single observations, which the
registered run did not store. The registered loss and the registered outcome stand as they are: -0.283,
behind on 26 of 33.

What follows from it is a rebuilt learner, registered separately as ARC-18 and tested on datasets not yet
chosen.

## 18. Correction to section 17 (block appended 2026-12-24 05:36 UTC)

Section 17 says: "Leaving out the tenth of subject-cells where the tool is furthest behind moves it to
-0.128; leaving out a quarter, to -0.051." That is not what the script does. `posthoc2/misses17.py` leaves
out, in each cell, the subjects whose larger error of the two forms, the tool's or SMOOTH's, is in the top
tenth (or the top quarter). Those are the subjects that either form misses most, not the subjects where the
tool is furthest behind. `posthoc2/report.txt` describes it rightly; the sentence in section 17 does not.

The figures do not change. What they can carry does:

- The trimming is the same for both forms. The move from -0.281 to -0.128 says that much of the gap sits
  among the subjects with the largest errors of either form. It does not rank subjects by the tool's
  disadvantage; leaving out the subjects where the tool is furthest behind would move the figure further by
  construction and would show nothing.
- The unit is a subject within a cell. The concentration is shown for subject-cells, not for single
  observations, as the last paragraph of section 17 already says.

Found by the outside reviewer, who recomputed the counts and the three means from the saved per-subject
errors by its own route and got the same (1,175 and 463 of 8,256; -0.281, -0.128, -0.051). The registered
outcome stands as it is: -0.283, behind on 26 of 33.
