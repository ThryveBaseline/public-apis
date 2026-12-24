# Answers to the third check

`CHECK3.md` is the report of a fresh assistant instance that saw the registration text, the code, the last
rehearsal's raw outputs and the development record, and nothing of my working notes. Its brief is `BRIEF.md`.
It was asked to check the text against the code and the outputs, and the code changed since the second audit.
It graded one finding A, one B and ten C. All twelve are accepted. The report is here unchanged.

| # | finding | what was done |
|---|---|---|
| 1 | A. "The three panels with three inputs" are four, and the one left out of the 7-knot check is the one that carries the learner's lead; there 6 knots is the rival's worst grid of the three | Sections 2 and 8 are rewritten with the check's figures: four panels; my check covered three; on the fourth, 6 is the rival's worst of the three (by 0.034 in mean log error against 5, by 0.010 against 7); over the twelve spread cells 6 is the rival's best in the mean (7 worse by 0.036, 5 worse by 0.097) and on three panels of four. The grid stays at 6, as the check also concludes. I then ran my own script on the fourth panel at 6 and 7 knots (`../checks/knots7_produc_out.txt`) |
| 2 | B. A control whose evidence takes a curve, and whose fit of that curve to the whole fleet then fails, was counted as having kept the line | `analyse18.py` now counts a control by its choice: `kind_by_evidence` for T18n and `kind_by_level_free` for T18fn, in B8, in B16 and in the line by fleet size. Section 5 says so, and says that the kinds T18 "takes" (B10) are the kinds that made its predictions. No cell of any rehearsal is touched: no kind failed in them |
| 3 | C. Two figures given as the second audit's are not in its report | 0.13 at 7 knots is given as my own check, in section 2 and in the docstring of `real18.gamm`. +9.52 is given as the audit's figure and +9.57 as the registered code's, for which the starts and the tight stopping were not tried again |
| 4 | C. "31" on one first-window cell reads 33 in the last rehearsal | Corrected |
| 5 | C. "No final fit of the learner reached its cap": one final fit of the straight line alone did; and with a cap of 1,600 some kept cross-fits are still at the cap | One clause for each in section 2, and the check's figures for the one GAMM fit at its cap (0.1208 against 0.1203 with caps of 1,600 and 6,400) |
| 6 | C. Sections 5 and 7 read B16 as a comparison; it is a threshold | Section 5 says B16 is for the variant's control the threshold that B8 is for the learner's, and that the two counts side by side make the comparison. Section 7 now reads "B16's count is at least B8's" |
| 7 | C. "The learner hardly moved" between the last two rehearsals: on one panel it moved by as much as the comparison did | Rewritten with the check's figures: the learner took another argument in one cell of that panel and went from +1.46 to +1.38 against OWN and from +0.00 to -0.07 against ADD; of the fall from +0.128 to +0.035 about 0.02 is the learner's and the rest the rival's |
| 8 | C. "The additive kind alone went from 0.697 to 0.805" stands where the third start is discussed, and the third start did not make that move; 0.697 is in no file | The figure came from a development run whose output I did not keep. The sentence is taken out. In its place stands the case of finding 7, which is in the rehearsal files |
| 9 | C. `build_pool18.py`: a table row is passed over in silence; a line with every field in quotation marks, or with a list marker and no blank, becomes a broken candidate; section 4.1 words the duplicate rule otherwise than the code | Three changes: quotation marks, backticks and stars are taken off each field; a list marker is taken off with or without a blank after it; a passed-over line that holds a plus sign or a vertical bar is printed. Section 4.1 words the duplicate rule as the docstring does (a second line for the same package and item). Tested on 26 lines, each alone (`../checks/pool_lines.py`, `pool_lines_out.txt`). The table row is still passed over, and now shows in the record |
| 10 | C. "-0.283" is the ARC-17 learner, not its form restricted to one curve | "(curves only)" is dropped in that row |
| 11 | C. "Deterministic" holds on one machine and one set of libraries; the rival's step amplifies rounding, and the planted check passes its closest condition by 0.0055 | Section 9 says so, says that the run is made on the machine and libraries of the last rehearsal, and says what is done if the planted check fails (the run stops, nothing is fetched or scored, the failure is the outcome, any change is a new registration). Section 8 has a limit on rounding in the rival's step. The planted check gave the same figures in every digit in two runs on this machine, apart from the seconds |
| 12 | C. (a) what is left of the lead over GAMM is one cell, not one panel; (b) the rival's third start is not "flat"; (c) "Both were found" under a heading of three | (a) A bullet of its own in section 2: +0.673 in that cell, -0.003 without it. (b) The phrase stood in the docstring of `real18.gamm`, not in the registration's table; the docstring now says the surface starts in the null space of its penalty. (c) Corrected |

