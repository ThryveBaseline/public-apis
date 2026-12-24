# ARC-19 pilot, post-hoc 2: rules with no reader. Expectations, written before the run

Written 2026-12-24 09:55 UTC, after post-hoc 1 was read. `forward19.py` has been run on two datasets
(`geepack/dietox` and `agridat/hernandez.nitrogen`) into a scratch folder to see that it runs: I printed only
the structure of its output, the count of failed fits (0) and the check of the line against the saved fit (a
difference of 0), and looked at no error of any rule. Post-hoc; decides nothing registered.

## Why

Post-hoc 1 left the numbers-only readers at +0.286 against SMOOTH, with the learner's criterion at -0.389
among all shapes and +0.121 among slowing shapes. Before reading that as something a reader adds, two things
the pilot's rival set never had:

1. **The forecasting literature's own answers.** Carrying the last value forward, a straight trend, and a
   damped trend are the standard benchmarks for exactly this task, and damping the trend is the best known
   empirical rule in that literature. ARC-18's rivals for a start-of-series window were smoothers and the
   learner; none was a damped trend. The readers' most common answers (a line, or a shape that flattens
   almost at once) are what a forecaster would call a trend and no trend.
2. **Choosing a shape by how it forecasts, not by how it fits.** The learner's criterion is evidence from
   folds inside the window. The classical way to choose a model for forecasting is forward: fit the early
   part, predict the later part. Here: fit each shape on every subject's first three window points, predict
   the rest of the window, take the shape with the lowest error.

## Expectations

| | statement | my probability |
|---|---|---|
| G1 | NAIVE is above 0 against SMOOTH | 0.45 |
| G2 | DAMPED is above 0 | 0.60 |
| G3 | DAMPEDP reaches +0.20 | 0.25 |
| G4 | arm N minus the better of DAMPED and DAMPEDP (by mean) is above 0 | 0.70 |
| G5 | FORWARD among all 35 is above 0 | 0.55 |
| G6 | FORWARD among all 35 reaches +0.20 | 0.25 |
| G7 | FORWARD among all 35 is above the criterion's -0.389 | 0.90 |
| G8 | FORWARDslow is above the criterion among slowing shapes, +0.121 | 0.55 |
| G9 | arm N minus FORWARD is above 0 | 0.70 |
| G10 | arm N minus the rule with the highest mean of all those in the reading is above 0 | 0.60 |

Sum of the probabilities: 5.55.

## What each outcome would mean

- A rule within 0.05 of arm N: no reader is needed. What ARC-18 lacked was a rival from the forecasting
  literature, or a forward rule for choosing the shape; that is a correction to ARC-18's reading of its
  start-of-series cells and a repair to try on the learner, and the question of this pilot closes.
- Arm N ahead of every rule by more than 0.05 with an interval above 0: the readers choose better than the
  standard recipes on these 36 seen datasets. Then one registered test is worth writing, with these rules as
  the rivals and series the readers cannot have met.
