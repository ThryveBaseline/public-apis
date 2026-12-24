# ARC-18 development record

Everything here was made before the freeze, on datasets already seen. Nothing here is a result.

| folder | what |
|---|---|
| `rehearsal/` | the whole pipeline run by the files as frozen on every dataset already seen (36 one-input candidates of the earlier pool, 5 development panels), with the exclusion list emptied: the analysis, its figures as data, the logs, the record of each part, the two pool files it was given and the SHA-256 of the code that ran. Stopped twice on purpose and taken up again (below) |
| `rehearsal_before_restart/` | the analysis and run log of the fourth rehearsal, made without a stop by the code as it stood before the run could be taken up again; it prints the probabilities of an earlier draft |
| `rehearsal_before_audit/` | the analysis of the same rehearsal by the first draft |
| `rehearsal_first_stop/` | the same after the first audit's fixes, with the first stopping rule |
| `rehearsal_two_starts/` | the same with the two-start code that the second audit examined |
| `audit/` | the audit of the first draft (`AUDIT.md`), its witness scripts (`work/`), the draft as audited (`arc18/`) and my answer to each finding (`ANSWERS.md`) |
| `audit2/` | the second audit, of the changed code (`AUDIT2.md`), my brief to it (`BRIEF.md`), its witness scripts (`work/`), the code as audited (`arc18/`) and my answers (`ANSWERS.md`) |
| `check3/` | the third check, of the registration text against the code and the outputs and of the code changed since the second audit (`CHECK3.md`), my brief to it (`BRIEF.md`), its witness scripts and what they printed (`work/`), my answers (`ANSWERS.md`), and its review of the code I changed after its copy was taken (`CHECK3_ADDENDUM.md`); and its last pass, over the text changed since and the last rehearsal (`CHECK3_FINAL.md`, `work/fin_*`) |
| `checks/` | small checks of my own made after the second audit (below) |

## The rehearsals

In-sample; spread windows; mean over datasets of log(rival's error / the learner's error), with the number of
datasets ahead and behind.

| | before the first audit | first audit's fixes, first stopping rule | two starts | as registered |
|---|---|---|---|---|
| one input, 33 datasets: against SMOOTH | +0.039 (21, 12) | +0.039 (21, 12) | +0.048 (23, 10) | +0.044 (23, 10) |
| several inputs, 5 panels: against GAMM | +0.234 (5, 0) | +0.123 (3, 2) | +0.128 (3, 2) | +0.035 (2, 3) |
| against the chooser CV | +0.135 (5, 0) | +0.115 (4, 1) | +0.116 (4, 1) | +0.050 (3, 2) |
| against ADD | +0.138 (3, 2) | +0.138 (3, 2) | +0.138 (4, 1) | +0.121 (3, 2) |
| against the learner without combined arguments | -0.078 (1, 2) | -0.078 (1, 2) | -0.075 (1, 2) | -0.086 (0, 3) |
| the control kept the straight line | 20 of 20 cells | 19 of 20 | 19 of 20 | 20 of 20 |

Between the last two columns the rival changed, and the learner changed on one panel. With 6 knots an input
on the four three-input panels, GAMM's error fell on one of them from 0.562 to 0.413 and from 0.928 to 0.505
in two of three cells, and the learner's lead on that panel went from +0.26 to -0.05. On another panel the
learner took another argument in one cell, and its figure for the panel (the mean of three spread cells)
fell by 0.07 to 0.08 against forms that had not changed
(the third check, finding 7). Of the fall from +0.128 to +0.035 about 0.02 is the learner's.

## The last rehearsal: the files as frozen, stopped twice

`rehearsal/` was made by the eight code files as frozen (`rehearsal/code_sha256.txt`; the same hashes as in
`../FREEZE.sha256`), with `excluded.json` emptied, on the machine the registered run is made on. It was
started at 03:48:53 UTC on 24 December 2026 and stopped on purpose twice: in the one-input part, with 8 of
33 result files written, and in the several-input part, with 2 of 5. Each time the same command was given
again with `resume`. `run_log.txt` shows the three starts, and each log has a line where a start with `resume` begins.

