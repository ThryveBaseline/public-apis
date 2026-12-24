# ARC-18: corrections to frozen files

Append-only. The frozen files are not changed; what is wrong or missing in them is recorded here and
repeated in the results.

## 1. The last check's report in the freeze is not its final one, and its final one has one more finding (recorded 2026-12-24 05:12 UTC, before any dataset was chosen)

**Where.** `dev/check3/CHECK3_FINAL.md`; the last section of `dev/check3/ANSWERS.md`; `PREREG.md` section 2
("Last, the same instance checked ... one statement was again false as written ... and six were loose. All
seven are corrected"), section 4.5 ("A form that fails in a cell is recorded, not repaired") and section 9,
item 3.

**What happened.** The instance that made the last check writes its report into a file. On 24 December 2026
that file appeared at 05:06 UTC. I read it, took it for the report, answered its seven findings and filed it
at 05:08:03. The instance was still at work: at 05:08:54 it replaced the file with its final report, which
has an eighth finding. I made the freeze commit (`99071e53`) at 05:09:19 and pushed it. Its hand-back
reached me after the push. The error is mine: I acted on a file I had found and not on the report as handed
back. When this entry was written no chooser had been started, no dataset had been named or fetched, and
nothing had been posted about the freeze.

The final report is `corrections/1/CHECK3_FINAL_as_handed_back.md`, unchanged (SHA-256 `97d5a5c9...`
against `f4c04bd5...` for the one in the freeze). It has no A, two B and six C. Seven are the findings of
the filed version under other numbers (1 stays 1; 2 to 7 become 3 to 8) and are answered in
`dev/check3/ANSWERS.md`. The new one is its finding 2, graded B.

**The finding.** In both harnesses the classical chooser refits each classical form without the two ends of
every window. When that refit raises anything, the form is left out of the choice and nothing is written but
a missing entry in the chooser's `ends` (`real18.py` lines 286 to 292, `../arc17/real17.py` lines 195 to
204: `except Exception: pass`). A machine short of memory at that one step would so leave a whole result
file with another chooser, and another figure for CV, than an unbroken run's; nothing in the file says so,
and on a restart the file is read. The same guard hides the failure in a run that is never stopped. The
check made such a file by hand and `pool18.kept` read it (`corrections/1/fin_ends.py`,
`fin_ends_out.txt`); it did not make a fit fail. I have read the two guards and they are as it says.

**What it touches.** No code is changed, and no figure of a rehearsal: in the last rehearsal every one of
the 132 and 20 cells has all 7 and all 5 classical forms in the chooser's record
(`corrections/1/ends18_last_rehearsal_out.txt`). Three statements of the registration say more than is
true:

- 4.5, "A form that fails in a cell is recorded, not repaired": a classical form whose refit inside the
  chooser fails is left out of the choice without a record. A refit whose error is not a number is left out
  the same way, and that one is the code's own and comes back the same.
- 9, item 3, "On one machine and one set of libraries the harness is deterministic": it is, unless a refit
  fails for a reason of the machine.
- 9, item 3, and section 2: a result file "with no failed form or lost cell" is read on a restart. So is
  one in which the chooser silently left a form out.

The expectations that involve the chooser are A5 in part A and B3, B4, B11 and B15 in part B (the main
figure is the lower of two comparisons, one of them with the chooser).

**What is registered here, before any dataset is chosen.** The frozen run is not changed. Added to the
procedure of section 9:

1. After the run and before any result is written, `python3 corrections/1/ends18.py <out>` is run and its
   output is committed with the raw outputs. It lists every cell where a classical form has an error figure
   of its own and no entry in the chooser's record. The script reads result files only; it was written
   after the freeze and tried on the last rehearsal (no such cell) and on two result files changed by hand
   (it finds both: `corrections/1/ends18_two_files_changed_by_hand_out.txt`).
2. If it lists no cell, nothing more is done.
3. If it lists a cell, the results say so first, beside each of A5, B3, B4, B11 and B15 that the cell's
   part enters. Those expectations are scored on the registered run as it is. The datasets concerned are
   then run again once, whole, by the frozen harness on the same machine, as a labelled extra, and both sets
   of figures are given. If the form is left out again, the cause is the code's own; if not, the machine's.
   The verdicts stay with the registered run either way.