On what the check lists as not checked:

- `FREEZE.sha256` is made at the freeze by listing every file of the folder but itself, with the two frozen
  files of the earlier experiment that the code imports. A rehearsal has a short list of its own (the code and
  the emptied exclusion list); the `CHOOSER_BRIEF.md` in its freeze record is the earlier experiment's.
- The index, its hash and the real fetch are checked by the run itself and were exercised in every rehearsal.
- The figures of earlier versions that are in no file (section 2's first table) stay marked as what
  development scripts printed.

`work/` holds the check's witness scripts unchanged and, in `work/out/`, what they printed. The scripts load
the code as the check saw it from copies of its own (`work/arc18`, `work/arc17`), the development panels from
`data/` and the rehearsal's raw outputs from `rehearsal_out/`; those folders are not copied here, nor are two
listings of the code changes since the second audit (the same listing twice, 55 KB).

## The addendum: code changed after the check's copy was taken

After the copy for the check was taken, and before its report came, I made two changes it had not seen: part B
takes at most 100 subjects of a panel in place of 300, and the run can be taken up again after the machine
stops it. With the changes its findings 2 and 9 called for, that made five changed files
(`changes_after_check3_diff.txt`). The same instance reviewed that listing in the same folder; its report is
`CHECK3_ADDENDUM.md`, unchanged. No finding is graded A, two B, five C. All seven are accepted.

| # | finding | what was done |
|---|---|---|
| 1 | B. A restart takes what lies in the two folders on trust; nothing ties them to this run | At a first start `run18.sh` writes `run_id.txt` into the output folder: the SHA-256 of the freeze list, of the two pool files and of the data folder's path. With `resume` it stops unless that file is there and agrees. `analyse18.py` prints for each part how many candidates were read from a stopped start. A file put into the folder by hand under a candidate's name would still be read, and carries the mark |
| 2 | B. A result file that records a failure the stopping machine caused (a form that ran out of memory) would be read | `pool18.kept` does not take a file that records a failure (a lost cell, or a form without an error figure): that candidate is fitted again. A failure of the code comes back the same |
| 3 | C. A fetch that failed in the stopped start is tried again, which can change which of two candidates for one item is in | Said in section 9: the last start's fetch counts |
| 4 | C. A download is not flushed to the disk before it takes its name | `os.fsync` before the rename |
| 5 | C. The appended logs do not show where a second start begins | On a resume one line is written into each log before its step |
| 6 | C. Marks around the names of a list joined with + are stripped at the two ends of the field only | Marks are taken off each name of such a list; typographic quotation marks and the two long dashes are known as marks; a line in which a field still holds a mark is passed over and printed (`../checks/pool_lines.py`: 26 lines, each alone) |
| 7 | C. Three lines still speak of the kind used where the count is of the choice | The two lines of the analysis say "the control's evidence kept"; the harness's log line prints what the two controls chose |

These last changes were not reviewed by another instance. What I did in its place: I ran the addendum's own
witness scripts again on the files as frozen, in a copy of its folder (`work/out_final/`, beside what they
printed for the files it reviewed, `work/out/add_*.txt`). They differ where the fixes are and nowhere else:
a resume into folders that do not exist is refused, as is one with other pool files
(`add_sh_other_pool_files.txt`; in the addendum's own test the four pool files have the same content, so I
gave them different content); the logs carry the line; the file recording a memory failure is not read and
the candidate is fitted again with the figure of the unbroken run; the half-mended lines of finding 6 are
whole candidates; the analysis prints the new wording and the count of candidates read; the draw of 100
subjects is unchanged. The last rehearsal (`../rehearsal/`) was then made with the files as frozen, stopped
twice on purpose and taken up again.

On what the addendum lists as not checked: the passages of the text it names as no longer agreeing with the
code were already rewritten when it wrote (it held the text of the first check); the run time with 100
subjects is not known, which is why the run can be taken up again; a power cut cannot be tried here.

## The last check: the text changed since the third check, against the files as frozen

Before the freeze the same instance was given the whole tree as it would be frozen, the two listings of
what I had changed in the registration and in `../README.md` since its copy, and the output folders of the
fourth and of the last rehearsal, and asked for one thing: is every changed statement true of the files.
Its report is `CHECK3_FINAL.md`, unchanged: no A, one B, six C. Its scripts are `work/fin_*`, what they
printed `work/out/fin_*`. All seven are accepted.

| # | finding | what was done |
|---|---|---|
| 1 | B. Twice I wrote "the one panel where the learner leads" of the fourth three-input panel. The learner is ahead of the rival on two of the four (+0.29 and +0.07), and the second was in my 7-knot check | Both now read "the panel that carries the learner's lead", as a third place already did. It stood in the very bullet that corrects my false statement about these panels |
| 2 | C. "the cap is not the cause (above)": the evidence comes after it | "(below, with the fits)" |
| 3 | C. "a result file that records any failure is not read" says more than the code does: a file that records a candidate kind left out after a failed fit is read (that failure is the code's own and comes back the same) | "a failed form or a lost cell", in section 2 and in section 9 |
| 4 | C. "seventeen lines" in two places; the filed output holds 26 | Corrected in both |
| 5 | C. "its error rose by 0.07 to 0.08" reads as the one cell's rise; it is the fall of the panel's figure, a mean of three cells | Reworded in section 8 and in `../README.md` |
| 6 | C. The record of each part is not "equal but for the seconds": it holds none, and differs by the mark of the datasets read | Reworded in `../README.md`, twice |
| 7 | C. (a) the script that made `out_final/add_sh_other_pool_files.txt` was not filed; (b) the two `add_sh` outputs begin "run18.sh is the file of after/arc18", while they show the frozen script; (c) `../checks/resume_out.txt` calls the fourth rehearsal the last | (a) filed as `work/add_sh_test_other_pool_files.sh`: the addendum's script with one line changed, so that the four pool files differ in content. (b) in the copy of the check's folder where I ran them, `after/arc18` held the files as frozen, so the line is true of that copy and misleading here. (c) said in `../README.md`; the output is left as printed |

Seen in passing by the check, and taken up: "each log has a line where a start begins" now says a start
with `resume`; the times of the two rehearsals differ (the largest panel 1,460 s and 1,713 s), which
`../README.md` now says; a list of inputs ending in a plus sign becomes a candidate with an empty name,
which `pool18.py` then drops as a file that could not be read in the named columns.

One word of one witness script was changed by me before filing: in `work/fin_counts.py` a key name the
script looks for in the planted check's output, and which that output does not hold, was replaced by another
that it does not hold either. The script prints the same.

These seven corrections are of wording. Nothing in the code changed after the last rehearsal, and the eight
code files are those whose hashes stand in `../rehearsal/code_sha256.txt`. The corrected sentences were not
checked again by another instance.