Compared with the fourth rehearsal, which ran without a stop (`checks/rehearsal_compare.py`,
`checks/rehearsal_compare_out.txt`): every result file, 33 and 5, is equal but for the seconds recorded, and so
is the planted check; the record of each part is equal but for the mark of the datasets read;
`analysis18.json` is identical. `analysis18.txt` differs
in 16 lines: the two that now count the datasets read from a stopped start (33 and 2 in the last start), the
two that now say "the control's evidence kept", and the lines of twelve expectations whose probability or
label changed since the fourth rehearsal's analysis was printed. So the figures of the column "as
registered" are those of the files as frozen, and a stop changes none of them.

What this does not show: a stop by the machine itself (loss of power, memory) and a run on another machine
or other libraries; and no fleet here has more than 51 subjects. Times vary from run to run on this
machine: the largest panel took 1,460 s in the fourth rehearsal and 1,713 s in the last, so the 39 minutes
of the fourth are no promise.

## Checks of my own after the second audit (`checks/`)

Each script was run against my working folders, whose paths it takes as arguments; the outputs are as
printed.

| files | what | found |
|---|---|---|
| `knots_planted.py`, `knots_planted_out.txt` | the rival with 5, 6 and 7 knots an input on the second audit's two planted additive worlds in three inputs | behind the learner's additive kind by 0.337, 0.207, 0.129 (log error) on one and 0.132, 0.095, 0.077 on the other; a fit at 7 knots took 72 s against 20 s (this was with the rival's sums as first written) |
| `cells.py`, `cells_out.txt` | the changed learner and its control on the second audit's cells | the artefact cell keeps the line (best candidate +0.11); the real adoptions stand; the cell with two outlying subjects still leaves the line in the control (+9.57), and keeps it with the level left free (+3.40) |
| `gammeq.py`, `gammeq_out.txt`, `real18_before_matrix_products.py` | the rival before and after its sums were rewritten as matrix products (the same arithmetic, in another order) | errors 0.2836 and 0.2835, 0.23733 and 0.23736, 0.2794 and 0.2786; about half the time |
| `knots7.py`, `knots7_out.txt` | the rival with 6 and with 7 knots an input on three of the four development panels with three inputs, nine spread cells | 7 knots is worse in seven of the nine cells and by 0.051 in mean log error (from -0.228 to +0.029), at about three times the time. On these panels a finer grid does not help the rival; 6 is kept |
| `knots7_produc_out.txt` | the same on the fourth panel, which I had left out and which carries the learner's lead; run after the third check (`check3/`, finding 1) had found that and had run it at 5, 6 and 7 knots | 7 knots is worse than 6 in two of the three cells and better by 0.011 in mean log error (-0.002, -0.020, +0.054): on this panel 6 is not the rival's best. Over the twelve cells of the four panels 7 is worse than 6 in nine and by 0.036 in the mean; 6 is kept, and the registration says what that means for this panel |
| `pool_lines.py`, `pool_lines_out.txt` | the script that reads the choosers' answers, after the changes the third check advised (finding 9), on 26 lines an answer may hold, each alone | quoted fields, a list marker without a blank and backticks around fields give whole candidates; a table row, a line with a trailing comment and prose are passed over and printed; a repeat of a package and item is dropped |
| `resume_out.txt` | the restart path of `pool18.py` on one development panel: a second start with the result file in place, and a third with that file cut short | the second start reads the file and leaves it untouched (0.15 s against 90 s); the cut file is made again, equal to the first but for the seconds it records. The output's "last rehearsal" is the fourth, the last at the time |
| `rehearsal_compare.py`, `rehearsal_compare_out.txt` | the last rehearsal, stopped twice, against the fourth, which ran without a stop | all 38 result files and the planted check equal but for the seconds recorded; the record of each part equal but for the mark of the datasets read; the figures of the analysis identical |
| `cap.py`, `cap_out.txt` | the learner on the one panel where kept cross-fits reached the cap of 400 cycles (20 of 1,120 in the rehearsal), again with a cap of 1,600 | the same kind taken and the same error to four decimals in all four cells; the evidence of the two leading kinds the same to 0.02; a third-ranked kind's evidence moved by up to 3.7, where it lay 36 or more below the leader |

## Three faults found through the control, after the first audit

All three were found on one development panel (Grunfeld: 10 firms, 20 years, two inputs), in spread cells, where
the control (every firm given another firm's inputs, shuffled within the window) adopted a curve. The
diagnosis scripts were development scripts tied to working copies and are not here; the figures below are
what they printed. The second check (`audit2/`) tests the same claims with scripts that are here.

**1. Early stopping (seed 2, curve of a log ratio, margin 6.55).** The fit stopped at the first step gaining
less than 0.001 in the criterion. Sum over the four folds of the left-out firms' evidence:

    first stopping rule          line -29.80   curve -17.28   gain +12.51   (by fold: -0.02, +12.15, +0.07, +0.30)
    5,000 plain steps each       line -29.49   curve -29.29   gain  +0.20   (by fold: +0.01,  +0.11, +0.00, +0.08)

In fold 1 the curve's fit had stopped after 117 steps at a criterion of 26.55, gaining 0.001 a step; run on,
it stayed near 26.6 to 26.8 for 500 steps and then rose to 37.30. The line's fit reached 40.28 in 117 steps.
The two were being compared at different stages of the same slow climb.

Fix: `fleet18.climb`. Two plain steps, one extrapolation through them (kept only if the criterion there is
no lower than after the two plain steps), until two cycles in a row gain less than 0.0001. On the same fit it
reaches 37.29 in 259 evaluations (line: 40.39 in 136; 4,000 plain steps reach 37.30 and 40.41).

**2. Two optima (seed 2, curve of a difference).** With the new driver the control still adopted, with
+13.13. In fold 1 the two fits had converged, to different optima of the restricted likelihood:

    line    criterion 40.39   noise variance at its floor   random-walk variance 0.18    left-out evidence -14.56
    curve   criterion 26.86   noise variance 0.018          random-walk variance 0.026   left-out evidence  -1.55

6,000 plain steps from the same starts ended in the same two places (40.41 and 26.87). The curve's model
contains the line's, so it has an optimum of the first kind too; it had not found it.

Fix: every candidate other than the line is fitted from two starts, the plain one and the line's fitted
variances, and keeps the higher criterion; if a candidate's plain start ends more than 0.5 above its other
start, the line is tried from the candidate's variances and moves there if that gains more than 0.5, and the
candidates are tried once more from the line's new variances. GAMM is given the same two starts. After the
fix the control's best candidate in that cell has +0.32.

Tried first and dropped: comparing the candidates' means under the line's fitted variances held fixed. The
control then adopted nothing, and neither did the learner where an additive surface was plainly there (seed
3 of the same panel: the best candidate had +1.06, where the additive rival ADD has an error of 0.242 against
the line's 0.569).

**What I took to be a limit (seed 3, the additive kind, 6.60 against a margin of 6.55), and was a third fault.**
With two starts that cell still adopted, and both starts ended at the same fit, so I read it as real: one firm's
window level is 2.49 where the other nine lie between -0.6 and 0.8, and I took the curve of the borrowed input to be
taking that firm up. The second audit (`audit2/AUDIT2.md`, finding 1) showed otherwise: in the two folds that carry
the gain both starts of the additive kind had ended at the lower of two optima of its own criterion (0.55 and 1.41
under), and at its best fit the gain is +0.05. The start "from the line's variances" set the curves' smoothness to 1,
so the candidate did not begin where the line ended.

Fix: a third start for every candidate at the straight line's own fit (its variances, the curves starting flat), the
highest criterion of the three kept; and the straight line itself from five starts, since the audit also found a
fold where the line's one start sat 20 under another optimum. With the registered code that cell keeps the line
(best candidate +0.11) and the additive surface on the panel's own inputs is still taken (+22.90).

The mechanism I had described is real elsewhere. In another cell of the same panel (first windows, seed 6: two
outlying firms) the control leaves the line with +9.57, from every start and with tight stopping, and keeps it when
the outlying level is pulled in. On null fleets made by the audit the learner as audited left the line in 2 of 120
fleets of ten subjects, 0 of 80 of twenty and 0 of 24 of fifty. The learner's evidence was left as it is; this is a
stated limit of the registration (section 8), what expectation B8 counts, and the reason the variant T18f is
registered beside it (the same fits weighed with every left-out subject's own level left free: it keeps the line in
that cell, +3.40).
