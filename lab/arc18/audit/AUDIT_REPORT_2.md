# Second pass: audit of the revised ARC-18 results text

Scope: the revised text, the diff from the draft, and the folder as now committed (`CORRECTIONS.md` entry 3,
the note appended to `diag1/EXPECT.md`, readings R17 to R26, `readings/same_panel.py`). Same rules as the
first pass: no model fitted, no network, nothing written but this report and the auditor's own scripts
(`audit_work/`, kept with the audit copy). Paths are relative to `lab/arc18/`.

## What was run again

- `readings/read18.py` on the saved result files gives the new `readings/read18_out.txt` (R1 to R26) byte for
  byte. `readings/same_panel.py` on the four fetched files gives `readings/same_panel_out.txt` byte for byte.
- The result files are identical to those of the first pass. Every freeze-list entry present in the copy
  still matches its hash (222 of 225; the three not in the copy are `dev/README.md` and the two ARC-17 files
  outside this folder; see finding 41).
- R17 to R26 were made again with the auditor's own code and agree, figure for figure. (R19's intervals with
  panels left out agree when the panels are kept in file order, as the registered analysis keeps them.)
- For the claim in section 14 that readings R1 to R16 were made again with the auditor's code: R3, R8, R10,
  R13 and R14 had been compared in the first pass only in part. They were made again in full in this pass
  and agree. The sentence is true as it stands.
- The two pairs of files were also matched row by row, which `same_panel.py` does not do. `Ecdat/Males` and
  `wooldridge/wagepan`: the same 4,360 subject-years, and the outcome agrees for each subject and year to
  1.2e-7. `admiral/admiral_adlb` and `pharmaversesdtm/lb`: all 330 rows of the smaller file are found in the
  larger with the same patient, test, study day and value.

## 1. The 34 findings of the first pass

All 34 are met. Six of the corrections brought in wording that now says more than the outputs carry, most of
it taken from the first report's own suggested sentences; those are the new findings 35 to 40.

| # | finding (first pass) | now |
|---|---|---|
| 1 | "Two readings promised before the run" | met |
| 2 | "20 against 16 is no majority" | met (p = 0.62 confirmed) |
| 3 | scripts "committed before they ran" | met |
| 4 | "Both forecasts of Q1 missed" | met |
| 5 | registration's sentence "true of this run" | met (text, correction 3, note in `diag1/EXPECT.md`) |
| 6 | "the one defect", cause asserted | met; one phrase of the new recommendation, see 39 |
| 7 | "in the fleet's common curve" | met |
| 8 | "level", "near tie", "does not say behind" | met; see 43 |
| 9 | chooser "weaker", "That is why" | met; the new caution is one-sided, see 36 |
| 10 | "No difference to speak of" | met |
| 11 | "Curves of single inputs do not pay" | met |
| 12 | verdicts "forecast in the right direction" | met |
| 13 | drift "part of" the line's lead over RC | met |
| 14 | "nothing in the inputs can explain" | met |
| 15 | "level … with one input and with several"; "Two registered tests" | met; see 37 |
| 16 | gain over the ARC-17 learner "firm" | met |
| 17 | development mean "hid" the concentration | met |
| 18 | "30 panels from many fields" | met; wording of the citation, see 44 |
| 19 | shared-cell split, leave-outs on the whole only | met |
| 20 | shared-cell rows and measures left out | met; the new sentence on ALONE, see 35 |
| 21 | the control: behind on 10 panels, fleets, the numerical value | met; see 38 and 40 |
| 22 | the search on median absolute error; the count | met |
| 23 | shared-cell figures on the choice of kind | met |
| 24 | "Nine datasets are in both" | met, and now shown from the fetched files |
| 25 | numerical warning, evidence not a number | met |
| 26 | post-hoc 1 figures left out | met |
| 27 | misquotation of the B16/B17 reading | met |
| 28 | bases of counts (30 and 29, 120 and 119, "three in four") | met |
| 29 | "more clearly" on the share within 0.25 | met |
| 30 | "varies one thing"; "before the run" | met |
| 31 | "its section 18" | met in wording; the ARC-17 file is not in the folder |
| 32 | heading of section 7; the README's label | met |
| 33 | "bare catch"; file list | met |
| 34 | "as the agent of another lab had said" | met |

## 2. New findings

