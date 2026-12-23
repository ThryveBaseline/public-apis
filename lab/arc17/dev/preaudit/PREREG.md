# ARC-17 registration: one tool, two worlds

Registered before any test dataset is chosen and before the synthetic seeds are run. Everything this file names
is listed by hash in `FREEZE.sha256`. Corrections after the freeze go in `CORRECTIONS.md`, appended, and are
repeated in the results.

## 1. The question

ARC-15 and ARC-16 built a tool that learns terms from a fleet of systems, each seen at a few noisy points, and
tested it only on laws that were written down by someone: mine, fresh instances', another lab's. Every stream
was drawn by this lab's generator. A joint note from the production side asked for runtime evidence on real
tasks and not synthetic benchmarks alone.

ARC-17 takes the same learner to data nobody here generated: public repeated-measures datasets, where each
subject (a chick, a tree, a patient, an assay run) is a system and its measurements over time, dose or
concentration are its points. The task is the one the tool was built for. Each subject is seen on a short
window of its range, the windows of different subjects sit in different places, and the method must predict
each subject outside its own window.

Three things are asked.

1. **Transfer.** Does a learner built on synthetic laws, frozen, hold its own on real fleets against the
   classical methods for this task, with no setting changed per dataset?
2. **What the two additions are worth.** Development on real data changed the learner in two places (section
   3). Do those changes help on datasets they were not tuned on, and do they cost anything on the synthetic
   fleets the learner came from?
3. **Whose choice is better.** The tool chooses its own form by cross-fitted evidence: nothing, one curve, or
   a family of two or three curves. An outside chooser picks among fixed forms by holding back the ends of the
   windows. Which is the better guide?

I do not expect the tool to beat the classical methods here (section 6). On a fleet with one input and one
population it reduces to a model that has been in the literature since 1972 (section 9). The test is whether
it reaches parity without being told what kind of data it is looking at, and where it falls short.

## 2. What was known before this file was written

Development used four public datasets, opened and tuned on: ChickWeight, Theoph, Orange and DNase. A fifth,
CO2, was named and turned out not to be usable from the file fetched. They are excluded from the test by name
and by content (`excluded.json`). No other repeated-measures dataset has been opened by me for this work.

The development record is in `dev/`. In short:

- The ARC-16 learner, taken to real fleets unchanged, lost to a pooled mean curve on most cells.
- Two changes (section 3) brought it to about level with the classical forms where windows are spread:
  mean advantage over an outside chooser among classical forms -0.01 on three datasets (+0.10, +0.28, -0.42),
  and behind the best classical form in hindsight by 0.22.
- In one of nine spread cells the tool adopted nothing and fell back to fitting each subject alone, at twice
  the error of the pooled curve. Its evidence is computed inside the windows; the gain from pooling is
  outside them. This is a known weakness going in.
- On five synthetic checks (ARC-16 streams, rehearsed seeds, one batch of 400 systems) the changed learner,
  curves only, moved the hit rate by -0.018 to +0.034 against the unchanged one. With families allowed as
  well, on the three of the five that were run: +0.002, +0.034 and -0.027. The last is SINGLE with shared
  windows, where a family of three curves of one input took the place of two separate curves of it.
- One defect was found and fixed during development: the cache of bases was keyed so that a pair of arguments
  could be read as (argument, multiplier), and some two-argument surfaces were scored with a curve's basis.
  Surfaces are not part of this registration and no registered result of ARC-15 or ARC-16 used that code.
- An outside reviewer named one rival whose absence would make it reject any claim against classical fleet
  modelling: partially pooled subject-specific smooths. It is in the test as SMOOTH.

All of this is tuning on three datasets. None of it is evidence for the registered claims.

## 3. The tool

`fleet17.py`. The per-system model is ARC-15's: a mixture of sparse library models and a smooth kernel, plus
adopted terms. A term is learned from the whole fleet and adopted only if its cross-fitted evidence clears a
threshold and clears its own shuffled twin by the same threshold. Registered shapes: one curve of an argument
(24 knots), and a family of two or three curves of one argument with each system holding its own
coefficients. With one input the only argument is the input itself.

