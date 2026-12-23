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
3. **Whose choice is better.** The tool chooses its own form by cross-fitted evidence: nothing, curves, or
   families of two or three curves. An outside chooser picks among fixed forms by holding back the ends of the
   windows. Which is the better guide, and does the outside chooser do better with the tool on its list?
   A second audit showed that this chooser can itself be a weak rival (section 2), so the main figure is taken
   against the stronger of two rivals: the chooser, and the single classical form that does best (4.5).

I expect the tool to lose to classical partial pooling here (section 6). On a fleet with one input and one
population it reduces to a model that has been in the literature since 1972 (section 9), and an audit of this
registration (section 2) showed that my first comparison had flattered it. The test is how far behind it is
without being told what kind of data it is looking at, where, and whether it adds anything beside the
classical forms.

## 2. What was known before this file was written

Development used four public datasets, opened and tuned on: ChickWeight, Theoph, Orange and DNase. A fifth,
CO2, was named and turned out not to be usable from the file fetched. They are excluded from the test by name
and by content (`excluded.json`). No other repeated-measures dataset has been opened by me for this work.

The development record is in `dev/`. In short:

- The ARC-16 learner, taken to real fleets unchanged, lost to a pooled mean curve on most cells.
- Two changes (section 3) improved it: against the unchanged learner +0.38 on three datasets, all three
  ahead. Before the audit below I read the result as level with the classical forms where windows are
  spread: -0.01 against an outside chooser among them (+0.10, +0.28, -0.42).
- A fresh instance then audited the staged code (`dev/AUDIT.md`, eighteen findings, each with a computed
  witness; `dev/AUDIT_RESPONSE.md` says what was done about each; the files as audited are in
  `dev/preaudit/`). Three findings changed the figures. The first two had favoured the tool; the third
  had favoured two of its rivals:
  1. The outside chooser's refits "without the held-back ends" used a noise floor and an outcome scaling
     computed with them. Repaired, its pick changed in 2 of 12 cells, both times to a better form.
  2. SMOOTH left each subject's level free. The method it follows pools the level like the slope and the
     shape. With the level's spread chosen by the same likelihood its error fell in 11 of 12 cells.
  3. MEAN and SCALE were stopped after 30 alternating sweeps, short of their own fit. They now run to it,
     and their error rose in 9 of 12 cells: stopping early had held the levels near zero, which is a crude
     pooling of the level.
- With the three repaired, the tool is behind the outside chooser on all three development datasets:
  -0.19, -0.16, -0.24 (mean -0.20), behind SMOOTH by -0.27 (0 of 3 ahead), and behind the best classical
  form in hindsight by the same -0.27. Against fitting each subject alone it is ahead by +0.80. With shared
  windows it is ahead of the chooser by +0.07 (2 of 3).
- A second fresh instance then audited the repairs (`dev/AUDIT2.md`, nine findings; answers in
  `dev/AUDIT_RESPONSE.md`). It found no leak in any repair and reproduced the development record line for
  line. Its code findings were repaired: a test for a constant window that missed some constants, a sweep
  cap that could be reached unrecorded, one expectation computed as a difference of means, a pool file that
  was not checked. No figure on the development datasets moved (156 of 156 errors and picks identical).
- Its main finding is about the design. The outside chooser tests each form on the observation next to a
  window; the cells score everything outside it. On a made-up fleet seen at 24 and 60 observations per
  subject the chooser took a per-subject form in 5 of 6 cells, at 1.3 to 6.8 times the best classical
  error, and at 24 observations the tool's advantage against the chooser was +1.50 where it was +0.20
  against the best classical form. On a second made-up shape the chooser kept to pooled forms in 9 of 9
  cells. So a figure against the chooser alone can flatter the tool on long series. The development datasets
  have 11 to 16 observations per subject and do not show it: the chooser's loss against the best classical
  form in hindsight is +0.07 there. The chooser stays a registered rival, its own loss is reported, and
  the main figure no longer rests on it alone (4.5, E4c). On the development datasets the main figure is
  -0.27: the strongest single classical form there is SMOOTH.
