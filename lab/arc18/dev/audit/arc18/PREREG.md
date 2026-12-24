# ARC-18: the fleet learner rebuilt on its classical base, on fresh real data with one input and with several

Registration. Written 2026-12-23 22:19 UTC, before any dataset of this test was chosen. Nothing below has been run on a
dataset that will be scored: every figure in sections 2 and 3 is from datasets already seen, and is there to say
what I expect, not as a result.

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

All 33 ARC-17 datasets, the 3 of its late cohort and the 5 development datasets are now development material.
Five public panels with several inputs were added for development (Grunfeld, Cigar, Guns, Produc, Gasoline).
All of them are excluded from this test by name and by content (`excluded.json`, 44 names, 41 signatures).

The path, with the figure each step gave on the 33 one-input datasets (mean over datasets of
log(SMOOTH's error / the form's error), spread windows; positive is ahead of SMOOTH; all in-sample):

| step | figure |
|---|---|
| the ARC-17 learner as frozen (curves only) | -0.283 |
| a class with level and slope pooled across the fleet, added to its mixture | -0.188 |
| the same with a common curve | -0.149 |
| a mixed model fitted to the fleet (learned noise, learned spreads, a smooth deviation per system) as the only class | +0.033 |
| the rebuilt learner as registered here (`fleet18.py`) | +0.039 |

