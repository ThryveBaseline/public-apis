# Third pass: audit of the changes to the ARC-18 results text after the second report

Scope: only the diff from the text read in the second pass, and the files changed or added with it:
`readings/read18.py` and `readings/read18_out.txt` (R27 to R31 and two notes), `readings/same_rows.py` and
`readings/same_rows_out.txt`, the two notes under entry 3 of `CORRECTIONS.md`, and the supplied copies of
`choosers/README.md` and `dev/README.md`. Unchanged text was not read again. Same rules as before: no model
fitted, no network, nothing written but this report and the auditor's own scripts (`audit_work/`, kept with
the audit copy and not in the repository). Paths are relative to `lab/arc18/`.

## What was run again

- `readings/read18.py` on the saved result files gives `readings/read18_out.txt` (R1 to R31 and the notes)
  byte for byte. The script and its output are unchanged up to R26; R27 to R31 and the notes are appended.
- `readings/same_rows.py`, with the three commands its output shows, gives `readings/same_rows_out.txt` byte
  for byte.
- R27 to R31 were made again with the auditor's own code, with the datasets kept in file order for the
  intervals. Every figure agrees.
- The supplied copy of `dev/README.md` has the sha256 that `FREEZE.sha256` lists for it. Both supplied
  README copies are byte for byte the files of the first folder given to the audit.
- `CORRECTIONS.md` differs from the second copy only by the appended notes.

## 1. The 14 findings of the second pass

| No. | Class | Status | Note |
|---|---|---|---|
| 35 | OVERREACH | met | Section 2 now gives the count on each measure and the figures without the two datasets; all agree with R27. One word leans the other way (finding 50). |
| 36 | OVERREACH | met | Both ends are given; +0.000, +0.051 [+0.008, +0.102] and +0.023 [-0.002, +0.055] agree with R19 and R28. |
| 37 | OVERREACH | met | The sentence taken is the one the second report proposed. It gives a count without its measure (finding 49). |
| 38 | OVERREACH | met | Cautions and section 12 give 4 behind by more than 0.1, 14 ahead by more than 0.1 and the median +0.096 (R29). "About 0.01 or less" for three panels is right; the second report's "0.010 or less" was not exact (the third is -0.0101, and R29 counts two within 0.01). |
| 39 | OVERREACH | met | "No worse than the line (+0.046 on average, ahead in 7 and behind in 7)" agrees with R20. |
| 40 | OVERREACH | met | Sections 5 and 13 say "looks numerical", "likely" and "not diagnosed" for the departure that B8 counts. |
| 41 | UNSUPPORTED | met as far as it can be checked here | The hash verifies on the supplied copy. That both files are in the repository, and the archive rule, rest on the author's account; the folder is consistent with it (the first copy holds exactly two files of that name, the second none). |
| 42 | OMISSION | met | Both additions are in section 14's list. |
| 43 | NIT | met | The measure is named in the cautions and in sections 3, 12 and 13; 12 and 17, 11 and 17 agree with R30. See finding 51. |
| 44 | NIT | met | "By year or quarter", "spread cells" and the borderline counts (13 of 62 and 12 of 27) are in. |
| 45 | NIT | met | The validation is no longer given as the cause; "level on 12" and "in the spread cells" are in; the note on R17's headings is in `readings/read18_out.txt`. |
| 46 | NIT | met | 4,360 subject-years, 1.2e-7 and the 330 rows agree with `readings/same_rows_out.txt`. Two phrases taken from the second report are not exact (findings 52 and 53). |
| 47 | NIT | met | Both ends are given in the cautions and in section 2; +0.107 agrees with R31. |
| 48 | NIT | met | Both notes under entry 3 are accurate: the harness has a guard around each form (`real18.py`), and `fleet18.py` records each kind's evidence as a difference from the line's sum, so R24 answers the last "Not checked" item. |

## 2. New findings

No figure in the diff is wrong. Every new or changed figure was checked against R27 to R31, R17 to R22,
`readings/same_rows_out.txt` and `readings/same_panel_out.txt` and agrees. The seven points below are about
wording. Findings 49, 52 and 53 are in sentences the second report itself proposed, and the fault is that
report's.

### OVERREACH

**49. Section 12, first bullet (leans against the learner).** "Where every window is at the start it is
behind SMOOTH on 23 of 36 datasets with one input, by a mean that two datasets carry, and the registered
expectation failed." The count of 23 is on the registered measure. On median absolute error the learner is
ahead of SMOOTH on 19 of the 36 and behind on 17 (R27). This is the slip of findings 35 and 43 again, in the
other direction. Replace the sentence with:

> Where every window is at the start it is behind SMOOTH with one input on 23 of 36 datasets on the
> registered measure (on median absolute error it is ahead on 19 of 36), by a mean that two datasets carry,
> and the registered expectation failed.

### NIT

