# ARC-17: what was done about the audit's findings

Written before the freeze. The findings are in `AUDIT.md`; the files as audited are in `preaudit/`. `fleet17.py`
and `syn17.py` were not changed after the audit.

## The effect on the development figures

Mean advantage of the tool over three development datasets, spread cells (positive: tool ahead).

| Against | As audited | After the repairs |
|---|---|---|
| ALONE | +0.797 | +0.797 |
| MEAN | -0.055 | +0.008 |
| SCALE | -0.153 | -0.058 |
| SMOOTH | -0.001 | -0.268 |
| CV (outside chooser, classical forms) | -0.013 | -0.195 |
| BESTC (best classical in hindsight) | -0.225 | -0.268 |
| CVALL (outside chooser, tool on its list) | -0.096 | -0.155 |
| OLD | +0.382 | +0.382 |
| shared cells, against CV | +0.177 | +0.068 |

By dataset against CV: ChickWeight +0.10 to -0.19, Theoph +0.28 to -0.16, DNase -0.42 to -0.24. The repairs that
moved these are F1, F3 and F4. The tool's own errors did not change in any cell. F1 and F3 had favoured the tool. F4
had favoured MEAN and SCALE: run to their own fit, their error rose in 9 of the 12 development cells.

## Finding by finding

| | Finding | What was done |
|---|---|---|
| F1 | The choosers' refits used a noise floor and a scaling computed with the held-back ends | Repaired in `real17.cell`: each refit is rescaled by its own N - 1 points and chooses its own noise floor. Checked: with only the held-back end changed, no form's refit moves by more than 4e-12 fleet spreads (12 cases, 8 forms). |
| F2 | Held-out inputs enter the input scaling; the text said no held-out value does | Text (4.3): no held-out outcome; held-out inputs do, and why. |
| F3 | SMOOTH did not pool the level; its grid stopped at 1000 | Repaired in `real17.smooths`: the level's spread is chosen with the other two by the same likelihood, and the grid for all three runs 0 to 1e6. Checked against the auditor's independent dense model on five development cells: the same three spreads, predictions equal to 1e-13. |
| F4 | MEAN and SCALE stopped after 30 sweeps | Repaired in `real17.pooled_curve`: MEAN is solved exactly; SCALE runs until no fitted value moves by more than 1e-9 (at most 20,000 sweeps). The rule is in the text (4.4). |
| F5 | A tool form may adopt up to four terms; the text said one curve | Text (sections 1, 3, 4.4), with the rule that the smallest shape within 3.0 of the best is taken. The code is unchanged: development ran with four rounds. |
| F6 | The synthetic runner keeps ARC-16's threshold and the known noise; section 3 gave the formula | Text (sections 3 and 5): the synthetic world keeps 14.7 and the known noise for every arm, as in the development checks. |
| F7 | Harness failures were listed but not counted against the tool | Repaired in `analyse17.py`: they are counted behind in every count and stand in E1's denominator. |
| F8 | No rule for a rival that fails | Text (4.5) and code: the cell is left out for that rival and marked; a chooser fails where nothing can be refitted; failed control cells leave E9; a failed TOOL cell counts as no adoption in E10. |
| F9 | A dropped candidate blocked a later one with the same item name | Repaired in `pool17.py`: an item name is taken only by a candidate that reaches the harness. Text (4.1, 4.2) says what "same content" is. |
| F10 | The rule on held-out observations per subject cannot fire | Text (4.2). The code is left in. |
| F11 | A file already present was not fetched; E13 to E15 scored on fewer than six results; OLD differs from the frozen ARC-16 file in two rules | `run17.sh` refuses a data folder that is not empty; the synthetic statements are scored only with six results; text (section 5) names the two differences. |
| F12 | A first window that is constant across the fleet crashed the harness and lost the other cells | Repaired in `real17.py`: such a cell fails with a stated reason, every cell runs under its own guard, and a chooser with nothing to choose from fails without an error. Checked on the auditor's file: the shared cell is lost, the three spread cells run. |
| F13 | Rows with an empty or `NA` subject are skipped silently; `1_000` read as 1000 | Text (4.2) states the row rule; underscores are no longer read as numbers. |
| F14 | Ahead and behind were counted on rounding differences | ALONE now takes the same further step on the class shares as a search that adopts nothing, so the two are equal exactly (checked: 255 of 255 such cells in the auditor's 26 made-up files), and differences under 1e-6 are counted level. |
| F15 | The analysis stopped with an error when no dataset was in | Repaired: a figure that cannot be computed gives "not scored"; E1 fails when every dataset is lost. The auditor's nine crafted cases were rerun on the repaired script: all exit 0. |
| F16 | Seeds 1771 1772 1773 gave two pairs of synthetic streams one design | Seeds are now 1771 1780 1800 (the generator's offsets give stream seeds 1781 to 1786 and 1800 to 1804). |
| F17 | The shuffled control adopts on large fleets | Not repaired. Registered as found: E9 is now for fleets under 100 subjects, E9b predicts adoptions on fleets of 200 or more, and section 7 says what an adoption by the control does and does not show. |
| F18 | `run17.sh` failed closed with a relative output folder | Repaired: the three paths are made absolute. |

## What the auditor did not see

- Added to the staged files after its copy was taken and before it reported: the FALLBACK arm and E16, E17, E18 in
  `analyse17.py` and the text, and the three-way split of the index in the text and the brief.
- Added after it reported: E4b, E9b, E17b, the count of the control's adoptions by fleet size, and every repair above.

These were checked by me only: the auditor's crafted cases for the analysis, its 26 made-up files for the harness
(every one exits 0 with no failed form; one cell lost by rule), the three checks named in the table, and a rerun of the
development datasets, which is the record in `real_dev.txt`.

## One thing the audit did outside its instructions

Its first test of the pool runner named a file it had not put in place, so the runner asked the public index for it
once and got a 404. Nothing was fetched, and no dataset was opened.