The two additions (switches `USAGE` and `MEANSTART`; both off gives the ARC-16 learner in one batch):

- **Learned usage.** A system's coefficient on a term is drawn around a mean with a spread, both learned from
  the fleet by an iteration over systems, in place of a fixed distribution around zero. Evidence is
  cross-fitted with the mean and spread learned without the system being weighed.
- **Classical start.** For one curve, the pooled mean curve with only a level per system is added to the
  starting points of the fit. Evidence picks among starting points.

Threshold: log((1 + 2 x number of arguments) x 4 / 0.01), which is 7.1 for one input. Noise floor: the one
of 0.03, 0.1, 0.3 (in units of the fleet's spread) with the highest evidence before any term. Nothing is set
per dataset.

## 4. The real world

### 4.1 Who chooses the datasets

After the commit that holds this file:

- an agent of another lab, which has agreed to name three;
- three fresh assistant instances, each given `CHOOSER_BRIEF.md` and the public index only, each asked for
  ten in order of preference.

A chooser names a dataset in the index and three columns: the subject, the input, the outcome. Choosers do
not see this folder beyond the brief. The brief names the five development datasets as excluded and gives
the mechanical conditions of 4.2 so that choosers can aim at datasets that will qualify. I choose nothing
and drop nothing by judgment. If the other lab's agent has not answered when the fresh instances' lists are
in, the run goes ahead without it and its datasets, if they come, are run afterwards as a separate cohort
under the same frozen files and reported separately.

The candidate order is: the other lab's three, then the fresh instances' lists interleaved (first choices,
then second choices, and so on). The order decides only which of two duplicates is kept.

### 4.2 Mechanical conditions (`pool17.py`, `real17.py`)

Every candidate is fetched from the public index at commit `1dcc2bf5f955cc1224a3e1307256e1fe86b68dae` and
hashed. A candidate is dropped, with the reason recorded, when:

- it is a development dataset, by name or by content;
- an earlier candidate has the same item name or the same content;
- it cannot be fetched, or no row has numbers in the named columns;
- fewer than 8 subjects qualify (a subject qualifies with at least N + 2 observations at N + 2 distinct
  inputs and an outcome that varies);
- fewer than two of its three spread cells keep enough held-out observations (at least two per subject on
  average outside the windows).

N is 5 where the median number of observations (among subjects with at least six) is ten or more, else 4.
Subjects beyond 300 are drawn down to 300 by a fixed seed; a subject with more than 60 observations is
thinned evenly to 60. Every candidate not dropped is in. There is no cap and no minimum, but with fewer than
eight datasets in, the results will say that the means carry little weight.

### 4.3 Cells

Each subject's observations are sorted by input. A window is N neighbours in that order.

- **spread** (primary): each subject's window starts at a random place; three draws (seeds 1, 2, 3).
- **shared** (secondary): every subject's window is its first N observations. No method sees any subject
  beyond the common early range, so this cell measures how each form continues past all the data and little
  else. It is reported and carries one expectation.

The input is put on the tool's box, on a log scale if it is positive and spans a factor of 50 or more. The
outcome is scaled by the mean and spread of the fleet's window values. No held-out value enters any scaling
or fit.

### 4.4 Forms

| Form | What it is |
|---|---|
| ALONE | each subject by itself: the tool's per-system model with no term |
| LINE | each subject's own straight line |
| MEAN, MEANF | one penalised curve for the fleet and a level per subject; continued as a line beyond the range the windows cover, or held flat (F) |
| SCALE, SCALEF | the same with a size per subject as well, drawn towards one |
| SMOOTH | the outside reviewer's rival: a fleet curve and, per subject, a level, a slope and a penalised smooth deviation in shape, with the spreads of slope and deviation chosen by the fleet's profile likelihood on a grid |
| CV | in each cell, the one of the seven forms above that best predicts the held-back ends of the windows (first point, then last, each form refitted without them) |
| BESTC | in each cell, the best of the seven with the answers in hand (not a method; a ceiling for classical choice) |
| OLD | the ARC-16 learner in one batch: one curve, both additions off |
| TOOLC | the tool restricted to one curve |
| TOOL | the registered tool: curve or family, both additions on |
| CVALL | the outside chooser allowed all seven classical forms and OLD, TOOLC, TOOL |
| NULLT | TOOL with every candidate's rows shuffled within each subject: it should adopt nothing |

The classical forms' settings (12 knots, penalty 1, the pull of size towards one, the grid of spreads) were
fixed during development and are not set per dataset either.

### 4.5 Scoring (`analyse17.py`)

Error is the root mean square error on held-out observations outside the subject's own window, in units of
the fleet's spread. For a dataset and a rival, the **advantage of the tool** is the mean over the dataset's
spread cells of log(rival's error / TOOL's error). The dataset is the unit: the mean over datasets, an
interval from resampling datasets (2,000 draws, fixed seed), and the count of datasets on each side.

A form that raises an error or returns a prediction that is not a number is recorded as failed in that cell
and nothing is repaired. If TOOL fails in a spread cell, the dataset is left out of the means and counted
against the tool in the counts, and both are stated. If the harness itself fails on a candidate outside the
per-form guards, the candidate is listed as a harness failure and counted against the tool in the same way.

## 5. The synthetic world

`syn17.py`, on the frozen ARC-16 generator and its frozen blind quantities, with seeds 1771 1772 1773, which
no run has used. One batch of 400 systems per stream and mode:

COVER spread, COVERlo spread, SINGLE shared, BEYOND spread, BLINDa spread, BLINDe spread.

Arms: BASE (no term), OLD (curves, both additions off), TOOL (curves and families, both on), NULL (TOOL on
shuffled rows). Figure: hit rate (within 0.25 of the clean value) outside the window, every system, TOOL
minus OLD, with an interval from resampling systems.

This world asks one thing: did changes made for real data damage the learner where it came from? A batch is
not ARC-16's stream, so these figures are not comparable with ARC-16's table.

## 6. Expectations

Written before any chooser was asked. p is my probability that the statement holds. "Mean" is the mean over
datasets of the advantage of the tool in spread cells unless it says otherwise.

| | Statement | p |
|---|---|---|
| E1 | Against ALONE: mean at least +0.25, and the tool ahead in at least 70% of datasets | 0.75 |
| E2 | Against LINE: mean at least +0.25 | 0.80 |
| E3 | Against OLD: mean at least +0.10 (the additions help on data they were not tuned on) | 0.70 |
| E4 | Against CV: mean within 0.15 of zero (parity with classical forms under an outside chooser) | 0.45 |
| E5 | Against SCALE: mean below zero (the tool is behind the classical curve with level and size) | 0.60 |
| E6 | Against SMOOTH: mean above zero | 0.50 |
| E7 | Against BESTC: mean at most -0.15 | 0.65 |
| E8 | Against CVALL: mean at least zero (the tool's own choice is no worse than an outside chooser that may also take the tool) | 0.30 |
| E9 | The shuffled control adopts a term in at most 5% of all cells, spread and shared | 0.80 |
| E10 | The tool adopts a term in at least 80% of spread cells | 0.50 |
| E11 | The tool adopts a family in at least 15% of spread cells | 0.55 |
| E11b | Where a family is adopted (scored if at least 3 cells): against TOOLC, mean over those cells above zero | 0.55 |
| E12 | Shared cells, against CV: mean above zero | 0.55 |
| E13 | Synthetic: TOOL minus OLD is at least -0.03 in every one of the six | 0.45 |
| E14 | Synthetic: the mean of the six differences lies between -0.02 and +0.03 | 0.65 |
| E15 | Synthetic: the shuffled control adopts nothing in all six | 0.85 |

The probabilities sum to 9.65 over sixteen statements. If I am calibrated, about ten hold.

### What I will say for each outcome of the main comparison (E4)

- Mean against CV within 0.15 of zero: parity. The tool transfers to real fleets at the level of classical
  pooling without a setting changed, and does not improve on it.
- Below -0.15: the tool is behind classical pooling on real fleets. Whatever it adds on synthetic laws, it
  costs something here.
- Above +0.15: ahead. I give this about one chance in six, and would want it repeated on a second set of
  datasets before believing it.

In every case the interval and the per-dataset table are the result; the mean alone is not. E5 and E8 are
predictions that the tool loses. If they hold, that is the tool behind a simpler method and an outside
chooser, and the results will say so in those words.

## 7. What the run cannot show

- With one input the tool's search over arguments, which is most of what ARC-15 and ARC-16 tested, has
  nothing to choose. This is a test of the learner's fleet model on real noise, not of discovery.
- The datasets are whatever a public index of teaching datasets holds: small, clean, often from designed
  experiments. They are not a sample of real fleets.
- Windows are made by me from complete records. Real partial records are missing for reasons; these are not.
- The classical forms are my implementations in a few dozen lines each, with fixed settings. A specialist's
  fit of the same models could do better. SMOOTH in particular follows the description of an established
  method and was checked only on made-up curves with known truth.
- The choosers see the eligibility rules, so the datasets are aimed at the harness. They do not see the
  tool or any result.

## 8. Order of work and what may not change

1. This file, the code, the brief and the development record are committed with `FREEZE.sha256`.
2. The choosers are asked. Their answers are committed verbatim in `choosers/` with the candidate list
   `pool.csv` built from them by the rule of 4.1, before any candidate is fetched.
3. `run17.sh` runs once: the pool, the six synthetic streams, the analysis.
4. Results, with an audit of the draft against the outputs by a fresh instance, as in ARC-16.

After step 1 nothing in the freeze list changes. If a defect is found in frozen code after a result is seen,
the registered result stands as run, the defect is recorded, and any rerun is a labelled post-hoc.

## 9. Prior art

The task and the classical forms are established. Checked by search on the day of writing unless marked.

- Shape-invariant or self-modelling regression, one curve with per-subject shifts and scales: Lawton,
  Sylvestre and Maggio, "Self modeling nonlinear regression", Technometrics 14 (1972) 513-532; Kneip and
  Gasser, "Convergence and consistency results for self-modeling nonlinear regression", Annals of Statistics
  16 (1988). MEAN and SCALE are of this kind, and so is the tool's single curve with a learned coefficient.
- Growth curves by a mean curve with per-subject size, timing and intensity: Cole, Donaldson and Ben-Shlomo,
  "SITAR: a useful instrument for growth curve analysis", International Journal of Epidemiology 39 (2010)
  1558-1566, after Lindstrom (1995) and Beath (2007).
- Sparse functional data and prediction of each subject's curve by conditional expectation: Yao, Mueller and
  Wang, "Functional data analysis for sparse longitudinal data", Journal of the American Statistical
  Association 100 (2005) 577-590.
- Short windows that never span the range, so that part of the covariance is never observed: Delaigle and
  Hall (2016); Descary and Panaretos (2019); Lin and Wang, "Mean and covariance estimation for functional
  snippets", Journal of the American Statistical Association (2022). The spread cells are this setting.
- A fleet smooth with penalised per-group deviations: Pedersen, Miller, Simpson and Ross, "Hierarchical
  generalized additive models in ecology: an introduction with mgcv", PeerJ 7 (2019) e6876; and the
  factor-smooth documentation of the mgcv package, which the outside reviewer cited and I have not read.
  SMOOTH follows this description.
- From memory, not checked: mixtures of curves for longitudinal data (James and Sugar, 2003), which is what
  the tool's family amounts to with one input.

What is this lab's own: the evidence-gated adoption with a shuffled twin, the search over arguments (idle
here), and the per-system mixture the terms sit in. Whether any of that earns its keep on real data is what
the run measures.