**50. Section 2, first bullet (leans for the learner).** "Against the classical chooser it is -0.290 [-0.633,
-0.015], which is also those two datasets". Against ALONE nothing is left of the mean without the two
(+0.000); against the chooser a third of it is left (-0.096, with an interval that includes 0). Replace the
sentence with:

> Against the classical chooser it is -0.290 [-0.633, -0.015], which is mostly those two datasets: -0.096
> [-0.276, +0.069] without them, 17 ahead and 17 behind (R27).

**51. Cautions and section 13, the counts against GAMM on the two other measures.** The registered count is
given with its sign test (p = 0.024); the two others are given bare, and 11 and 17 do not add to 29. By R30's
counts one panel is level on the share within 0.25, and its sign tests give p = 0.46 and 0.34. In the cautions, replace the sentence
with:

> That count is on the registered measure; on median absolute error it is 12 ahead and 17 behind, on the
> share within 0.25 it is 11 and 17 with one level, and a sign test tells neither from an even split
> (p = 0.46 and 0.34; R30).

In section 13, replace the sentence with:

> On the two other measures the count is 12 ahead against 17 behind and 11 against 17, and a sign test
> tells neither from an even split (p = 0.46 and 0.34).

**52. Section 10, the new sentence on the content rule.** "Differ in the ninth significant digit" is too
narrow. Written to nine significant digits, which is what the rule compares (`pool18.py`, `signature`;
`PREREG.md`, lines 323 to 324), the outcomes differ in 4,062 of the 4,360 subject-years; written to eight they
still differ in 1,689 and to seven in 217 (the auditor's counts). The conclusion stands, and the committed
output carries it. Replace the sentence with:

> The outcomes of the pair under two names differ by up to 1.2e-7 (`readings/same_rows_out.txt`), which is
> inside the nine significant digits that rule compares, so it would not have matched the two files inside
> one part either.

**53. Cautions, the pair inside part A.** "All 330 rows of `admiral/admiral_adlb` are rows of
`pharmaversesdtm/lb`" reads as 330 rows of the larger file. `readings/same_rows_out.txt` has 240 distinct
keys among the 330, and one row for each key in the larger file. Replace the sentence with:

> Within part A, each of the 330 rows of `admiral/admiral_adlb` has a row of `pharmaversesdtm/lb` with the
> same patient, test, study day and value (240 distinct rows; the other 90 repeat one of them): the smaller
> file is drawn from the larger.

**54. Section 14, the account of the second pass.** Three sentences.

- The quotation `"carry"` is not the text's word. Replace the first sentence of that bullet with:

> I had written that against the chooser "the mean is carried by four panels" and left out only the high
> end.

- "The figures the second report gave and this text now cites were made again from committed code" has one
  exception. Replace the sentence with:

> The figures the second report gave and this text now cites were made again from committed code (R27 to
> R31, `readings/same_rows.py`) and agree with the report's; the counts with the borderline panel moved (13
> of 62 and 12 of 27, section 6) rest on the auditor's classification and were not made again.

- "Two notes were added" counts places, not notes. Replace the sentence with:

> Notes were added for its smaller points: two under entry 3 of `CORRECTIONS.md`, and two at the end of
> `readings/read18_out.txt`, on R17's headings and on R24.

**55. Section 11, the list of reading scripts.** The sentence that names the scripts that fit nothing does
not name the new one, which also fits nothing (it reads two files and compares rows). Replace the sentence
with:

> The reading scripts (`readings/read18.py`, `readings/same_panel.py`, `readings/same_rows.py`,
> `posthoc1/read_ph1.py`) fit nothing and were committed with their outputs.

## 3. Section 14, the account of the second pass

Accurate apart from finding 54. What the pass ran, 34 of 34 met, 14 new findings with no wrong figure, the
split into 6, 1, 1 and 6, "five of the six" taken from the first report's suggestions and "four of the six"
leaning against the learner all match the second report. Each of the six bullets states its finding
correctly, and the six other quotations are the earlier text's words. The addition to "What the audit could
not check" is right.

For the placeholder, if wanted:

> A third pass (`audit/AUDIT_REPORT_3.md`) read only the changes made after the second. It ran
> `readings/read18.py` and `readings/same_rows.py` again and got their outputs byte for byte, made R27 to
> R31 again with its own code, and found all 14 findings met and no wrong figure; it made seven points of
> wording, three of them on sentences the second report had itself proposed, and one of those gave a count
> against the learner without its measure (section 12).

## 4. Not checkable here

- That `choosers/README.md` and `dev/README.md` are in the repository, and the rule that leaves files of
  that name out of archives.
- `audit/README.md` and what section 15 says of it: it is not in the folder given to the audit.
- That the third versions of the files are committed, and the time on the notes in `CORRECTIONS.md`: no list
  of commits was given for this pass.
- Everything in the earlier reports' lists still stands.