- The cause I take from this, not yet tested: the tool pools a term's coefficient across the fleet but leaves
  each subject's level free. A fleet whose levels are alike gives a pooled level, and with it the fleet's
  curve from one subject to the next, which the tool cannot use.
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
  modelling: partially pooled subject-specific smooths. It is in the test as SMOOTH. The reviewer accepted
  the family as first described to it (level free); the audit's repair makes it stronger, and closer to the
  method named.
- The audit also found that the shuffled control is not silent on large fleets. On made-up fleets of 300
  subjects it adopted a term in 17 of 56 runs with only the tool's own seed changed; on fleets of 12 to 100
  subjects in 0 of 72. In single runs of its 26 made-up files the control adopted in 2 of the 95 cells
  where it ran: one on 300 subjects, where the error rose by a tenth (0.576 to 0.633), and one on 12
  subjects, where it fell (2.454 to 2.327). The second audit saw it adopt in 2 of 15 cells on made-up
  fleets of 12 subjects whose series start flat, with the error more than doubled in one (2.145 to 4.892).
  My reading, not shown: a window of four or five points shuffled is in the right or the reversed order for
  about one subject in ten, a subject may use a term with either sign, and the per-system model with no term
  fits real curves badly, so such chance matches carry evidence that adds up with the number of subjects
  while the threshold stays put. The control and the twin are both such shuffles. Nothing was changed for
  this; it is registered as found (E9, E9b, section 7).

All of this is tuning on three datasets. None of it is evidence for the registered claims.

## 3. The tool

`fleet17.py`. The per-system model is ARC-15's: a mixture of sparse library models and a smooth kernel, plus
adopted terms. A term is learned from the whole fleet and adopted only if its cross-fitted evidence clears a
threshold and clears its own shuffled twin by the same threshold. Registered shapes: one curve of an argument
(24 knots), and a family of two or three curves of one argument with each system holding its own
coefficients. With one input the only argument is the input itself. A search runs up to four rounds and adopts
at most one term in each, so a form may end with several terms. Among candidates within 3.0 of the best
evidence the smallest shape is taken. The shares of the mixture's classes are learned from all systems and are
not cross-fitted; the term's shape, its usage and the classical start are.

The two additions (switches `USAGE` and `MEANSTART`; both off gives the ARC-16 learner in one batch):

- **Learned usage.** A system's coefficient on a term is drawn around a mean with a spread, both learned from
  the fleet by an iteration over systems, in place of a fixed distribution around zero. Evidence is
  cross-fitted with the mean and spread learned without the system being weighed.
- **Classical start.** For one curve, the pooled mean curve with only a level per system is added to the
  starting points of the fit. Evidence picks among starting points.