**The count in the registration.** "One statement was again false as written and six were loose. All seven
are corrected" should read: one statement false as written, six loose, and one thing in the code that the
text did not say; the seven of wording are corrected in the frozen text, and the eighth is this entry.

**Who found it.** The instance that made the check. It notes that the finding is a remainder of its own
addendum's finding 2, which it had not seen then; the code concerned is older than both.

**Not checked.** This entry and `ends18.py` were not reviewed by another instance. The one-input guard is
in a file frozen with ARC-17 and was the same in that run. By the same rule, the committed result files of
that run and of its late cohort (36 files, 144 cells) hold no cell with a form left out.

## 2. One more run does not tell the code from the machine (recorded 2026-12-24 05:33 UTC, before any dataset was fetched)

**Where.** Entry 1 above, "What is registered here", item 3: "If the form is left out again, the cause is
the code's own; if not, the machine's."

**What is wrong.** One more run cannot settle that. A limit of the machine that lasts would leave the form
out again, and a failure of the code that depends on the numbers can come and go. The frozen harness does
not keep the error it caught, so nothing in a result file tells the two apart.

**What it changes.** That sentence is withdrawn. The rest of item 3 stands: the datasets concerned are run
again once, as a labelled extra, and both sets of figures are given. The outcome is recorded as reproduced
or not reproduced, and the cause as unresolved, unless a separate labelled run that catches and prints the
error shows what it was. The verdicts stay with the registered run, as before.

**Who found it.** The outside reviewer, in the shared channel, after reading entry 1 and before any dataset
was fetched.

## 3. The learner can fail where its straight line runs (recorded 2026-12-24 08:42 UTC, after the registered outcome)

**Where.** Section 4.5: "A candidate kind of the learner whose fit fails is left out of that choice and
recorded; the learner fails in a cell only if its straight line does."

**What is wrong.** The second half is false of the frozen code, and the registered run shows it. To compare
the other kinds with the line, the learner weighs the line's fit to the other folds on the left-out systems
(`fleet18.py`, line 316). That step is outside every guard and has no check that its result is a number. In
one spread cell of `plm/Parity` it raised "Singular matrix" and the learner failed, while the straight line
fitted alone (T18l) ran in that cell with an error of 0.856, where GAMM has 0.872 (`results/multi_log.txt`).
The same step failed the control in the shared cell of `fpp3/aus_accommodation`. A line fitted alone never
runs that step, so the learner can fail where its straight line does not.

The first half is loose in one cell. In the shared cell of `agridat/kreusler.maize` all five other kinds are
recorded as failed, and the line's evidence with the level left free is not a number there
(`readings/read18_out.txt`, R24); the run printed one warning, "invalid value encountered in log", from the
weighing with the level left free. The code drops a kind when either of its two evidences is not finite, so
those kinds may have been lost in that weighing and not in their fits. Not diagnosed.

**What it changes.** No registered figure. The panel with the failed cell has no value and is counted
behind, as the rule says; the readings give the figure with its other two cells in its place (R4). What
changes is the statement: the results say that the sentence did not hold. The outcome block of diagnostic 1
read the sentence as true of the run, on a reading written after the outcome; an appended note in
`diag1/EXPECT.md` corrects it.

**Who found it.** The fresh instance that audited the draft of the results against the outputs, before the
results were committed.

**Not checked.** Why the matrix is singular in those two cells. Whether the kinds of
`agridat/kreusler.maize` were lost in their fits or in the weighing. Whether the unguarded step gave a value
that is not a number in other cells without raising anything: R24 finds no other such value in the result
files, which record the summed evidence and not each fold's.

**Two notes on entry 3, added 2026-12-24 09:02 UTC after the second pass of the audit of the results text.** The entry
above stands as written; these make two of its phrases exact.

- "Outside every guard" means every guard of the learner. The harness has a guard around each whole form,
  and that guard is what caught the error and recorded the learner as failed in the cell.
- The last item under "Not checked" is answered by R24. The result files record each kind's evidence as a
  difference from the line's sum over the folds (`fleet18.py`, where `rel` is made), so a value that is not
  a number in any fold of the line's weighing would leave the line's own recorded entry not a number. R24
  finds that in one cell only, the one named above.
