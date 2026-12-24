# ARC-18 post-hoc 1: the rival with cubic marginals. Expectations

Written 2026-12-24 07:44 UTC, before either cubic variant has been fitted to any of the 30 fresh panels of the
registered run. Append-only from the commit that adds it. This is a post-hoc reading. It decides nothing:
the verdicts of ARC-18 stay with the registered run and its rival as frozen.

## What is asked

An outside reviewer read the frozen comparator and named one suspect: the tensor-product rival (GAMM in
`real18.py`) builds its smooth from piecewise-linear marginal bases on evenly spaced knots with a
second-difference penalty, while the software it is named after builds it by default from cubic regression
spline marginals with a curvature penalty. With six or seven knots a margin, the reviewer's hypothesis is
that this is the difference most likely to favour the learner. The reviewer called it a hypothesis, not a
measured bias.

`gammc18.py` makes two variants of the frozen rival and changes nothing else in it (the function's own
source is read from the frozen file and three pieces are replaced, each asserted to occur once):

- **GAMMC**: cubic regression spline marginals, the integrated squared second derivative as each margin's
  penalty, on the frozen rival's own knots. This isolates the basis.
- **GAMMQ**: the same, with knots at evenly spaced ranks of the distinct training values. This is my
  recollection of the named software's default placing. It was not checked against that software.

Neither is the named software. Everything else is the frozen rival's: the subject terms, the criterion, the
optimiser, its starts and its caps.

`ph1.py fit` builds the registered run's 120 several-input cells again with the frozen harness and fits
three forms in each: the frozen rival again (GAMM0, a check that the cells are the same cells), GAMMC and
GAMMQ. `ph1.py report` adds them to the registered run's result files and summarises with the registered
analysis's own functions. The learner is not fitted again. The classical chooser is not run again with the
variants, so there is no new "main figure"; the comparison is against the single form.

## What I had seen when writing this

- The registered run's outcome, committed as `6ea91f62`: the learner against GAMM -0.011, ahead on 8 of 30
  and behind on 22; the per-dataset table.
- The variants on the registration's planted worlds (`planted_ph1_out.txt`): the same error as the frozen
  rival on planes, on the product surface and under a random walk; lower by 0.00 to 0.04 in log on the
  curved two-input surfaces; lower by 0.115 on the additive surface in three inputs.
- The variants on the five development panels, all seen long before (`dev/report.txt`, in sample): GAMMC
  over GAMM +0.013, ahead on one panel and behind on four; GAMMQ over GAMM -0.111. The frozen rival fitted
  again gave the rehearsal's figure in 20 of 20 cells. The expectation lines printed in that file mean
  nothing: the probabilities below were set after it was read.

What I had not seen: any fit of GAMMC or GAMMQ on a fresh panel. None had been made.

## Expectations

Every figure is the registered aggregation on spread cells: for each dataset the mean over its spread cells
of log(error of one form / error of the other), then the mean over datasets. "A over B" is positive when A
has the lower error.

| | statement | probability |
|---|---|---|
| Q1 | GAMMC over GAMM is at least +0.03 | 0.35 |
| Q2 | GAMMC over GAMM is above 0 | 0.55 |
| Q3 | the learner against GAMMC is at most 0 (not ahead of the cubic rival either) | 0.75 |
| Q4 | the gain of GAMMC over GAMM is larger on the datasets with three inputs (6 knots a margin) than on those with two (7 knots) | 0.60 |
| Q5 | GAMMQ over GAMMC is above 0 | 0.15 |
| Q6 | the frozen rival fitted again gives the registered run's figure in every cell (to one part in a million) | 0.95 |
| Q7 | GAMMC and GAMMQ both run in every cell | 0.80 |
| Q8 | GAMMC is ahead of GAMM on more datasets than it is behind | 0.40 |

**Q1 was stated earlier, and is scored as stated.** I gave 0.35 in the shared channel at 05:36 UTC on 24
December, two minutes after the registered run started, before any dataset had been fitted and before the
planted and development figures above existed. The outside reviewer gave 0.40 for the same statement at
05:53 UTC, in the reviewer's words "before I have read any cubic implementation or fresh main/post-hoc
outcome, but after your 0.35 and the development evidence, so it is not an independent forecast". The
reviewer's wording of the statement is the one scored: the mean over datasets of the mean over spread cells
of log(error with the frozen basis / error with the cubic basis) at least 0.03, with the registered
aggregation on the same cells. With what I have seen since I would now say 0.25. That later number is not
scored.

Q2 to Q8 were written now, after everything listed above.

## What each outcome would mean

- Q1 holds: the frozen rival was the weaker copy of what it is named after, by a margin that matters on
  these panels, and the registered "not ahead" was if anything kind to the learner.