On real fleets the threshold is log((1 + 2 x number of arguments) x 4 / 0.01), which is 7.1 for one input,
and the noise floor is the one of 0.03, 0.1, 0.3 (in units of the fleet's spread) with the highest evidence
before any term. Nothing is set per dataset. The synthetic world keeps ARC-16's threshold and the stream's
known noise (section 5).

## 4. The real world

### 4.1 Who chooses the datasets

After the commit that holds this file:

- an agent of another lab, which has agreed to name three;
- three fresh assistant instances, each given `CHOOSER_BRIEF.md` and one third of the public index, each
  asked for up to twelve in order of preference. The index (3,648 datasets in 104 packages; SHA-256 of the
  file at the commit of 4.2: `1e9ef466be15c70e8779d9324f74f7691c8beba68af40a8c93f2f6f2a35c9d9d`) is split by
  package name in alphabetical order, case ignored, at the first package boundary at or after each third of
  the rows: `admiral` to `Ecdat` (1,319 datasets), `educationR` to `openintro` (1,331), `ordinal` to
  `wooldridge` (998). The split is there so that three choosers do not return the same well-known dozen.

A chooser names a dataset in the index and three columns: the subject, the input, the outcome. Choosers do
not see this folder beyond the brief. The other lab's agent chooses from the whole index. The brief names
the five development datasets as excluded and gives the mechanical conditions of 4.2 so that choosers can aim
at datasets that will qualify. I choose nothing and drop nothing by judgment. If the other lab's agent has
not answered when the fresh instances' lists are in, the run goes ahead without it and its datasets, if they
come, are run afterwards as a separate cohort under the same frozen files and reported separately.

The candidate order is: the other lab's three, then the fresh instances' lists interleaved (first choices,
then second choices, and so on). The order decides only which of two duplicates is run: the first that
reaches the harness.

### 4.2 Mechanical conditions (`pool17.py`, `real17.py`)

The run starts with an empty data folder: every candidate is fetched by the run itself from the public index
at commit `1dcc2bf5f955cc1224a3e1307256e1fe86b68dae`, and the hash of each file is recorded. The pool file is
checked before anything is fetched (exactly the seven columns of section 8, seven non-empty cells in every
row, distinct whole numbers as orders); a file that fails the check stops the run.

A row of a dataset is read when both named cells hold plain numbers and no subject cell is empty or `NA`;
other rows are skipped. A plain number is what the language reads as a finite number from ASCII characters
without digit-group underscores (`12`, ` 12 `, `+3`, `.5`, `1e2`; not `1_000`, `nan`, `1,5`). A subject is
the exact text of its cell or cells: `1`, `01` and `1.0` are three subjects, and `na` or `N/A` is a subject.

A candidate is dropped, with the reason recorded, when:

- its package or item is not a plain name (it holds a slash or a backslash, or is a dot name), or it is a
  development dataset, by name or by content;
- it cannot be fetched, or no row can be read with the named columns;
- an earlier candidate that reached the harness has the same item name, or the same content. Content is the
  sorted list of (input, outcome) pairs the harness reads, to nine significant digits, whatever the subject
  column (taken after the thinning below, so for very long series it can depend on the subject column). A
  candidate that reaches the harness and is found not eligible there still holds its item name and its
  content: a later candidate that names the same dataset with other columns is dropped;
- fewer than 8 subjects qualify (a subject qualifies with at least N + 2 observations at N + 2 distinct
  inputs and an outcome that varies).

The code also drops a cell with fewer than two held-out observations per subject outside the windows, and a
candidate with fewer than two spread cells left. The audit showed that the first cannot happen: a qualifying
subject always has at least two. A cell in which the fleet's window values do not vary at all is lost with
that reason. A candidate left with fewer than two spread cells because cells were lost to errors is a
harness failure (4.5); with two left it stays in, on those two.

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
outcome is scaled by the mean and spread of the fleet's window values. No held-out outcome enters any scaling
or fit (the audit changed every held-out outcome and no fit, pick or adopted term moved). Held-out inputs
do: the box and the log rule use every input of the kept subjects, since where a subject will be asked about
is taken as known.

### 4.4 Forms

| Form | What it is |
|---|---|
| ALONE | each subject by itself: the tool's per-system model with no term |
| LINE | each subject's own straight line |
| MEAN, MEANF | one penalised curve for the fleet and a free level per subject, fitted jointly and exactly; continued as a line beyond the range the windows cover, or held flat (F) |
| SCALE, SCALEF | the same with a size per subject as well, drawn towards one: the sum of squared residuals, the curve's penalty and 0.3 times the squared distance of each size from one are lowered by solving for the curve and for (level, size) in turn, from level 0 and size 1, until no fitted value in the windows moves by more than 1e-9 in a sweep, or 20,000 sweeps. A fit that stops at the cap is used as it stands and is counted in the results |
| SMOOTH | the outside reviewer's rival: a fleet curve and, per subject, a level, a slope and a penalised smooth deviation in shape, each drawn from a distribution whose spread is taken from the grid 0, 0.01, 0.1, 1, 10, 100, 1e3, 1e4, 1e6 times the noise variance. The three spreads are chosen together by the Gaussian likelihood of the windows with the fleet curve held at its penalised estimate and the noise variance profiled out: a plug-in criterion, not the marginal likelihood of the mixed model and not the restricted one. Predictions are the best linear unbiased ones at the chosen spreads; the fleet curve's own penalty is fixed |
| CV | in each cell, the one of the seven forms above that best predicts the held-back ends of the windows (first point, then last); each form is refitted on the other N - 1 points alone, rescaled by themselves, with a noise floor chosen from them. The held-back end is the observation next to the rest of the window, so this chooser tests one step and not the distance the cells score (sections 2 and 7) |
| BESTC | in each cell, the best of the seven that ran, with the answers in hand (not a method; a ceiling for classical choice) |
| OLD | this learner with both additions off, curves only: the ARC-16 learner's model in one batch |
| TOOLC | the tool restricted to curves |
| TOOL | the registered tool: curves or families, both additions on |
| CVALL | the outside chooser allowed all seven classical forms and OLD, TOOLC, TOOL |
| NULLT | TOOL with every candidate's rows shuffled within each subject, as a control. On small fleets it should adopt nothing; on large ones the audit saw it adopt (sections 2 and 7) |
| FALLBACK | the tool where it adopted a term, and CV's pick where it adopted nothing; computed from the two, with no fit of its own |

The classical forms' settings (12 knots, penalty 1, the pull of size towards one, the grid of spreads) were
fixed during development and are not set per dataset either. ALONE takes the one further step on the class
shares that a search adopting nothing also takes, so a tool form that adopts nothing equals ALONE exactly.

### 4.5 Scoring (`analyse17.py`)

Error is the root mean square error on held-out observations outside the subject's own window, in units of
the fleet's spread. For a dataset and a rival, the **advantage of the tool** is the mean over the dataset's
spread cells of log(rival's error / TOOL's error). The dataset is the unit: the mean over datasets, an
interval from resampling datasets (2,000 draws, fixed seed), and the count of datasets on each side.

Counts are of datasets ahead, behind and level; a difference under 1e-6 is level.

**The main figure.** The strongest single classical form is the one of the seven with the lowest mean
advantage for the tool over the datasets of this run: one form used everywhere, picked with the answers in
hand, which no chooser can spoil. The main figure is the lower of two means: the tool's advantage against CV
and its advantage against that form. Below -0.15 the tool is behind, above +0.15 ahead, between them level.

Reported beside every figure against CV: the chooser's own loss, the mean over datasets of log(CV's error /
BESTC's error) in spread cells, for all datasets and split at a median of 16 observations per kept subject
as the harness reads them, after the thinning of 4.2 (16 is the longest development dataset). A large loss
on long series means the figures against CV say more about the chooser than about the tool.

Failures, none repaired:

- A form that raises an error or returns a prediction that is not a number is recorded as failed in that
  cell.
- If TOOL fails in a spread cell, the dataset has no value: it is left out of the means and counted behind in
  every count, and both are stated. A failed TOOL cell counts as "adopted nothing" in E10.
- If a rival fails in a cell, that cell is left out of that dataset's mean for that rival and the table marks
  it. If it fails in every spread cell, the dataset has no value for that rival and is out of that rival's
  mean and counts. An outside chooser fails in a cell where no form on its list could be refitted.
- A cell that raises an error outside the per-form guards is lost and recorded, and the other cells still
  run. A candidate left with fewer than two spread cells for that reason is a harness failure: no value,
  counted behind in every count like a TOOL failure.
- Cells where the control itself failed are left out of E9 and E9b and reported.
- An expectation whose figure cannot be computed is "not scored", not failed. E1 is the exception: with no
  dataset holding a value and at least one lost, it fails.

## 5. The synthetic world

`syn17.py`, on the frozen ARC-16 generator and its frozen blind quantities, with seeds 1771 1780 1800, which
no run has used. (My first choice, 1771 1772 1773, gave two pairs of the six streams the same inputs, windows
and shuffles, because the generator adds small offsets to the second and third seed; the audit caught it.)
One batch of 400 systems per stream and mode:

COVER spread, COVERlo spread, SINGLE shared, BEYOND spread, BLINDa spread, BLINDe spread.

Arms: BASE (no term), OLD (curves, both additions off), TOOL (curves and families, both on), NULL (TOOL on
shuffled rows). Every arm keeps ARC-16's threshold of 14.7 and the stream's known noise; the formula and the
noise floor of section 3 are for real fleets. (For three inputs the formula would give 9.8, and on one small
fleet the audit saw the sign of TOOL minus OLD turn with the threshold.) Figure: hit rate (within 0.25 of
the clean value) outside the window, every system, TOOL minus OLD, with an interval from resampling systems.

This world asks one thing: did changes made for real data damage the learner where it came from? A batch is
not ARC-16's stream, so these figures are not comparable with ARC-16's table. OLD is this code with the
additions off, not the frozen ARC-16 file: with more than one input the two differ in which twin the best
curve must clear and in how a curve with a multiplier is scaled. The effect of that was not measured.

## 6. Expectations

Written before any chooser was asked, and rewritten after each audit of section 2 (the tables as they stood
before each are in `dev/preaudit/PREREG.md` and `dev/preaudit2/PREREG.md`). p is my probability that the
statement holds. "Mean" is the mean over datasets of the advantage of the tool in spread cells unless it says
otherwise.

| | Statement | p |
|---|---|---|
| E1 | Against ALONE: mean at least +0.25, and the tool ahead in at least 70% of datasets | 0.60 |
| E2 | Against LINE: mean at least +0.25 | 0.75 |
| E3 | Against OLD: mean at least +0.10 (the additions help on data they were not tuned on) | 0.70 |
| E4 | Against CV: mean within 0.15 of zero (parity with classical forms under an outside chooser) | 0.27 |
| E4b | Against CV: mean below -0.15 (the tool behind) | 0.63 |
| E4c | The main figure of 4.5 (the lower of the mean against CV and the mean against the strongest single classical form): below -0.15 | 0.72 |
| E5 | Against SCALE: mean below zero (the tool is behind the classical curve with level and size) | 0.55 |
| E6 | Against SMOOTH: mean above zero | 0.15 |
| E7 | Against BESTC: mean at most -0.15 | 0.85 |
| E8 | Against CVALL: mean at least zero (the tool's own choice is no worse than an outside chooser that may also take the tool) | 0.12 |
| E9 | Fleets under 100 subjects: the shuffled control adopts a term in at most 5% of cells, spread and shared | 0.70 |
| E9b | Fleets of 200 subjects or more (scored with at least 8 such cells): the shuffled control adopts a term in at least 10% of cells | 0.60 |
| E10 | The tool adopts a term in at least 80% of spread cells | 0.40 |
| E11 | The tool adopts a family in at least 15% of spread cells | 0.50 |
| E11b | Where a family is adopted (scored if at least 3 cells): against TOOLC, mean over those cells above zero | 0.55 |
| E12 | Shared cells, against CV: mean above zero | 0.50 |
| E13 | Synthetic: TOOL minus OLD is at least -0.03 in every one of the six | 0.45 |
| E14 | Synthetic: the mean of the six differences lies between -0.02 and +0.03 | 0.65 |
| E15 | Synthetic: the shuffled control adopts nothing in all six | 0.80 |
| E16 | FALLBACK is no worse than TOOL: the tool's mean advantage over it is at most zero | 0.85 |
| E17 | FALLBACK against CV: mean above zero (FALLBACK ahead) | 0.20 |
| E17b | CVALL against CV: the outside chooser does better with the tool on its list (mean of log(CV's error / CVALL's error) above zero) | 0.40 |
| E18 | More subjects, more advantage (scored with at least 6 datasets that differ in size and in advantage): the rank correlation between subjects kept and the advantage against BESTC is above zero | 0.55 |

The probabilities sum to 12.49 over twenty-three statements; E4 and E4b cannot both hold. If I am
calibrated, about twelve hold. The synthetic statements are scored only with all six results present. E18 is
measured against BESTC and not against CV, so that the chooser's weakness on long series cannot make it.

E18 comes from two things seen in development: the one cell where the tool adopted nothing had twelve
subjects, and a made-up fleet of 300 subjects with two hidden populations, run to time the harness, has the
tool ahead of the classical forms (`dev/real_dev.txt`). That fleet was built with the one feature the tool
models and the classical forms do not, so it says where an edge could be and nothing about real fleets.

FALLBACK is there because of the weakness named in section 2: where the tool adopts nothing it predicts each
subject alone, and a pooled classical form is usually better. FALLBACK asks what the tool is worth if it hands
those cells to the outside chooser. E17b asks the question the other way round: is the tool worth having on
the chooser's list. On the development datasets both answers were no (-0.12 and -0.04).

### What I will say for each outcome of the main figure (4.5, E4c)

- Below -0.15: the tool is behind classical partial pooling on real fleets, as expected. Whatever it adds on
  synthetic laws, on one input it is a weaker version of an established model, and the next step is to give
  it the pooled level it lacks and test that on datasets not yet chosen.
- Within 0.15 of zero: parity. The development datasets overstated the gap.
- Above +0.15: ahead of the chooser and of every single classical form. I give this about one chance in
  sixteen, and would want it repeated on a second set of datasets before believing it.

E4 and E4b stay as written, against CV alone. If the figure against CV is level or ahead while the main
figure is behind, the results will say that the tool matched a chooser and lost to a method, and will give
the chooser's own loss beside it.

An outside reviewer gave its own probabilities for the comparison against CV (E4, E4b) before this freeze:
parity 0.35, tool behind 0.50, tool ahead 0.15. It had seen my probabilities of that time (0.45, 0.38, 0.17)
and the development summary as it stood before the first audit, and it asked that the forecast be kept as
one of that version: the chooser's leak not yet repaired, SMOOTH's level free. It is recorded here as such.
The main figure and E4c came later still, and the forecast is not one of them. If it is restated for the
frozen version before any test dataset is run, the results will give both.

In every case the interval and the per-dataset table are the result; the mean alone is not. E4b, E4c, E5,
E7 and the low probabilities on E6, E8 and E17 are predictions that the tool loses. If they come out that
way, the results will say in those words that the tool is behind a simpler method and adds nothing to an
outside chooser.

## 7. What the run cannot show

- With one input the tool's search over arguments, which is most of what ARC-15 and ARC-16 tested, has
  nothing to choose. This is a test of the learner's fleet model on real noise, not of discovery.
- The datasets are whatever a public index of teaching datasets holds: small, clean, often from designed
  experiments. They are not a sample of real fleets.
- Windows are made by me from complete records. Real partial records are missing for reasons; these are not.
- The classical forms are my implementations in a few dozen lines each, with fixed settings. A specialist's
  fit of the same models could do better. SMOOTH follows the description of an established method. The audit
  rebuilt it independently (the whole fleet as one dense mixed model) and got the same spreads and
  predictions equal to ten decimals. I ran the repaired form against that independent model on five
  development cells: the same three spreads each time, predictions equal to twelve decimals. Two receipts
  that run from this folder alone are in `dev/checks/`: the same comparison on eight made-up fleets (same
  pick in 8 of 8, predictions equal to twelve decimals), and SMOOTH against known truth (it is at or below
  the pooled curve's error in each of six cases and chooses spreads of the size that was put in). It was not
  compared with the package itself. Its spreads are chosen by a plug-in likelihood where the package would
  use the restricted likelihood of the mixed model (next point but one), and the fleet curve's own penalty
  is fixed, so a result against SMOOTH is a result against this configuration.
- The outside chooser is a weak rival on long series (section 2): it tests one step beyond a window. A
  figure against CV, CVALL or FALLBACK is to be read with the chooser's own loss beside it. An outside chooser
  that tested the distance the cells score would need observations the windows do not hold.
- SMOOTH's three spreads are chosen by a plug-in likelihood (4.4). The second audit compared it with the
  marginal likelihood of the mixed model: other spreads in 3 of 7 development cells and 3 of 4 made-up
  fleets, and SMOOTH's error then worse in 4 of those 6. So the criterion as coded did not handicap SMOOTH
  where it was tried; it is still not the criterion of the package.
- The tool does not pool each subject's level. Section 2 names that as the likely cause of the gap on the
  development datasets. It was left as it is: the tool registered here is the one that came out of the
  synthetic work plus two additions, and the repair is the next experiment, not this one.
- The shuffled control is not a clean null on these fleets (section 2). E9 and E9b register what the audit
  saw. An adoption by the control on a large fleet says that the tool's threshold is too low there for
  shuffles of four or five points; it does not say that the tool's own terms on that fleet are false, and it
  does not say they are sound.
- The choosers see the eligibility rules, so the datasets are aimed at the harness. They do not see the
  tool or any result.

## 8. Order of work and what may not change

1. This file, the code, the brief and the development record are committed with `FREEZE.sha256`.
2. The choosers are asked. Their answers are committed verbatim in `choosers/` with the candidate list
   `pool.csv` built from them by the rule of 4.1, before any candidate is fetched. Its header is
   `order,chooser,package,item,id,x,y`.
3. `run17.sh` runs once, from an empty data folder into an empty output folder: the pool, the six synthetic
   streams, the analysis.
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
