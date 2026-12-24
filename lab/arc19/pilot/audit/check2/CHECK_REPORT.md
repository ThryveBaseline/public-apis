# Second check of `pilot/PILOT_RESULT.md` against `pilot/`

Checked only where the text differs from `pilot/audit/RESULT_DRAFT_AS_AUDITED.md` (sentence diff:
`check_work/sentence_diff.txt`). `pilot/audit/verify19.py` was run again and its output is byte for byte
`pilot/audit/verify19_out.txt` (60 compared lines, 0 differ). Own scripts under `check_work/` read saved files
only; nothing was fitted and nothing under `pilot/` was changed. Line numbers are lines of
`pilot/PILOT_RESULT.md`. "For the readers" means kinder to the readers' result, or to the reading that it is
not memory, than the files are.

## Count

21 findings: CONTRADICTED 4 (2, 10, 11, 12), UNSUPPORTED 2 (3, 13), OVERREACH 2 (8, 9), OMISSION 5 (1, 4, 5,
6, 7), NIT 8 (14 to 21). No figure in a changed or new sentence differs from the line it is taken from; the
faults are in what is set beside the figures, what is left out, and how section 9 describes the audit.

The one that matters most is finding 1.

## 1. Are the 29 findings applied?

All 29 are applied. Three are applied in a changed sense:

- Finding 11. The audit concluded "naming goes with better answers"; the text says "the picture is mixed".
  Section 9 says the audit's list of what goes the other way was restored. It was, in full; what the same list
  gave on the other side (the medians and counts of the two leads) was not. See findings 1, 4 and 11.
- Finding 8. Not applied as written: the third reader's message is recorded late instead of being declared
  missing. The text says so (lines 75 to 76, 290 to 291). The message is in no file; see "Could not check".
- Finding 12. The audit's replacement dropped "where the numbers do not give the dataset away"; the text has it
  back as the item's heading. See finding 9.

## Findings

### OMISSION

**1. OMISSION. Leans for the readers.** Lines 135 to 136, 141 to 142 and 30 to 31: the arm's lead over
FORWARDslow on the 14 and the 18 datasets is given by the mean only.

`pilot/audit/verify19_out.txt` line 31: on the 14, "ahead 8, behind 4, level 2, median +0.073". Line 32: on the
18, "ahead 9, behind 7, level 2, median +0.000". Line 34, mechanical grouping: "+0.147 [+0.012, +0.308] |
+0.075 [-0.009, +0.187] ahead 9, behind 9, level 2". So where no numbers-only reader named the dataset the arm
is not ahead of the best rule by the median, nor clearly by the count, and with the mechanical grouping its
interval holds 0. Everywhere else the text sets the median and the count beside this mean (lines 34 to 35, 161,
211 to 212). The audit's list had these figures (`pilot/audit/AUDIT_REPORT.md`, lines 222 to 225). Own check
(`check_work/c3_out.txt`): on the 18 the three largest differences (`agridat/hanks.sprinkler`,
`fpp3/aus_fertility`, `fishdata/juvenile_growth`) sum to +1.65, which is the group's whole sum; with two
datasets left out at each end the lead is +0.031 on the 18 and +0.067 on the 14. The text makes that check for
K minus N (line 148) and the dial (line 162), not here.

Replace lines 135 to 136 with: "And the arm's lead over FORWARDslow is +0.136 [+0.015, +0.276] on the 14
(median +0.073; ahead on 8, behind on 4, level on 2) against +0.092 [+0.001, +0.216] on the 18 (median +0.000;
ahead on 9, behind on 7, level on 2)."

Replace lines 141 to 142 with: "With the mechanical grouping the share is 0.67 against 0.38 (+0.28 [-0.01,
+0.56]) and the leads are +0.147 [+0.012, +0.308] and +0.075 [-0.009, +0.187], the second with 9 datasets ahead
and 9 behind."

Replace in lines 30 to 31: "and the arm's lead over the best rule is +0.136 on the 14 datasets that two or
three readers named right and +0.092 on the 18 that none did†, two means that do not differ clearly, with
medians of +0.073 and +0.000†."

**4. OMISSION. Leans for the readers.** Lines 138 to 139, under "Against it": "as a share of the best shape in
hindsight the arm is lower on the named datasets (0.59 against 0.70)".

The same four figures (`pilot/audit/verify19_out.txt`, lines 11 and 17) give a smaller gap to that shape on the
named datasets: 0.110 on the 14 against 0.182 on the 18 (`check_work/c5_out.txt`). By answers it is printed in
`pilot/audit/audit_work/check3_out.txt`, lines 4 and 6: 0.098 for the 44, 0.183 for the 63. The audit's own
conclusion was "nearer the best shape" (`AUDIT_REPORT.md`, line 240). One framing of a pair is listed as
evidence against and the other is left out.

