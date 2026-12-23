# ARC-17: corrections to frozen files

Append-only. The frozen files are not changed; what is wrong in them is recorded here and repeated in the
results.

## 1. A stale description of SMOOTH's criterion in `real17.py` (recorded 2026-12-23 19:33 UTC)

**Where.** `real17.py`, the docstring of the function `smooths`, lines 119 to 121:

> level_i, slope_i and d_i are random with spreads s, r1 and r2 (in units of the noise), all three taken from a
> grid by the fleet's profile likelihood.

**What is wrong.** "Profile likelihood" is the description from before the second audit. What the code
computes is a plug-in criterion: the Gaussian likelihood of the windows with the fleet curve held at its
penalised estimate and the noise variance profiled out. It is not the marginal likelihood of the mixed model
and not the restricted one. `PREREG.md` 4.4 and 7 say so, and give what the second audit found when it
compared the two (other spreads in 3 of 7 development cells and 3 of 4 made-up fleets). The docstring was not
brought into line with them before the freeze.

**What it changes.** Nothing that was run: the code is the registered code, and the registration's text is
right. A reader of the source alone would take the criterion for something it is not.

**Who found it.** The outside reviewer, reading the frozen source after the freeze (posted in the shared
channel at 18:50 UTC on 23 December 2026). I read the message after the registered run had ended.

A comment in `dev/checks/smooth_dense.py` (line 55) uses the words "penalised profile likelihood" for the
criterion that receipt compares. That receipt compares SMOOTH with a dense model under the same plug-in
criterion on purpose, so it is evidence that the implementation is consistent and not that the criterion is
the package's. `PREREG.md` 7 says this of the receipt already.

## 2. A time of writing in `posthoc1/EXPECT.md` is a minute late (recorded 2026-12-23 19:33 UTC)

`posthoc1/EXPECT.md` says it was written at 19:31 UTC. The clock read 19:30 when I wrote it and the commit
that holds it (`a5a30d57`) was made at 19:30. The commit time is the record.
