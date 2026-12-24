# ARC-18 diagnostic 1: where the two recorded failures were raised. One expectation

Written 2026-12-24 07:47 UTC, before `diag_fail.py` has been run. After the registered outcome; decides
nothing. Append-only.

The registration says (4.5): "the learner fails in a cell only if its straight line does". The registered run
recorded a singular matrix for the learner in one spread cell of `plm/Parity` and for the control in the
shared cell of `fpp3/aus_accommodation`. From the result files alone I know that in the first of these the
straight line fitted alone to the whole fleet ran (T18l), and so did the learner without drift (T18d0).

- D1 (0.70): in both cells the error is raised while the straight line is being fitted or weighed (to the whole
  fleet or with a fold left out), so that the registration's sentence is true of this run.
- If it is raised in the fit of another kind, outside the guards, that sentence was false and the results say so.

## Outcome (appended 2026-12-24 07:54 UTC, after the run of `diag_fail.py` at commit `95e73675`)

`diag_fail_out.txt`. Both failures came back when the cells were built again. In both the error is raised
at the same line of `fleet18.py` (316): the straight line's fit to the other folds is being weighed on the
left-out systems, and a matrix for them cannot be inverted. D1 holds: the registration's sentence is true of
this run. Why the matrix is singular in these two cells is not shown by a trace, and I have not looked
further. Reproduced; cause unresolved beyond where it is raised.