Replace with: "as a share of the best shape in hindsight the arm is lower on the named datasets (0.59 against
0.70), though its gap to that shape is smaller there (0.110 against 0.182);"

**5. OMISSION. Leans against the readers.** Lines 223 to 224: "all three numbers-only readers named
`agridat/diggle.cow`, `AER/USSeatBelts` and `wooldridge/mathpnl` right†."

One half only. No numbers-only reader named the other three of the six right (`check_work/c1_out.txt`, from
`pilot/readers/N*/answers.csv` with the text's judgment); they carry +1.65 of the six datasets' +3.38, the
three named ones +1.73.

Replace with: "all three numbers-only readers named `agridat/diggle.cow`, `AER/USSeatBelts` and
`wooldridge/mathpnl` right†, and none named the other three right."

**6. OMISSION. Leans for the readers.** Lines 117 to 118: "One gives the outcome's column name for
`wooldridge/driving`, which is in no case file."

The same reader also gives the outcome's column name for `wooldridge/mathpnl`: `math4`
(`pilot/readers/N2/answers.csv`, row 027; `pilot/tools/doclist.txt`, line 27; in no file of `pilot/windows/`,
`check_work/c2_out.txt`). `pilot/audit/verify19.py` searched for one name only. That dataset is one of the six
with the largest lead.

Replace with: "One gives the outcome's column name for `wooldridge/driving` and for `wooldridge/mathpnl`; neither
name is in a case file."

**7. OMISSION. Leans for the readers.** Lines 255 to 258: the proposal "rests on the readings written in
`posthoc1/EXPECT.md` ... (E1 held while E2 and E5 failed; ...)".

`pilot/posthoc1/EXPECT.md`, lines 42 to 43, reads that pattern as "the readers do something neither memory nor
the slowing prior explains". Line 127 of the text now says the comparison behind E2 "does not test recall", and
line 26 that memory was not excluded. Section 7 cites the pattern without saying that its meaning is withdrawn.

Add after the sentence: "Section 4 shows that E2's failing does not test recall, so the first reading's 'neither
memory nor the slowing prior explains' is not carried over; the test is proposed because memory was not
excluded."

### CONTRADICTED

**2. CONTRADICTED. Leans neither.** Lines 127 to 128: "The datasets the readers named are those where every
chooser is less far ahead of SMOOTH†". Line 28: "on datasets where every chooser is less far ahead".

`pilot/audit/verify19_out.txt`, lines 11 and 35: the arm is +0.159 and +0.432, and its lead over the criterion
among all 35 shapes +0.384 and +0.931, so that rule is -0.225 on the 14 and -0.499 on the 18: further ahead on
the named datasets, not less far. Computed directly, `check_work/c1_out.txt`: the same; the other eight rules,
the three arms and the best shape in hindsight are all lower on the 14. The word comes from the audit's
sentence (`AUDIT_REPORT.md`, line 214), which showed two choosers. The item's heading still stands.

Replace lines 127 to 130 with: "**That comparison does not test recall.** The datasets the readers named are
those where the readers, the best shape in hindsight and eight of the nine rules of section 5 are less far ahead
of SMOOTH†: on the 14 that two or three numbers-only readers named right the best shape in hindsight is +0.270
and FORWARDslow, a rule with no reader (section 5), is +0.023; on the 18 that none named right, +0.614 and
+0.340. The exception is the criterion among all 35 shapes, at -0.225 on the 14 and -0.499 on the 18."

Replace in line 28: "but on datasets where every chooser but one is less far ahead;"

**10. CONTRADICTED. Section 9.** Lines 287 to 288: "put one dataset in the group my own judgment excluded it
from".

Two datasets: `AUDIT_REPORT.md`, lines 197 to 199 (`usdatasets/voter_count_spec_tbl_df`, and "It also puts
`agridat/miguez.biomass` there"); `pilot/audit/verify19_out.txt`, line 14 names both; the group goes from 20
to 18.

Replace with: "put two datasets in the group my own judgment excluded them from".

**11. CONTRADICTED. Section 9.** Lines 294 to 296: "for finding 11 the audit's replacement sentence gave only
the figures on one side, and its own list of what goes the other way is restored."

`AUDIT_REPORT.md`, lines 247 to 248: the replacement sentence ends "two leads that do not differ clearly
(+0.044 [-0.125, +0.224])", which line 137 of the text itself puts under "Against it". And the restoring was to
one side only (finding 1).

Replace with: "for finding 11 the audit's replacement sentence gave the figures on one side and, of what goes
the other way, only that the two leads do not differ clearly; the rest of its own list of what goes the other
way is restored, and with it the medians and counts of the two leads." (The last clause holds once finding 1
is applied.)

**12. CONTRADICTED. Section 9.** Line 285: "Three findings changed the reading:".

The three items that follow cover findings 9, 10, 11, 8 and 22; `AUDIT_REPORT.md`, lines 26 to 35, has them as
"Findings 9 to 11", "Finding 8" and "Finding 22 with 14". The third item (line 292) leaves out the half that is
finding 14.

Replace with: "Six findings, in three groups, changed the reading:" and the third item with: "\"Six datasets
carry the lead\" gave one end only, and the draft did not say that seven answers outside the slowing set carry
+1.36 of the summed lead."

### UNSUPPORTED

**3. UNSUPPORTED. Leans for the readers.** Line 118: "That is recall of what a dataset's documentation says."
Lines 243 to 244: "which the readers showed for the documentation of some of them".

No file holds a documentation text (`pilot/PILOT.md`, lines 121 to 122: "the texts themselves are not
committed"). `pilot/descriptions/001.txt` does not hold the number 23; `pilot/tools/doclist.txt` is a list of
column names. The files show that the readers wrote facts about a dataset that its case file does not give. A
count of weighing times and a column name belong to the data as much as to its documentation, so the sentence
places the recall on the weaker side with nothing behind it. The audit said only "recall beyond the case file".

Replace line 118's sentence and the next with: "That is recall of facts about a dataset that its case file does
not give. Whether they come from its documentation or from the data no file shows, and whether the readers
recall the values themselves the pilot cannot show."

Replace in lines 243 to 244: "memory of these public datasets, which the readers showed for facts about three
of them that no case file gives and need not report where they have it;" (Three with finding 6; two without.)

**13. UNSUPPORTED by any file in this folder.** Lines 265 to 267: "whose development as a predictor for real
panels was stopped by agreed decision (ARC-18 `RESULTS.md`, section 16)". The cited file is not under `pilot/`.
No replacement; it needs the file or the words "(not in this folder)".

### OVERREACH

**8. OVERREACH. Leans for the readers.** Lines 214 to 215: "it cannot choose the shapes of 16 of the 108
numbers-only answers, which favours the readers (section 4)."

`pilot/posthoc2/read19b_out.txt`, lines 38 and 40: the same forward rule left free to choose those shapes is
-0.028, and +0.186 when kept from them (the text's own lines 226 to 229). The limit is worth +0.21 to the rule.
What the files carry is that those 16 answers hold +1.37 of the summed lead.

Replace with: "it cannot choose the shapes of 16 of the 108 numbers-only answers, which carry +1.37 of the
summed lead of +3.61 (section 4), though the same rule left free to choose them is at -0.028."

**9. OVERREACH. Leans for the description arm.** Line 145, heading: "K minus N where the numbers do not give
the dataset away".

The grouping is "no numbers-only reader named it right" (`pilot/audit/verify19_out.txt`, line 39). Line 244
says a reader need not report what it recognises. The audit's replacement had dropped the phrase.

Replace with: "**K minus N where no numbers-only reader named the dataset right**†."

### NIT

**14.** Lines 219 to 220: "the 24 datasets between them sum to +0.85". Not marked, not in
`posthoc2/lead19_out.txt`; the re-computation prints +0.84 (`pilot/audit/verify19_out.txt`, line 73). Line 219
has the total as +3.63 and line 153 as +3.61 for the same sum (two-decimal table against unrounded). Replace
with: "so the 24 datasets between them sum to +0.85 (unrounded: +3.38, -0.60 and +0.84 of +3.61†), a mean of
+0.035."

**15.** Line 30: "where two or three readers named the dataset": the grouping is "named it right", on 14 and 18
datasets, with 4 left out. Covered by the replacement of finding 1.

**16.** Lines 125 to 126: "the groups are 20 datasets at +0.447 and 13 at +0.072" leaves out the third group
(`pilot/posthoc1/read19_out.txt`, line 30: 3 datasets, +0.140). Replace with: "By the mechanical match alone the
groups are 20 datasets at +0.447, 3 at +0.140 and 13 at +0.072."

**17.** Line 179: "had been run once on two of the 36". `pilot/posthoc2/EXPECT.md`, lines 3 to 4, says "has
been run on two datasets"; "once" is in no file (it came with the audit's sentence). Replace with: "had been
run on two of the 36".

**18.** Lines 71 to 73: "All three S readers wrote ... that they chose from the numbers and from the dataset
they took each case to be". For the third reader `pilot/PILOT.md`, lines 166 to 168, has "from the numbers plus
whichever description the data actually fit" and that its `recognised` column names the dataset the numbers
look like. Replace with: "All three S readers wrote in their hand-back that the descriptions did not fit the
numbers (two in every case, one in most). The first two wrote that they chose from the numbers and from the
dataset they took each case to be; the third that it chose from the numbers and whichever description the data
fitted, and named the dataset the numbers looked like. Two of the three wrote that they used another case's
description where the numbers fitted it."

**19.** Lines 137 to 138 (leans for recognition helping; the other direction from finding 1): the two rules are
named without their figures, while the lead over FORWARDslow has figures and intervals.
`pilot/audit/verify19_out.txt`, line 35. Replace with: "against two of the nine rules of section 5, the
criterion among all shapes and among the slowing shapes, the lead is smaller on the named datasets (+0.384
against +0.931; +0.135 against +0.225), and larger against the other seven;"

**20.** Lines 276 to 277 and 284 to 285: `pilot/audit/audit_work/` holds `common.py` and `check1` to `check10`
with outputs, but not the `rerun_*.txt`, `rerun_score19_on_full_folder.err` or `ceiling_json/` that
`AUDIT_REPORT.md` (lines 530 to 532) lists. "Reproduced their saved outputs byte for byte" is true to the
report and has only the report's word here. Replace in line 277: "(the auditor's check scripts and their
outputs; its re-run outputs are not kept)".

**21.** Lines 260 to 261: "against rules frozen beforehand". The draft named FORWARDslow, DAMPEDP, NAIVE and
SMOOTH, and `pilot/posthoc2/EXPECT.md`, lines 47 to 48, on which line 257 says the proposal rests, has "with
these rules as the rivals". No finding asked for the change. Replace with: "against the nine rules of section 5
and SMOOTH, frozen beforehand,".

Not counted, an unchanged sentence: lines 237 to 238, "it adds little on these data", is now out of step with
lines 63 to 64 ("does not exclude the +0.05 line").

## One line a section

- Header: the sources are as stated; every † figure is printed in `pilot/audit/verify19_out.txt`.
- Section 1: figures agree with their lines; faults are findings 1 and 2.
- Section 2: findings 5 to 7 are applied word for word; `pilot/score19_out.txt`, lines 22, 25, 28, 30.
- Section 3: agrees with the three notes of `pilot/PILOT.md` and `verify19_out.txt`, lines 86 to 88, but for 18.
- Section 4: every figure agrees (`verify19_out.txt`, lines 2 to 62; re-computed in `check_work/c6_out.txt`);
  no count is set beside a mean from another set, and no figure by answers is called by datasets.
- Section 5: figures agree; both ends of the lead are now given.
- Section 6: the two ratios agree (`verify19_out.txt`, line 76).
- Section 7: the first paragraph agrees with both `EXPECT.md` files, but for 7.
- Section 8: every listed file is there.
- Section 9: the 29 and the five class counts agree with `AUDIT_REPORT.md`; "60 lines, 0 differ" reproduces.

## Could not check

No file here shows when anything was written or committed; the folder carries no history. The times the files
give of themselves are in order with the text (09:12, 09:35, 09:36, 09:47:44, 09:48:08, 09:51, 09:55, 09:56 to
09:58, 10:00, 10:36, 10:38).

- Line 3: written 10:38 UTC, after the audit.
- Lines 9 to 10: `lead19.py` written after the reading.
- Line 11: `verify19_out.txt` written after the audit's figures were read (the script's own text says so).
- Lines 74 to 75: the first two messages recorded before any answers file was opened.
- Lines 75 to 76 and 290 to 291: that a third message existed, arrived at 09:47 UTC before the answers were
  committed, and said what the note says. The only source is the note of 10:36 UTC in `pilot/PILOT.md`, written
  by the author after the scores, both readings and the audit. "All three S readers wrote" (line 71) rests on it.
- Line 144: the groupings were made after the scores were seen, the last ones by the audit.
- Line 156: the slowing set was written down after the readers' families were seen.
- Lines 178 to 180: committed before the run on the 36; the trial run before the expectations.
- Lines 256 to 257: the readings written after the scores were known.
- Line 282: the auditor was a fresh instance confined to a copy.
- Line 299: `verify19.py` committed before it was run.
- Lines 301 to 304: the order in the repository's history.
- Lines 304 to 306: which parts were written after the audit.

## Check work

`check_work/unwrap.py` with `draft_sentences.txt`, `result_sentences.txt`, `sentence_diff.txt`;
`verify19_rerun.txt` (identical to the saved output); `load.py`; `c1_choosers.py` (every chooser by group; the
six largest and lowest leads by naming), `c2_windows.py` (what a case file shows; column names in the notes),
`c3_lead_by_group.py` (where the lead sits inside each group), `c4_figures.py` (each new figure looked up as
printed), `c5_gap.py` (gap to the best shape), `c6_spot.py` (spot re-computation), each with its `_out.txt`.