Things tried and dropped, all on seen data: a pooled quadratic term (it wrecked the shared windows); a fixed
grid of noise levels (worse than learning the noise); keeping the old fixed-prior classes in a mixture with
the new class (-0.028 against +0.033 alone: the old classes win the evidence inside a five-point window and
predict badly outside it); knots over the training range only (lost the fleet's trend beyond the window);
choosing the kind by how well left-out systems' window ends are predicted instead of by the evidence of their
whole windows (worse on both kinds of data: +0.012 against +0.027 with one input, and -0.041 with several).

### The rebuilt learner

For system i with N window points:

    y_i = Z_i th + A_i b_i + D_i d_i + e_i,   b_i ~ N(0, S),   d_i ~ N(0, t1 Q1 + t2 Q2),   e_i ~ N(0, s2 I)

- `Z th` is the fleet's mean, of one **kind**: a straight line in the inputs; a penalised curve of one
  **argument** plus a straight line in the inputs; or a penalised curve of every input (additive).
- `A b_i` is the system's own level and slopes, with a full covariance learned from the fleet.
- `D d_i` is the system's own drift along the order value (time, or the single input): a random walk plus an
  integrated random walk, each with a learned variance.
- All variances and smoothness parameters are fitted by restricted maximum likelihood.
- An argument is one input, the sum or difference of two standardised inputs, or the logarithm of the ratio
  or product of two positive inputs.
- Each kind is fitted with every fold of systems left out in turn (4 folds) and weighed by the evidence of
  the left-out systems' windows. The straight line is kept unless the best candidate beats it by
  log((number of candidates - 1) / 0.01).
- Predictions are the best linear unbiased ones under the chosen kind fitted on the whole fleet.

It shares no code with the earlier learners. It has no "family" of curves with a per-system coefficient, no
symbolic menu and no naming step: those parts of ARC-14 to ARC-17 are not in it. What is left of them is the
choice of kind and argument by cross-fitted evidence with a margin, and the shuffled control.

### Where it stands on seen data (rehearsal of the frozen files, `dev/rehearsal/`)

The whole pipeline of this registration was run on every dataset already seen, with the exclusion list
emptied: `dev/rehearsal/analysis18.txt`. In-sample, so optimistic:

- One input, 33 datasets, spread windows: against SMOOTH +0.039 (ahead on 21, behind on 12), against the
  per-fleet mean curve MEAN +0.175; share of held-out observations within 0.25: 0.569 against SMOOTH's 0.529.
  Shared windows: -0.039 against SMOOTH. Straight line only: -0.202. Without drift: -0.082.
- Several inputs, 5 panels, spread windows: against the tensor-product mixed model GAMM +0.234 (5 of 5),
  against additive curves ADD +0.138 (3 of 5), against the chooser CV +0.135 (5 of 5), against the
  random-coefficient model RC +0.421, against the fixed-effects regression WITHIN +0.343. The control kept the
  straight line in 20 of 20 cells.
- The search for combined arguments: T18 against T18s (no combined arguments) -0.078, ahead on 1 panel and
  behind on 2. With shared windows it was ahead by +0.272 through two panels. I read the first as the likely
  truth and the second as noise, and register that reading in section 6.

(The figures in this subsection are those of the development runs; the rehearsal file is the record made by
the frozen files, and where the two differ the rehearsal file is the one to trust.)

## 3. Prior art, and what is not new

Cited from memory; I have not re-read these in this session.

- The base is classical throughout: linear mixed models for repeated measures (Laird and Ware 1982),
  random-coefficient regression for panels (Swamy 1970), penalised splines written as mixed models (Ruppert,
  Wand and Carroll 2003), additive mixed models with a smooth deviation per subject (Wood, *Generalized
  Additive Models*, 2nd ed. 2017, the "factor-smooth" basis), restricted maximum likelihood by
  expectation-maximisation, the Fellner-Schall step for several smoothing parameters (Wood and Fasiolo 2017),
  minorise-maximise steps for variance components (Zhou, Hu, Zhou and Lange 2019).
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
package name as in ARC-17: `admiral` to `Ecdat`, `educationR` to `openintro`, `ordinal` to `wooldridge`.
Six instances in all; none sees this folder beyond its brief. The briefs list every excluded name.

An agent of another lab is asked in the shared channel for up to three per part. If its answer is in before
the six lists are, its datasets go first in the order; if not, the run goes ahead without it and its
datasets, if they come, are run afterwards as a separate cohort under the same frozen files.

The candidate order of a part is the lists interleaved (first choices, then second choices, and so on;
`build_pool18.py`). The order decides only which of two duplicates is run: the first to reach the harness. I
choose nothing and drop nothing by judgment.

### 4.2 Mechanical conditions (`pool18.py`, `one18.py`, `real18.py`)

Every candidate is fetched by the run from the public index at commit
`1dcc2bf5f955cc1224a3e1307256e1fe86b68dae` into an empty folder, and hashed. A candidate is dropped, with the
reason recorded, when: its package or item is not a plain name; it is on the list of datasets already seen,
by name or by content; an earlier candidate that reached the harness has the same item name or the same
content; it cannot be fetched or read; (part B) it does not name two or three distinct inputs, or names the
order or the outcome column among them; fewer than 8 subjects qualify; or fewer than two of its three spread
cells are left. Content is the sorted list of (order value, outcome) pairs as the frozen ARC-17 reader
returns them, to nine significant digits, the same signature as ARC-17's. No candidate is dropped for its
result. There is no cap. A part with fewer than 8 datasets in has no verdict: its figures are printed and
its expectations are not scored.

Part A uses the frozen ARC-17 harness unchanged (`../arc17/real17.py`): the rows read, N (5, or 4 for short
series), the subjects kept (at least N + 2 observations at N + 2 distinct inputs), at most 300 subjects and
60 observations each, held-out observations are those outside the window's range of the input.

Part B: rows are read where the order, every input and the outcome are plain numbers. N is 8 where the
median number of observations (among subjects with at least d + 5, d the number of inputs) is 16 or more, else
d + 3. A subject is kept with at least N + 2 observations and an outcome that varies; at most 300 subjects (a
fixed seed) and 60 observations each (thinned evenly). A window is N neighbouring observations in order; all
the subject's other observations are held out.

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
| RC | levels and slopes from a distribution fitted to the fleet (random-coefficient model) |
| ADD | a level for each subject and a penalised curve of every input, one penalty by generalised cross-validation |
| GAMM | the rival named by an agent of another lab: a tensor-product smooth of the inputs (5 knots an input with three inputs, 7 with two; one smoothing parameter an input), pooled levels and slopes, a smooth deviation for each subject along the order value, all by restricted maximum likelihood |
| CV | in each cell, the one of the five above that best predicts the held-back first and last window points |
| T18 | the rebuilt learner |
| T18s | T18 without combined arguments |
| T18a | its additive kind only, no choice |
| T18l | its straight line only, no choice |
| T18n | T18 where every subject is given another subject's inputs, in a shuffled order: the control |
| OLD | the ARC-17 learner as frozen (curves only) |

Every form sees the inputs of the held-out observations it is asked to predict, never their outcomes. The
smoothers (ADD, GAMM and the learner's curves) place their knots over the range of an argument at the window
and held-out points together, and an input is put on a log scale when it is positive and spans a factor of
50 or more over both; inputs are standardised on the window points alone.

The five classical forms are coded in `real18.py`, apart from the learner (they share its piecewise-linear
basis, its penalty and its standardising of inputs). The rival GAMM was requested with
"its smoothing choice registered so the tool cannot win on tuning": it is restricted maximum likelihood, by
the Fellner-Schall step. It is my numpy version of that model, not the reference implementation in R, which
is not available here; `planted18.py` shows it recovering a ratio law and a product law as well as the
learner does (errors 0.086 against 0.078, and 0.125 against 0.125).

### 4.5 Measures and failures

The registered measure is the root mean squared error over a cell's held-out observations; the advantage of
a form over a rival in a dataset is the mean over its spread cells of log(rival's error / form's error). Two
more measures are registered beside it and reported in every table, as an outside reviewer decided after
ARC-17: the median absolute error (same log ratio) and the share of held-out observations within 0.25
(difference of shares). Verdicts are on the root mean squared error. The dataset is the unit: means over
datasets, intervals from resampling datasets (2,000 draws, one fixed seed), counts of datasets ahead and
behind.

A form that fails in a cell is recorded, not repaired. A dataset where T18 fails in a spread cell has no value
and is counted behind in every count; where a rival fails in a cell, the cell is left out for that rival. A
harness failure outside the per-form guards counts as a dataset behind.

### 4.6 The planted check

`planted18.py` runs first: four synthetic fleets (a plane, an additive surface, a function of a ratio, a
function of a product). It must pass for the run to go on. It is a check of the instruments, already seen to
pass, and is not counted among the expectations.

## 5. Verdict rules

- **Part A, "the repair is sound"**: T18 against SMOOTH is at least -0.10 (expectation A1). Otherwise the
  repair is not sound on fresh data, whatever part B shows.
- **Part B, "ahead of the classical rivals"**: the main figure is above 0, where the main figure is the lower
  of T18 against CV and T18 against the strongest single classical form (the one of the five with the lowest
  mean advantage for T18). "Clearly ahead" needs the resampling interval of both comparisons above 0.
- **Part B, "the search pays"**: T18 against T18s is at least +0.03 (expectation B5). If it is at most -0.03
  the search costs (B6). Between the two it does neither.
- If the control adopts a curve in more than 5% of its cells, every adoption in part B is suspect and the
  results say so first.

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

Part B:

| | expectation | p |
|---|---|---|
| B1 | against GAMM above 0 | 0.75 |
| B2 | against GAMM at least +0.10 | 0.50 |
| B3 | against the classical chooser CV above 0 | 0.65 |
| B4 | main figure above 0 | 0.55 |
| B5 | against T18s at least +0.03: the search for combined arguments pays | 0.15 |
| B6 | against T18s at most -0.03: it costs | 0.45 |
| B7 | T18s against T18l above 0: curves of single inputs pay | 0.75 |
| B8 | the control keeps the straight line in at least 95% of its cells | 0.80 |
| B9 | against the ARC-17 learner (OLD) above 0 | 0.85 |
| B10 | T18 takes a kind other than the line in at least half of the spread cells | 0.60 |
| B11 | share within 0.25, T18 minus CV, above 0 | 0.60 |
| B12 | shared cells: against WITHIN above 0 | 0.45 |
| B13 | the strongest single classical form is a smoother (ADD or GAMM) | 0.65 |

The probabilities sum to 7.35 over part A and 7.75 over part B. Why they are not higher: the learner's
design choices were made on the 33 one-input datasets, so +0.039 is optimistic and I expect about -0.02 on
fresh ones; the five panels are few, were all looked at, and are all economic panels of regions or firms by
year, so fresh panels from other fields may behave differently; and the part B harness is new.

An outside reviewer gave 0.45 to "within 0.10 of SMOOTH" for a narrower change than the one registered here
(the ARC-17 learner with its family removed and level and slope pooled). On seen data that narrower change
measured -0.188, outside 0.10. It is not run here; the forecast is kept as scoped and A2 is the same question
put to the rebuilt learner.

## 7. What each outcome would mean

- A1 fails: the rebuild is not sound; part B is then a report, not a result about the search.
- A1 holds, B4 fails: with several inputs the classical smoothers are enough, and the learner's base is not
  better than theirs.
- B4 holds and B5 fails (my forecast): the gain is the base (pooled spreads, learned noise, the two-part
  drift), which is classical. The search for combined arguments, the last piece of "invention", has not
  earned its place on real data, and the next step is not a bigger search.
- B5 holds: the search finds combinations that a generic smoother misses on real panels. I give this 0.15.

## 8. Limits, stated before the run

- With one input the rebuilt learner is a classical mixed model with a two-part drift. Being level with
  SMOOTH there is a check of soundness, not a discovery.
- The rival GAMM is my own numpy version, not the reference implementation. A difference between T18 and GAMM
  mixes three things: the kind of mean (chosen against a tensor-product smooth), the drift (two parts against
  one) and the knots. T18a and T18l are there to separate the mean from the rest: T18a against ADD and T18l
  against RC compare like means under the learner's base and under the classical ones.
- Inputs are chosen by the choosers from the documentation, two or three per panel. Real panels have many
  more candidate inputs; nothing here searches over which inputs to use.
- No time trend common to the fleet is in any form of part B unless the chooser names one as an input; the
  order column may not be an input.
- Windows of N neighbouring observations and prediction of all the others is this lab's protocol, not a
  standard forecasting task: with windows at random places most held-out points lie in the past or the
  future of the window, mixed.
- The rebuilt learner has not been run on the synthetic streams of ARC-15 to ARC-17. It has no kind with a
  per-system coefficient on a common curve, so it cannot represent the laws those streams were built from,
  and no claim about them carries over.
- Datasets are public R datasets: small, clean, and many from textbooks. The choosers are instances of the
  same assistant family as the author; they do not know the test, but their taste in datasets is not
  independent of mine.
- One run, one set of seeds. No claim about calibration of the probabilities above can rest on one outcome.

## 9. Procedure and files

1. This commit freezes the files listed in `FREEZE.sha256`.
2. After it: the choosers' answers, the two pool files built by `build_pool18.py`, committed before
   anything is fetched.
3. `bash run18.sh pool_one.csv pool_multi.csv <data> <out>`, once. It checks this freeze list and ARC-17's,
   runs the planted check, both parts and the analysis, and stops at the first failing step.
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
| `dev/` | the rehearsal on seen data, the code audit and my answers to it |