Every other new or changed sentence and figure in the diff was checked against `analysis18.txt`,
`readings/read18_out.txt` (R17 to R26), `readings/same_panel_out.txt`, `posthoc1/fresh/report.txt`,
`results/multi_log.txt` and `posthoc1/EXPECT.md` and agrees. No new figure is wrong.

### OVERREACH

Findings 35 to 38 lean against the learner; 39 leans for its curve; 40 is about the control. In 35, 36, 37,
39 and 40 the wording follows a sentence or a figure the first report itself proposed, and the fault is the
first report's as much as the text's.

**35. Section 2, new first bullet: "With every window at the start, pooling the fleet did not help the
learner against fitting each subject alone … behind on 22 of 36."**
The count of 22 belongs to the median absolute error. On the registered measure the learner is *ahead* of
ALONE on 20 of 36 datasets (`analysis18.txt`, part A shared table), with a median of +0.030; the mean of
-0.159 is the two datasets of the main failure, and without `agridat/diggle.cow` and
`usdatasets/voter_count_spec_tbl_df` it is +0.000 [-0.214, +0.168]. On median absolute error it stays behind
without them: -0.213 [-0.455, -0.010]. The figure against the chooser in the same bullet, -0.290 [-0.633,
-0.015], is also those two datasets: without them -0.096 [-0.276, +0.069], 17 ahead and 17 behind.
Correction: "Against ALONE the learner is ahead on 20 of 36 on the registered measure with a mean of -0.159
that two datasets carry (+0.000 without them); on median absolute error it is behind, -0.366 [-0.716,
-0.093], on 22 of 36. Pooling the fleet did not help it there."

**36. Cautions, third bullet: "Against the chooser the mean is carried by four panels … Without the two
highest panels the mean is +0.000, without three -0.012."**
Only the high end is left out. The two lowest panels (`tsibbledata/global_economy` -0.277,
`sandwich/InstInnovation` -0.276) pull as hard the other way: without them the mean is +0.051 [+0.008,
+0.102], an interval above 0; without the two highest and the two lowest it is +0.023 [-0.002, +0.055]. The
first report made the same one-sided cut in its finding 9 and criticised the draft for exactly that in its
finding 19. Correction: keep the count (behind on 17 of 29, median -0.0045) and say "a few panels at both
ends move the mean: +0.000 without the two highest, +0.051 without the two lowest, +0.023 without both
pairs".

**37. Section 12, first bullet: "Where every window is at the start it is behind with one input."**
Against SMOOTH, the smoother that sentence is about, the shared-cell figure is -0.192 [-0.491, +0.037]: the
interval includes 0, the mean is -0.029 without two datasets, and 13 against 23 gives p = 0.13 (R20).
Correction: "Where every window is at the start it is behind SMOOTH on 23 of 36 datasets with one input, by
a mean that two datasets carry, and the registered expectation failed."

**38. Cautions, "On those panels the real inputs did not help it predict"; section 12, "On a third of the
panels the inputs did not help it."**
The count is right (R22: behind its control on 10 of 29). But three of the ten are behind by 0.010 or less
and six by less than 0.06; no interval exists for a single panel, and two learners that differ in nothing
that matters would trade places on about half the panels. Five panels are behind by more than 0.05 and four
by more than 0.1; 14 are ahead by more than 0.1 and the median is +0.096. Correction: "The learner is
behind its own control on 10 of 29 panels, on four of them by more than 0.1" and drop the bold heading of
section 12 or give it those numbers.

**39. Section 12, recommendation 2: "on the other 14 curve cells of this run the curve was the better of
the two."**
By the mean only: +0.046, with a median of +0.026 and the curve ahead of the line in 7 cells and behind in 7
(R20). Section 2 has it right ("no worse than the line"). Correction: "… the curve was no worse than the
line (+0.046 on average, ahead in 7 and behind in 7)".

**40. Section 5 and section 13: "One of the three departures is numerical."**
With the level left free the value is 6.0e14, which no evidence can be. The departure that B8 counts is the
other one, 4,646, in a cell where five kinds failed. That it is numerical too is likely and not diagnosed.
Correction: "One of the three departures looks numerical (not diagnosed)."

### UNSUPPORTED (to be checked by the author)

**41. `choosers/README.md` and `dev/README.md` are not in the copy of the folder given as committed.**
Both were in the copy of the first pass. The text cites `choosers/README.md` in the cautions and in sections
7, 10 and 15, and `dev/README.md` is an entry of `FREEZE.sha256`. If the two files are in the repository and
were only left out of the copy, nothing follows. If they are not, the citations have no target and the
freeze list no longer verifies.

