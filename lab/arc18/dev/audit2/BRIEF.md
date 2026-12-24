# Second check of the ARC-18 code, after the fixes

`arc18/` is the code as it now stands (to be frozen); `before/` is the code as first audited, the first audit's report
(`FIRST_AUDIT.md`) and a few of its witness scripts; `arc17/` holds the two frozen files arc18 imports; `data/` four small
public datasets already seen in development; `rehearsal/` the output of the current code on five development panels
(`analysis18.txt`, and the per-dataset result files under `multi_out/`). Work in `work/`. Change nothing outside `work/`.
Run python as `OPENBLAS_NUM_THREADS=1 python3 -s -B ...`. No network is needed.

Examples:
  python3 -s -B arc18/real18.py data/plm__Grunfeld.csv firm year value+capital inv work/out_grunfeld.json
  python3 -s -B arc18/one18.py data/lme4__sleepstudy.csv Subject Days Reaction work/out_sleep.json
  python3 -s -B arc18/planted18.py work/out_planted.json

## What changed since the first audit (the claims to test)

1. `real18.gamm` now has the learner's two-part drift (`fleet18.drift`), one variance a part.
2. `fleet18.reduce` removes the redundant directions of a design before fitting; `fit` takes full penalty matrices.
3. `real18.rc` is fitted with `fleet18.fit` (straight-line mean, no drift).
4. Log ratios floor every error at 0.001 (`analyse18.RES`).
5. `pool18.py`: subject, order, input and outcome columns must all be distinct. `build_pool18.py`: lines that are not
   candidates are passed over, the first twelve candidates of an answer count.
6. Control `T18n`: a derangement (no subject keeps its own inputs). Chooser `CV`: refits get the held-out inputs for
   knots and log scales. `T18d0` (no drift) added to part B. `planted18.py`: a three-input world with a random walk for
   each subject (check g).
7. A candidate kind whose fit fails is left out and recorded instead of failing the learner.

Then two faults were found after those fixes, through the control on `data/plm__Grunfeld.csv` (spread, seed 2):

8. The fit stopped at the first step gaining under 0.001 and could stop on a plateau about eleven log units under the
   optimum; the cross-fitted evidence of a curve against the line then came to +12.5 where long fits gave +0.2.
   Now `fleet18.climb` drives the fit: two plain steps, then one squared extrapolation in packed parameters, kept only if the
   criterion there is no lower; stop after two cycles in a row gaining under `TOL_LL = 1e-4`, or `CYCLES = 400`.
   `real18.gamm` is driven by the same `climb`.
9. On that 10-subject fleet the restricted likelihood has two optima (noise at its floor with a large random walk; or
   noise about 0.02 with smaller drift), and the line and a curve could end in different ones (+13.1 for the curve).
   Now in `fleet18.tool` every candidate is fitted from two starts (the plain one, and the straight line's fitted
   variances) and keeps the higher criterion; if a candidate's plain start ends more than `MODE = 0.5` above its other
   start, the line is tried from the candidate's variances and moves there if that gains more than `MODE`, and the
   candidates are then tried once more from the line's new variances. `real18.gamm` gets the same two starts.

One control adoption remains on Grunfeld (spread, seed 3, the additive kind, evidence 6.6 against a margin of 6.55).
My reading: one subject has an outlying level (2.49 against about -0.4 for the rest); a curve of the borrowed input's level
absorbs it, the fitted spread of levels falls from 1.38 to 0.76, and the typical left-out subjects gain density. I left
the learner as it is and will state this as a limit.