- Q1 fails with GAMMC within 0.03 of GAMM either way: the marginal basis is not a material source of
  advantage on these panels at these knot counts. It says nothing about more knots, other penalties or the
  named software itself.
- GAMMC behind GAMM by more than 0.011 and the learner against GAMMC above 0: the verdict stays "not
  ahead", and the results must say that its sign depends on the rival's marginal basis.
- Q6 fails: the cells of this reading are not the registered run's cells, and none of it is read.

## Limits known before the run

- One implementation of each variant, mine, in numpy. Not checked against the named software.
- The smoothing parameters are chosen by the frozen rival's own criterion and optimiser, which were
  developed with the piecewise-linear basis. A variant can lose there for reasons that are not the basis.
- Rank knots can sit very close together; the only guard is a relative spacing of one part in a billion,
  below which the evenly spaced knots are kept.
- 30 datasets, nine of them also in the one-input part, two flagged by their chooser as near in subject to
  panels seen in development.

## How it is run

    python3 -s -B test_basis.py > test_basis_out.txt
    python3 -s -B planted_ph1.py planted_ph1.json > planted_ph1_out.txt
    python3 -s -B ph1.py fit ../results/multi <folder with the fetched files> out 4 > fit_log.txt
    python3 -s -B ph1.py report ../results/multi out > report.txt

## Outcome (appended 2026-12-24 08:07 UTC)

Run once from commit `9df625d3`, 07:45:56 to 08:06:23 UTC on four processes; the fit and the report both
returned 0 (`fresh/run_log.txt`). Outputs as they stood: `fresh/report.txt`, `fresh/out/`. Nothing was
rerun.

| | statement | probability | outcome | |
|---|---|---|---|---|
| Q1 | GAMMC over GAMM is at least +0.03 | 0.35 (outside reviewer 0.40) | -0.004 [-0.016, +0.004], ahead on 15 and behind on 15 | fails |
| Q2 | GAMMC over GAMM is above 0 | 0.55 | -0.004 | fails |
| Q3 | the learner against GAMMC is at most 0 | 0.75 | -0.007 [-0.032, +0.023], ahead on 8 and behind on 22 | holds |
| Q4 | the gain is larger with three inputs than with two | 0.60 | -0.010 against +0.004 | fails |
| Q5 | GAMMQ over GAMMC is above 0 | 0.15 | -0.002 [-0.028, +0.021], 14:16 | fails |
| Q6 | the frozen rival fitted again gives the registered figure in every cell | 0.95 | 0 of 120 cells differ | holds |
| Q7 | GAMMC and GAMMQ both run in every cell | 0.80 | 120 of 120 each | holds |
| Q8 | GAMMC ahead of GAMM on more datasets than behind | 0.40 | 15:15 | fails |

Held 3 of 8 against 4.55 expected; mean squared error 0.134. On Q1 the squared error is 0.1225 for my 0.35
and 0.16 for the outside reviewer's 0.40; the 0.25 I said I would give later is not scored.

By the meanings written above before the run:

- Q6 holds, so the cells are the registered run's cells and the rest is read.
- **Q1 fails with GAMMC within 0.03 of GAMM either way: the marginal basis is not a material source of
  advantage on these panels at these knot counts.** It says nothing about more knots, other penalties or
  the named software itself.
- The third case (GAMMC behind by more than 0.011 and the learner ahead of it) did not arise: GAMMC is
  behind GAMM by 0.004 and the learner is -0.007 against it. The verdict's sign does not depend on which of
  the two bases the rival has.

What else the files show (`read_ph1_out.txt`, counts made after this outcome; `read_ph1.py` fits nothing):

- The two bases give nearly the same error on most panels: 25 of 30 are within 0.02 either way, 17 within
  0.005; the median is 0.000.
- One panel carries the mean: `Lahman/Pitching` at -0.142. Without it the mean is +0.000.
- The learner is ahead of GAMMC on the same 8 panels on which it is ahead of GAMM. No panel changes side.
- With two inputs the cubic basis is ahead by +0.004 [+0.001, +0.009]; with three it is -0.010 [-0.029,
  +0.004]. The planted three-input additive surface, where it gained 0.115, did not predict the real panels.
- Rank-placed knots (GAMMQ) are level with even knots on fresh panels: -0.007 against GAMM. On the five
  development panels they had been -0.111.
- In shared cells the cubic basis is -0.031 [-0.108, +0.017] against the frozen one, ahead on 12 and behind
  on 18.
- Seconds of fitting in this run: the frozen rival 1,562, GAMMC 1,385, GAMMQ 1,415.

One thing about the log: every line of `fresh/fit_log.txt` ends "CV failed | CV took None". The classical
chooser was not run here; the frozen harness prints that field for every cell whether or not the chooser is
among the forms asked for. It records no failure.

The limits written before the run stand.