### OMISSION

**42. Section 14, "What the audit could not check".** Two things in the first report's list are left out
and are asserted in section 11: the text of the ARC-17 correction with its section numbers, and "No figure
of ARC-17 changed". Also: the first report cites its own scripts by name (`audit_work/…`) throughout.
If only the two reports go into `audit/`, say there that the scripts are not in the repository, or add
them.

### NIT

**43. Section 3, first bullet: "level by the mean on all three measures and behind by the count".** The
count of 21 is on the registered measure. On median absolute error the learner is ahead on 12 and behind on
17 of 29, on the share within 0.25 ahead on 11 and behind on 17 (sign tests p = 0.46 and 0.34). Say "behind
by the count on the registered measure".

**44. Sections 6 and 13, the two things cited as the auditor's.** Both match what was found. The panel
kinds: 20 of the 30 fresh panels are regions (municipalities, states, countries) or firms by year *or
quarter* (two of the 20 are quarterly); the learner left the line in 13 of their 59 *spread* cells and in 12
of the 30 spread cells of the other 10. One panel is a borderline case (`collegeScorecard/scorecard`,
colleges by year); with it on the other side the counts are 13 of 62 and 12 of 27, and the direction is the
same. The development log: the lowest shared cells against SMOOTH in `dev/rehearsal/one_log.txt` are -0.993
and -0.965, from errors printed to three places; the mean over its 33 datasets made the same way is -0.038,
which agrees with the -0.037 of `dev/rehearsal/analysis18.txt`. "About -1.0" is right.

**45. Section 2, the sentence on R17.** "The classical chooser, which validates on the points at the ends of
the windows, has the highest mean there" reads as a cause. The figure is +0.099 [-0.019, +0.222], ahead on
13 and behind on 11 with 12 level. "Inside covered ranges" means the spread cells; that their held-out
points lie inside the range the fleet's windows cover is not in the saved outputs. In R17 itself the column
headed "median over datasets" is the median of each dataset's geometric mean over its cells; the heading
should say so.

**46. Cautions, the two pairs of files.** "Each of its outcome values occurs there" is weaker than what the
files show, and a set of 68 values found among 2,239 would not show much by itself. Row by row, all 330 rows
of `admiral/admiral_adlb` are rows of `pharmaversesdtm/lb` (same patient, test, study day and value). For
the other pair the outcome agrees to 1.2e-7 and differs in the ninth significant digit, so the content rule
of the registration would not have matched the two files even inside one part; section 11's sentence on
that rule is right and could say this.

**47. Section 2 and the cautions, the line cells.** "+0.064 … which is one dataset: +0.000 without it" is
also a cut at one end only; without the lowest (`agridat/hernandez.nitrogen`, -0.749) the mean is +0.107.
The median (-0.019) and the count (behind in 12 of 20) are given and carry the point, so this needs no more
than the word "highest".

**48. `CORRECTIONS.md`, entry 3.** Accurate, with two small points. "Outside every guard" should be
"outside every guard of the learner": the harness's guard around a whole form caught the error, which is how
it came to be recorded. And the last item under "Not checked" is answered by R24: the recorded evidences
are differences from the line's sum (`fleet18.py`, line 345), so a value that is not a number in any fold of
the line's weighing would leave the line's own entry not a number, and R24 finds that in one cell only. The
note appended to `diag1/EXPECT.md` is accurate.

## 3. Section 14, the account of the first pass

Fair and accurate. Its counts (34; 4, 2, 12, 8, 8), its list of what changed a reading, and its statement
that the audit's figures were made again from committed code and agree are all correct. Two additions are
asked for in finding 42. For the placeholder: 34 of 34 met; 14 new findings, none of them a wrong figure (6
overreach, of which four lean against the learner and five repeat the first report's own wording; 1 to be
checked by the author; 1 omission; 6 smaller points).

## 4. Not checkable here

As in the first pass: the shared channel, what each commit contains, the ARC-17 file, that nothing was
rerun. New in this pass: whether the two README files are in the repository (finding 41); the times in
`COMMITS_2.txt` beyond their agreement with the dates written in `CORRECTIONS.md` and `diag1/EXPECT.md`
(08:42).
