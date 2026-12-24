# Answers to the second audit

The second audit (`AUDIT2.md`, by a fresh assistant instance confined to a copy of the code as it stood after the
first audit and the two faults found through the control, `arc18/` here; what it was asked is in `BRIEF.md`)
ranked two findings A, one B and six C, and confirmed seven of the nine changes it was asked to test. Each
finding is answered below. "Registered" means the files frozen with this registration, two folders up.

| | finding | answer |
|---|---|---|
| 1 | A. The evidence still depended on which optimum a fit had found, and the one control adoption of the rehearsal was such a case: +6.60 as coded, +0.05 with the additive kind at its best fit | Accepted, and my reading of that cell (in `BRIEF.md`: an outlying subject taken up by a curve) was wrong for it. Every candidate now has a third start at the straight line's own fit (its variances, the curves starting flat) and keeps the highest criterion of the three; the straight line itself is fitted from five starts (the plain one and four away from it) and keeps the highest. The rule that moves the line to a candidate's optimum, which the audit found to work, is unchanged. With the registered code that cell keeps the line (best candidate +0.11); the additive surface on the same panel's own inputs is still taken (+22.90), as are the two adoptions on the other panel the audit used. The audit's caution stands and is in section 8 of the registration: the fit with the highest criterion is not always the one with the better left-out evidence, and what the third start buys is that a candidate climbs from where the line ended. |
| 2 | A. With three inputs the rival's grid of 5 knots an input cost it as much as the learner's whole lead on the one three-input panel at hand (GAMM's own error 0.17 lower in log with 6 knots), and left it 0.34 behind the learner's additive kind on a planted additive world | Accepted. The rival has 6 knots an input with three inputs (216 columns). I measured 7 as well on the audit's two planted worlds: behind the additive kind by 0.337, 0.207 and 0.129 at 5, 6 and 7 knots on the first, 0.132, 0.095 and 0.077 on the second; a fit at 7 takes three and a half times as long as at 6 (72 s against 20 s for 40 subjects), and the fleets of this test can have 300. So 6, with the remaining gap stated in the registration. The first of those worlds is now in the planted check (check h), which prints the rival's gap. |
| 3 | B. False adoption is rare on null fleets (2 of 120 fleets of ten subjects, 0 of 80 of twenty, 0 of 24 of fifty), but the control can leave the line by taking up an outlying subject's level, and one such case is real (a second cell of the same panel, +9.52, stable to starts and to stopping) | Accepted as a limit, with the audit's rates, in section 8. The learner's evidence is left as it is: the audit itself calls the guard it found (the left-out subject's own level given a flat prior) a change of the learner, and it was tried on seven cells. That guard is registered as a variant instead, T18f, with its own control T18fn and two expectations (B16, B17), from the same fits as T18, so that fresh data say whether it should replace the evidence. I fixed this before running it: T18 stays the registered learner whatever the rehearsal shows. The description of the control no longer says there is nothing to find. |
| 4 | C. "At the cap" counted the whole-fleet fit only | The record of a choice now holds the number of kept cross-fits that reached the cap and the start each kept cross-fit came from; the analysis prints both. |
| 5 | C. RC is converged in its criterion, but where the criterion is flat its predictions are not pinned | RC is now the best of the same five starts as the learner's straight line. That does not pin a flat criterion, and the description of RC says so with the audit's figure. No verdict leans on RC. |
| 6 | C. Two sentences of the analysis were wider than the code | Both reworded: a control cell that failed is in neither the count nor its base (also in B8's text); the floor stops a mean moving without bound, not by more than other datasets can. |
| 7 | C. The list builder counted lines that are not candidates and lost real ones in silence | A line now loses stars, quotation marks, a full stop at its end, a bullet or bracketed number at its start and blanks around a plus sign before it is tested; a byte-order mark and bytes that are not UTF-8 no longer stop it; the brief's header and example are not candidates; a second line for an item already in the answer is dropped before the twelve are counted; passed-over lines with four or more commas are printed. A table row, or a line with a comment after it, is still passed over, and now shows in the record. |
| 8 | C. Only two kinds of error were caught; a failed retry of the line was booked against the candidate | Any arithmetic error is now caught with the two; if the line's retry from a candidate's variances fails, the line stays where it was and the candidate is kept. |
| 9 | C. A candidate found not eligible by the harness still blocks a later line for the same item | Said in section 4.2. |

Not checked by the audit and still not checked by anyone but me: the registration text against the code (done
by a third fresh instance before the freeze, see `../README.md`), the three development panels that were not in
its folder, the real fetch, and fleets above 50 subjects.

`work/` holds the audit's witness scripts unchanged and what they printed. Its printed files were named
`out_*.log`; they are `out_*_log.txt` here, and the folder of fabricated pool files its scripts make as they run
is not copied. The scripts load the code from `../arc18` (the code as audited, here), the two frozen files of
the earlier experiment from `../arc17` and four public datasets from `../data` (lme4/sleepstudy,
agridat/kenward.cattle, plm/Grunfeld, plm/Gasoline at the pinned commit, saved as `<package>__<item>.csv`);
neither of the last two folders is copied here.

Added after these answers were written, before the freeze:

- Finding 2: I then tried 7 knots on the three real development panels with three inputs
  (`../checks/knots7_out.txt`): worse for the rival than 6 in seven of nine cells, by 0.051 in mean log error.
  The reference implementation's default for a tensor-product smooth is 5 an input. 6 stays.
- The rival's sums were rewritten as matrix products for speed, the same arithmetic in another order
  (`../checks/gammeq_out.txt`).
- The limit on subjects in part B was lowered from 300 to 100, for run time (the sentence above about fleets
  of 300 was written before that), and the run can be taken up again after a stop (`pool18.py`, `run18.sh`).
- The last rehearsal and what the fairer rival changed in it: `../README.md`.
- The check of the text and of these changes by a third fresh instance: `../check3/`.
