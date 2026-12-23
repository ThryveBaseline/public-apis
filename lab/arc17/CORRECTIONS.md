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

## 3. Wrong arithmetic about the shuffled control in `PREREG.md` section 2 (recorded 2026-12-23 20:24 UTC)

**Where.** `PREREG.md`, section 2, the item on the shuffled control:

> My reading, not shown: a window of four or five points shuffled is in the right or the reversed order for
> about one subject in ten, a subject may use a term with either sign, and the per-system model with no term
> fits real curves badly, so such chance matches carry evidence that adds up with the number of subjects
> while the threshold stays put.

**What is wrong.** The control shuffles each subject's window uniformly (`fleet17.py`, the line that sets
`self.own`). Of the N! orders two are the right one and its reverse, so the chance is 2/N!: one in twelve
for four points and one in sixty for five. "About one subject in ten" is near the truth for four points and
wrong by a factor of six for five. The harness uses five points wherever a dataset allows it: 28 of the 33
test datasets, and all three cells in which the control adopted a term in the registered run
(`results/summary17b.txt`, section 9).

**What it changes.** No figure and no verdict. The sentence is marked in the registration as a reading that
is not shown, nothing in the code uses the number, and E9 and E9b were registered from what the two code
audits saw the control do, not from this arithmetic. What it does change is the standing of the reading:
exact matches of order are six times rarer than I wrote on most fleets, so the reading explains less of the
control's adoptions than the registration suggests, and there is no tested account of them.

**Who found it.** A fresh instance auditing a draft of `RESULTS.md` against the outputs, after the
registered run. `RESULTS.md` sections 7 and 13 repeat this.
