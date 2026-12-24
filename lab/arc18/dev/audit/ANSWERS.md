# Answers to the audit of the first draft

The audit (`AUDIT.md`, by a fresh assistant instance confined to a copy of the draft, `arc18/` here, and four
development datasets) ranked one finding A, seven B and nine C. Each is answered below with what was changed.
"Registered" means the files frozen with this registration, one folder up.

| | finding | answer |
|---|---|---|
| 1 | A. The rival GAMM had a one-part deviation along the order value, the learner two; that alone was the learner's lead on one panel | Accepted. `real18.gamm` now builds its drift with `fleet18.drift`, the same two parts, one variance each. A form without drift (T18d0) is in part B with an expectation (B14), so the drift's share can be read. A three-input world with a random walk for each subject is in the planted check (check g). In the registered rehearsal the learner is at -0.04 against GAMM on that panel, where the draft had +0.22. |
| 2 | B. The additive kind and the curves of combined arguments had exactly singular designs held by a ridge | Accepted. `fleet18.reduce` removes the redundant directions of every candidate before it is fitted; `fit` takes the penalty matrices in the reduced coordinates. |
| 3 | B. The text said the drift continues a slope; with several inputs nothing does | Accepted as a fault of the text. Docstrings and sections 2 and 8 now say that no form of part B carries a system's own straight trend along the order value. The order value was not added to the learner and the rival: the audit's own witness shows it is not a clear gain on two panels (-0.084, -0.092 on spread windows). |
| 4 | B. RC stopped at its cap before converging | Accepted. `real18.rc` is now the learner's routine with a straight-line mean and no drift, and records its evaluations and whether the cap was reached. The audit found the converged RC equal to that routine's fit. |
| 5 | B. The log ratio had no working floor | Accepted. `analyse18.py` counts every error as at least 0.001 before a ratio. An input equal to the outcome is now refused by the pool rule of finding 6. |
| 6 | B. A line whose order column was its outcome column ran, and blocked a sound later line | Accepted. `pool18.py` leaves out a candidate unless its subject, order, input and outcome columns are all different columns, before it can block another. |
| 7 | B. The list builder stopped at the first line that was not a candidate, had no cap, and the label order was not fixed | Accepted. `build_pool18.py` passes over lines that are not candidates and counts the first twelve of an answer; section 4.1 fixes the label order and says what happens to an answer with no candidates. "Goes first in the order" is now "is the first label". |
| 8 | B. The count of seen datasets did not match the list's labels; two datasets without a signature | The text was loose, the list is complete. Section 2 now names every group. Of the 43 datasets behind the 44 names, 41 have their own signature, one is a second candidate with the content of another, and one (CO2) is excluded by name only: the frozen reader returns nothing for the file of that name at the pinned commit. |
| 9 | C. Harness failures counted more narrowly than the text said | The text now says what the code does (section 4.5). |
| 10 | C. B8 did not say which cells | "Shared and spread" is now in B8, in section 5 and in the printed line; the count is also printed by fleet size. |
| 11 | C. The level of the interval was not stated; no "clearly ahead" line | 95% is stated (section 4.5); the verdict is printed and is an expectation (B15). |
| 12 | C. Fits stopped 0.04 to 0.26 log units short | This turned out to matter more than a C: see `../README.md`, "Two faults found through the control". The stopping rule was replaced. |
| 13 | C. Control: some subjects kept their own inputs; padded slots; it tests unsmooth inputs only | The control is now a derangement. Padded slots affect only the control's error, which no expectation uses: unchanged. Section 5 and section 8 now say that the control counts adoption on inputs shuffled in time and does not bound it for smooth inputs. |
| 14 | C. The chooser's refits used the window's ranges only | The refits are now given the held-out inputs for knots and log scales, as the scored fits are. |
| 15 | C. The planted check covers less than the text leaned on it for | A world with three inputs and a random walk was added; section 4.6 says what the check does not cover. |
| 16 | C. Content is recognised only in the same columns and units | Stated as a limit (sections 4.2 and 8). |
| 17 | C. (a) a figure without its table; (b) one failing kind failed the learner whole; (c) T18 against T18s carries the larger margin | (a) the sentence was rewritten without the figures; (b) a candidate kind whose fit fails is now left out and recorded, and the learner fails only if its line does; (c) stated in section 8. |

Design remarks of the audit: the drift's share is now readable (T18d0, B14); that no form has a time effect is
stated as a limit (section 8).

The witness scripts in `work/` are the audit's own, unchanged. They load the code from `../arc18` (the draft
as audited, here) and `../arc17` (the two frozen files of the earlier experiment) and data from `../data`
(four public datasets, not copied here: lme4/sleepstudy, agridat/kenward.cattle, plm/Grunfeld, plm/Gasoline at
the pinned commit, saved as `<package>__<item>.csv`). In `AUDIT.md` two path strings were altered for
publication: the audit folder's location is written `<SCRATCH>`, and one folder name in a witness path is
written `tmp_`.
