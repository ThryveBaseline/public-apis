# ARC-17 post-hoc 2: where the tool's large misses are

Post-hoc. Written at 2026-12-23 20:28 UTC, after the registered outcome, after `RESULTS.md` (`991908e5`) and before
`misses17.py` was run on anything. Append-only from here.

## Why

The audit of the results text found that on two unregistered measures of typical error the tool is nearly
level with SMOOTH, while on the registered root mean square error it is 1.33 times worse (`RESULTS.md`
section 2). So the registered gap is made by larger misses on a minority of held-out points. `RESULTS.md`
section 14 says that finding where those misses are comes before any repair. This is that step, as far as the
stored outputs allow.

The tool's prediction for a subject has two parts: its per-system model (ALONE is that model with nothing
learned from the fleet) and, where one was adopted, a term learned from the fleet. A large miss can be
inherited from the first part, which the term then failed to repair, or made by the second. The two call for
different repairs: pooling the per-system part's own coefficients across the fleet, or restraining the term
outside the range the windows cover.

## What it reads

Only the committed outputs of the registered run. Each result file stores every subject's own root mean square
error for every form in every cell. Per-observation errors are not stored, so this cannot say how far from a
window the misses are; that needs a rerun with the harness instrumented and is not done here. Definitions are
in the docstring of `misses17.py`; a large miss of A against B is an error more than twice B's and more than
0.25 above it.

## What I have seen that bears on it

`results/summary17b.txt`: the two other error measures (section 3); the tool's error is lower than SMOOTH's in
3,121 of 8,238 subject-cells (section 13); in 13 of the 57 spread cells with a term the tool is worse than
ALONE (section 7). I have not counted large misses, trimmed anything, or compared the tool's per-subject errors
with ALONE's subject by subject.

## Expectations

| | Statement | p |
|---|---|---|
| M1 | Over all subject-cells of the spread cells, the tool's large misses against SMOOTH are under 20 per cent of them, and more numerous than SMOOTH's large misses against the tool | 0.70 |
| M2 | With the top tenth left out in each cell (subjects ranked by the larger of the two errors), the tool's figure against SMOOTH rebuilt from per-subject errors is less negative than half of the same figure with every subject in | 0.55 |
| M3 | In the spread cells where the tool adopted a term, at least 60 per cent of the tool's large misses against SMOOTH are subject-cells where ALONE has a large miss against SMOOTH too | 0.55 |
| M4 | In those large misses the median of the tool's error over ALONE's lies between 0.8 and 1.25 | 0.60 |
| M5 | The tool's worst tenth of subject-cells carries a larger share of its summed squared error than SMOOTH's worst tenth carries of SMOOTH's (mean over datasets of the two shares) | 0.65 |

Sum of the probabilities: 3.05 of 5.

## What each outcome will be taken to mean

- M3 and M4 hold: the tool's large misses are mostly the per-system model's own, left standing by the term.
  The repair to try first is to pool the per-system part's coefficients across the fleet, which is what SMOOTH
  does with level and slope.
- M3 fails and the ratio in M4 is mostly above 1.25: the adopted term makes misses of its own. The repair to
  try first is on the term: hold it flat beyond the range the windows cover, or draw its coefficient harder
  towards the fleet's mean.
- M2 fails: a tenth of the subjects does not carry the gap, and "large misses on a minority" is too simple a
  description of it.
- Whatever comes out, this is a reading of 33 datasets whose results I have seen. It can point a repair; it
  cannot test one. A repair is tested on datasets not yet chosen.
