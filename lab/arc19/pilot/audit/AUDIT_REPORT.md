# Audit of `RESULT_DRAFT.md` against `pilot/`

## What was done

- Every statement of the draft was read against `pilot/PILOT.md`, the two `EXPECT.md` files, the four output
  files, the scripts, the 36 saved fits, the 36 forward files, the nine answers files and the window files.
- The four listed scripts were run again from this folder. All four reproduce their saved outputs byte for byte:
  `pilot/score19.py` on a copy of the 36 fit files (`audit_work/ceiling_json/`) against `pilot/score19_out.txt`;
  `pilot/posthoc1/read19.py` against `read19_out.txt`; `pilot/posthoc2/read19b.py` against `read19b_out.txt`;
  `pilot/posthoc2/lead19.py` for FORWARDslow and DAMPEDP against `lead19_out.txt`. Run on `pilot/ceiling` as it
  stands, the scorer fails at its line 16 with the error of `pilot/score19_first_run_err.txt` and prints nothing.
- Figures were recomputed with a loader written for the audit (`audit_work/common.py`, `check1.py` to
  `check10.py`, outputs beside them). No model was fitted and no reader asked. Nothing under `pilot/` and nothing
  in `RESULT_DRAFT.md` was changed.
- All 135 decimal figures of the draft were looked up as printed (`audit_work/check4_out.txt`); the counts were
  checked by hand. No figure, interval or count in the draft differs from the line it is copied from. The faults
  are in what the figures are said to be, in what is set beside them, and in what is left out.

## Count

29 findings: CONTRADICTED 6 (1, 9, 10, 20, 21, 24), UNSUPPORTED 1 (8), OVERREACH 4 (11, 13, 22, 25),
OMISSION 7 (12, 14, 15, 17, 19, 27, 28), NIT 11 (2, 3, 4, 5, 6, 7, 16, 18, 23, 26, 29).

The three that matter most:

1. **Findings 9 to 11, the memory reading.** The +0.078 and the 20-and-13 split use the mechanical match, beside
   a text that has just counted five more answers as right; by the draft's own judgment the figures are +0.157
   and an 18, 4 and 14 split with +0.432, +0.073 and +0.159. And the comparison against SMOOTH does not carry
   "not what recalling later values would give": the named datasets are those where every chooser is less far
   ahead, and set against the other choosers the naming goes with better answers, not worse.
2. **Finding 8, the swapped arm.** "All three S readers wrote ..." and "one in most" rest on no file; the note the
   draft cites records two readers and says so.
3. **Finding 22 with 14, where the lead is.** "Six datasets carry the lead" leaves out one end only; and seven
   answers outside the slowing set, on three of those six datasets, carry +1.36 of the summed lead of +3.61 over
   a rule that cannot choose those shapes.

## How to read a finding

Paths that start with `pilot/` or `audit_work/` are from this folder; other paths (`PILOT.md`, `posthoc1/`,
`posthoc2/`, `ceiling/`, `readers/`) are inside `pilot/`, as in the draft.

Class: CONTRADICTED by a file; UNSUPPORTED by any file; OVERREACH beyond what the figures carry; OMISSION of
something a reader needs; NIT. "Leans for the readers" means the draft's wording is kinder to the readers'
result (or to the reading that it is not memory and not a rule) than the files are; "against" the reverse.
Line numbers are lines of `RESULT_DRAFT.md`. Figures marked "recomputed" are from the audit's own scripts, on
`pilot/ceiling/*.json`, `pilot/posthoc2/forward/*.json` and `pilot/readers/*/answers.csv`; intervals there are made
as in the pilot (2,000 resamples of datasets, seed 19).

Where a finding counts answers as "right by the draft's judgment", it takes the 39 answers the mechanical match
accepts and the five the draft judges right under another name (case 015 for all three numbers-only readers,
case 028 for the third, case 031 for the first). The audit cannot check that judgment; it only applies it. The
answer the draft calls right as to source only (case 021, first reader) is not counted as right.

## Findings

### Header

**1. CONTRADICTED. Leans neither.** Lines 5 to 6: "Every figure below is in `score19_out.txt`,
`posthoc1/read19_out.txt` or `posthoc2/read19b_out.txt`, each made by a script committed before it was run."

The files show: +0.067 (lines 16, 35, 49) is in `PILOT.md` and `ceiling/report.txt`, not in the three. -0.161
(line 36) is in `PILOT.md` only; no output prints it (recomputed from the saved fits: -0.161). -0.192 (line 165)
is printed in no file under `pilot/`; recomputed from `saved.T18` in `ceiling/*.json` it is -0.192 [-0.462, +0.043],
ahead 13, behind 23, median -0.031. The figures of lines 155 to 160 (16, 26, +3.37, +3.63) are in
`posthoc2/lead19_out.txt`, which the draft itself cites there and whose script section 8 says was written after
the reading. "44 of 45" is a judgment by eye. The second half of the sentence is under "Could not check".

Replace with: "Every figure below is in `score19_out.txt`, `posthoc1/read19_out.txt` or
`posthoc2/read19b_out.txt`, with these exceptions: +0.067 and -0.161 come from the exploration quoted in
`PILOT.md` (the first is also in `ceiling/report.txt`); -0.192 is printed in no file and follows from the saved
fits in `ceiling/`; the counts of where the lead sits are in `posthoc2/lead19_out.txt`, whose script was written
after the reading; and "44 of 45" is my judgment by eye of six answers."

**2. NIT. Leans neither.** Lines 6 to 7: "Advantage means log(SMOOTH's error beyond the window / the choice's
error), averaged over the 36 datasets".

The files show: the naming figures of section 4 (+0.078, +0.375, "ahead in 0.38 of answers") are means over
answers (`posthoc1/read19.py`, section B), not over datasets. By dataset they are +0.083 over the 16 datasets
with a mechanically matched answer and +0.343 over the 24 with an answer that names none (recomputed,
`audit_work/check5_out.txt`).

Replace with: "Advantage means log(SMOOTH's error beyond the window / the choice's error), averaged over the 36
datasets, or over answers where section 4 says so; positive is better than SMOOTH."

### Section 1

The sentence of line 19, "Readers who named the dataset did not do better than readers who did not", is finding
11. "Each with its script and expectations committed first" (line 18) is finding 19 and "Could not check".
The figures of the first two items agree with `pilot/score19_out.txt` and `PILOT.md`.

**3. NIT. Leans neither.** Lines 20 to 21: "+0.100 [+0.030, +0.189] above it by the mean, +0.010 by the median".

The files show: +0.010 is the median of the 36 differences (`posthoc2/read19b_out.txt`, line 59). The table of
section 5 gives the two medians as +0.095 and +0.009, whose difference is +0.086; a reader can take either.

Replace with: "the best of nine is +0.186, and the numbers-only arm is +0.100 [+0.030, +0.189] above it by the
mean, with a median difference of +0.010 over the 36 datasets, ahead on 19 datasets and behind on 12
(section 5)."

**4. NIT. Leans for the readers.** Lines 22 to 23: "instances of one assistant family choose a shape for
extrapolation better than the rules tried."

The files show: the lead is by the mean; the median difference over the best rule is +0.010 and five datasets
are level (`posthoc2/read19b_out.txt`, line 59). Section 6 says "by the mean"; this sentence does not.

Replace with: "That on these 36 seen, public datasets, instances of one assistant family choose a shape for
extrapolation better, by the mean, than the rules tried."

### Section 2

All ten rows of the table agree with `pilot/score19_out.txt` and with the wording of `PILOT.md`; eight held; the
probabilities sum to 4.80. "No fixed shape is above +0.067" agrees with `ceiling/report.txt`; recomputed, K minus
the best fixed shape is +0.250 [+0.127, +0.382].

**5. NIT. Leans for the readers.** Lines 43 to 44: "The three readers of an arm agree closely: single readers
are +0.297 to +0.330 in K, +0.284 to +0.288 in N, +0.320 to +0.327 in S."

The files show: the means agree. The choices agree less: all three readers take the same family in 24, 21 and 25
of 36 cases (`pilot/score19_out.txt`, lines 22, 25, 28); two numbers-only readers take the same family in 0.66 of
cases (`posthoc1/read19_out.txt`, section F) and the same shape in 0.40 (recomputed, `audit_work/check5_out.txt`).

Replace with: "The three readers of an arm agree closely in their means (single readers are +0.297 to +0.330 in
K, +0.284 to +0.288 in N, +0.320 to +0.327 in S), less so in their choices: all three take the same family in
24, 21 and 25 of the 36 cases."

**6. NIT. Leans neither.** Lines 46 to 48: `so the rule says the gain is "a general prior for slowing shapes
...`.

The files show: `PILOT.md` has "the gain, if any, is a general prior ...". The draft moves "the gain is" outside
the quotation and drops "if any".

Replace with: `K is above 0 and K minus N is under +0.05, so the rule says "the gain, if any, is a general prior
for slowing shapes and not knowledge of the quantity. A fixed shape does that without a reader. Stop."`

**7. NIT. Leans neither.** Line 48: "The first half stands: knowing the quantity added little here."

The files show: +0.030 [-0.013, +0.083] (`pilot/score19_out.txt`, line 30). The interval holds the +0.05 line.

Replace with: "The first half stands as an estimate: K minus N is +0.030, with an interval that reaches +0.083
and so does not exclude the +0.05 line."

### Section 3

The second, third and fourth items agree with the notes of `PILOT.md`, with `pilot/score19_first_run_err.txt` and
with the re-run described above. `readers/swap.json` is a permutation of the 36 cases with no case kept.

**8. UNSUPPORTED. Leans neither.** Lines 55 to 59: "All three S readers wrote in their hand-back that the
descriptions did not fit the numbers (two said in every case, one in most); they chose from the numbers and from
the dataset they took each case to be. I recorded this before any answers file was opened (`PILOT.md`, the note
of 09:35 UTC, written when two of the three had handed back)."

The files show: the note of 09:35 records two readers ("Two of the three readers of arm S have handed back so
far ... Both wrote that in every case ..."), and the note of 09:36 says what the S readers did "is known only
from the two hand-back messages quoted above and from the `recognised` column". No file records what the third
reader wrote, so "all three" and "one in most" rest on nothing here, and "I recorded this" cannot cover a
message that had not arrived. The draft also leaves out the one direct statement of undoing in the note: "one
wrote that where the numbers matched a description found in a different case file it used that description".
The answers do support the heading: S readers name a dataset in 94 of 108 answers against 45 for the
numbers-only readers (`pilot/score19_out.txt`); the mechanical match takes 82 as the case's own dataset
(`posthoc1/read19_out.txt`, section B); it takes none as the dataset of the description the case carried
(recomputed, `audit_work/check5_out.txt`). Lines 57 to 59 also carry a stray indent and a break in mid-sentence.

Replace with: "Two of the three S readers wrote in their hand-back that in every case the description did not
fit the numbers and that they chose from the numbers and from the dataset they took each case to be; one of the
two wrote that it used a description found in another case file where the numbers matched it. I recorded this
before any answers file was opened (`PILOT.md`, the note of 09:35 UTC, written when two of the three had handed
back); what the third reader wrote is recorded in no file. The answers agree with the two: the S readers name a
dataset in 94 of their 108 answers (the numbers-only readers in 45), the mechanical match accepts 82 of those as
the case's own dataset, and none as the dataset whose description the case carried."

### Section 4

The ten rows of the table agree with `posthoc1/read19_out.txt` and with the wording of `posthoc1/EXPECT.md`, apart
from the row of E2 (finding 9); seven held; the probabilities sum to 5.50. E4 holds on a mean whose interval
includes 0, with 17 datasets ahead and 19 behind; the table shows the interval. The item "Standing among the 35
shapes" has no finding.

**9. CONTRADICTED. Leans for the readers.** Lines 94 to 96: "But the answers that name the right dataset have
an advantage of +0.078 (median -0.024, ahead of SMOOTH in 0.38 of answers)". The same in the row of E2, line 79.

The files show: +0.078 belongs to the 39 answers of the mechanical match (`posthoc1/read19_out.txt`, line 21).
The sentence before it has just counted 44 answers as right. The five added answers have a mean of +0.775
(three are case 015 at +1.29). For the 44: +0.157, median -0.023, ahead of SMOOTH in 0.43 (recomputed,
`audit_work/check2_out.txt`). E2 fails either way (+0.157 is not 0.10 above +0.375). This is a count from one
set beside a mean from another.

Replace with: "But the 44 answers that name the right dataset have an advantage of +0.157 (median -0.023, ahead
of SMOOTH in 0.43 of answers; the 39 that the mechanical match accepts have +0.078, median -0.024, ahead in
0.38), and the 63 answers that name none have +0.375 (median +0.313, ahead in 0.83)."

And the outcome cell of E2: "+0.157 against +0.375 (+0.078 for the 39 answers the mechanical match accepts)".

**10. CONTRADICTED. Leans for the readers.** Lines 96 to 97: "By dataset: where no numbers-only reader named it
right (20 datasets) the arm is +0.447; where two or three did (13 datasets) it is +0.072."

The files show: the grouping is the mechanical one (`posthoc1/read19_out.txt`, lines 29 to 31). It puts
`usdatasets/voter_count_spec_tbl_df` among the 20 that "no reader named right", though the draft judges all
three numbers-only answers for it right; that dataset is the arm's second highest (+1.29). It also puts
`agridat/miguez.biomass` there, judged right for one reader. By the draft's judgment the groups are 18, 4 and 14
datasets with the arm at +0.432, +0.073 and +0.159 (recomputed, `audit_work/check2_out.txt`).

Replace with: "By dataset, with the five answers I judge right counted as right: where no numbers-only reader
named it right (18 datasets) the arm is +0.432; where one did (4 datasets) +0.073; where two or three did (14
datasets) +0.159."

**11. OVERREACH. Leans for the readers.** Line 98: "That is not what recalling later values would give." And
line 19: "Readers who named the dataset did not do better than readers who did not (section 4)."

The files show a difference against SMOOTH, on different datasets, and the draft reads it as evidence about
recall. The draft says of the two kinds of dataset "which they are was not examined"; the files allow it. All
figures below are recomputed (`audit_work/check3_out.txt`, `check6_out.txt`, `check7_out.txt`, `check8_out.txt`),
with the grouping of finding 10; the mechanical grouping is in brackets.

- Every chooser is less far ahead of SMOOTH on the named datasets. On the 14 datasets two or three numbers-only
  readers named right the best shape in hindsight is +0.270 and FORWARDslow +0.023; on the 18 none named right,
  +0.614 and +0.340. (13 and 20 datasets: +0.191 and -0.075; +0.619 and +0.372.) A rule with no reader shows the
  same drop as the readers.
- Among the 35 shapes the naming goes with better answers. An answer that names the right dataset is among the
  best five in 0.68 of answers, median rank 3; an answer that names none in 0.35, median rank 7. FORWARDslow's
  pick on the same cells: 0.39 and 0.30. By dataset: 0.69 of answers on the 14 against 0.33 on the 18, a
  difference of +0.36 [+0.07, +0.62]. (0.67 against 0.38, +0.28 [-0.01, +0.56].)
- The arm's lead over FORWARDslow is no smaller where the readers named the dataset: +0.136 [+0.015, +0.276] on
  the 14 (ahead 8, behind 4, level 2, median +0.073) against +0.092 [+0.001, +0.216] on the 18 (ahead 9, behind
  7, level 2, median +0.000). (+0.147 [+0.012, +0.308] on 13 against +0.075 [-0.009, +0.187] on 20, where it is
  9 ahead and 9 behind.) The two leads do not differ clearly: +0.044 [-0.125, +0.224]. Three of the six datasets
  of lines 157 to 158 (`agridat/diggle.cow`, `AER/USSeatBelts`, `wooldridge/mathpnl`) were named by all three
  numbers-only readers.
- Not every measure goes this way. Against seven of the nine rules the lead is larger on the named datasets;
  against CRITslow and CRIT it is smaller (+0.135 against +0.225; +0.384 against +0.931). As a share of the best
  shape in hindsight the arm is lower on the named datasets (0.59 against 0.70). Within a dataset, only six have
  both an answer that names it right and one that names nothing; the naming answer is ahead in two, behind in
  two and level in two.
- The answers show recall beyond the case file. All three numbers-only readers give 23 weighing times for
  `agridat/diggle.cow` (`pilot/readers/N1/answers.csv`, `N2`, `N3`, row 001); `pilot/windows/001.txt` shows five
  observations a subject and does not hold that number; the saved fit has 467 held-out values for 26 subjects,
  which is 18 more a subject. The second numbers-only reader gives the outcome's column name for
  `wooldridge/driving`, which is in `pilot/tools/doclist.txt` and in no window file.

So the pilot does not show that recognition did not help. It shows that the answers that name a dataset are less
far ahead of SMOOTH on datasets where everything is, and nearer the best shape.

Replace line 98's sentence with: "Against SMOOTH that is not what recalling later values would give, but it does
not test it: the datasets the readers named are those where every chooser is less far ahead of SMOOTH (on the 14
that two or three numbers-only readers named right the best shape in hindsight is +0.270 and FORWARDslow +0.023;
on the 18 that none named right, +0.614 and +0.340). Set against the other choosers, naming goes with better
answers: a numbers-only answer is among the best five shapes in 0.69 of answers on the 14 datasets and 0.33 on
the 18 (FORWARDslow's pick: 0.36 and 0.28), and the arm's lead over FORWARDslow is +0.136 [+0.015, +0.276] on
the 14 and +0.092 [+0.001, +0.216] on the 18, two leads that do not differ clearly (+0.044 [-0.125, +0.224])."

Replace line 19's sentence with: "Numbers-only answers that named the right dataset were less far ahead of
SMOOTH than answers that named none (+0.157 against +0.375), but on datasets where every chooser is less far
ahead; they were more often among the best five shapes (0.68 of answers against 0.35), and the arm's lead over
the best rule is no smaller where the readers named the dataset (+0.136 on 14 datasets against +0.092 on 18), so
the pilot does not show that recognition did not help (section 4)."

**12. OMISSION. Leans for the readers (the description arm).** Lines 101 to 103: "On those same 20 datasets K
minus N is +0.084, and -0.042 on the 13. This is the one place where the description may add something: where
the numbers do not give the dataset away."

The files show (recomputed, `audit_work/check2_out.txt`, `check5_out.txt`, `check6_out.txt`): two datasets,
`agridat/hanks.sprinkler` (+0.68) and `agridat/pederson.lettuce.repeated` (+0.34), carry +1.02 of the 20
datasets' summed +1.67; without them the other 18 give +0.036. On 18 of the 20 at least two of the three
description-arm readers named a dataset, so on those datasets the description did give the dataset away, to arm
K. With the grouping of finding 10 the figures are +0.086 on 18 datasets and -0.039 on 14; the two datasets
carry +1.02 of +1.56; without them +0.034; arm K names the dataset on 16 of the 18.

Replace with: "**On the 18 datasets no numbers-only reader named right K minus N is +0.086, and -0.039 on the 14
where two or three did.** Two datasets, `agridat/hanks.sprinkler` and `agridat/pederson.lettuce.repeated`, carry
+1.02 of the 18 datasets' summed +1.56; without them it is +0.034. On 16 of the 18 at least two of the three
description-arm readers named a dataset, so the split does not separate knowing the quantity from recognising
the dataset through its description. It is a split found after the fact, and I draw nothing from it but a
question."

**13. OVERREACH. Leans against the readers.** Line 106: "So most of the distance from the criterion to SMOOTH
is the prior, with no reader."

The files show: by the mean the restriction takes the criterion from -0.389 to +0.121, which is past SMOOTH, not
most of the way to it; what it covers most of is the distance to the numbers-only arm, 0.510 of 0.675. By the
median it takes the criterion from -0.041 to -0.008, not past SMOOTH, with 17 datasets ahead and 19 behind,
against the arm's +0.095 (`posthoc2/read19b_out.txt`, lines 34, 36; `pilot/score19_out.txt`, line 23). "Is the
prior" names a cause; the files show the score of a rule kept to a set that was written after the scorer's
output, with the families the readers chose, had been read (`posthoc1/EXPECT.md`).

Replace with: "So, by the mean, keeping the criterion to a set of slowing shapes that I wrote down after seeing
which families the readers chose takes it past SMOOTH with no reader, and covers 0.510 of the 0.675 between the
criterion and the numbers-only arm; by the median it takes the criterion from -0.041 to -0.008, not past
SMOOTH, against the arm's +0.095."

**14. OMISSION. Leans against the readers.** Lines 104 to 105: "0.85 of the numbers-only answers are slowing
shapes".

The files show (recomputed, `audit_work/check9_out.txt`): the other 16 of the 108 answers (logistic, exponential,
or a power above 1) are on eight datasets and carry +1.37 of the arm's summed lead of +3.61 over FORWARDslow, a
rule that cannot choose those shapes. Seven of them, on `agridat/hanks.sprinkler`, `AER/USSeatBelts` and
`fishdata/juvenile_growth`, carry +1.36; those are three of the six datasets of lines 157 to 158. A reader who
is told "a prior for slowing shapes" and "the rest is mostly the dial" needs this.

Add after that sentence: "The other 16 answers (logistic, exponential, or a power above 1) are on eight datasets
and carry +1.37 of the arm's summed lead of +3.61 over FORWARDslow, which cannot choose those shapes; seven of
them, on `agridat/hanks.sprinkler`, `AER/USSeatBelts` and `fishdata/juvenile_growth`, carry +1.36."

**15. OMISSION. Leans neither.** Lines 107 to 109: "The rest is mostly the dial. ... the reader's own dial is
worth +0.122 [+0.039, +0.233] more (ahead on 17 datasets, behind on 9, median +0.000)."

The files show (recomputed, `audit_work/check5_out.txt`): two datasets, `itsadug/eeg` (+1.46) and
`agridat/diggle.cow` (+1.11), carry +2.57 of the summed +4.39. Without two datasets at each end the dial is
worth +0.064. The draft makes this check for E8 and E9 and not here.

Replace the second sentence with: "Keeping each reader's family and letting the criterion set the dial gives
+0.164; the reader's own dial is worth +0.122 [+0.039, +0.233] more (ahead on 17 datasets, behind on 9, median
+0.000), of which two datasets, `itsadug/eeg` and `agridat/diggle.cow`, carry +2.57 of the summed +4.39; without
two datasets at each end it is +0.064."

**16. NIT. Leans neither.** Lines 114 to 115: "Both ends left out (the two highest and two lowest datasets of
each row): K +0.283, N +0.245 [+0.126, +0.368], K minus N +0.013 [-0.011, +0.037]."

The files show: each row drops its own four (`posthoc1/read19_out.txt`, section A). K and N drop the same four;
K minus N drops `wooldridge/driving`, `stevedata/mvprod`, `agridat/pederson.lettuce.repeated` and
`agridat/hanks.sprinkler`. So the third figure is not the difference of the first two, which is +0.038. The
intervals resample the 32 datasets kept and do not repeat the trimming; with the trimming repeated in every
resample they are [+0.097, +0.407] for N and [-0.018, +0.061] for K minus N (recomputed,
`audit_work/check5_out.txt`). E8 and E9 hold on the point figures either way.

Replace with: "**Both ends left out** (each row without its own two highest and two lowest datasets, so the
third row drops other datasets than the first two and is not their difference): K +0.283, N +0.245 [+0.126,
+0.368], K minus N +0.013 [-0.011, +0.037]; the intervals resample the 32 datasets kept and do not repeat the
trimming."

**17. OMISSION. Leans for the readers.** Lines 116 to 118: "Stated confidence carries some information.
Numbers-only readers gave a mean of 0.60 ... under 0.5 (14 answers) in 0.43."

The files show: the use of the confidence that `PILOT.md` wrote down, the switch, lowers the numbers-only arm
from +0.286 to +0.274 (`pilot/score19_out.txt`, lines 23 to 24). The 14 answers under 0.5 are ahead of SMOOTH in
6 and behind in 8, but average +0.092 (recomputed, `audit_work/check3_out.txt`). The draft reports the switch
for K only (P10), where it adds +0.005.

Replace with: "**Stated confidence carries some information about how often, not about how much.** Numbers-only
readers gave a mean of 0.60 and were ahead of SMOOTH in 0.67 of answers; with confidence 0.7 or more (27
answers) they were ahead in 0.81, under 0.5 (14 answers) in 0.43. Those 14 answers still average +0.092 against
SMOOTH, so the switch written in `PILOT.md` lowers the numbers-only arm from +0.286 to +0.274."

**18. NIT. Leans neither.** Three wordings.

- Lines 104 to 105, "(a line, or a curve that flattens)": the slowing set of `posthoc1/read19.py` also holds the log
  shapes and the powers below 1, which `pilot/MENU.md` says slow down "but never flatten". Replace with: "(a
  line, a curve that flattens, or one that slows without flattening)".
- Line 109, "The readers' most frequent answers are the line (24 of 108) and the shape that flattens almost at
  once (19)": these are the numbers-only readers' (`posthoc1/read19_out.txt`, line 50); in arm K the order is the
  other way, 24 and 23. Replace with: "The numbers-only readers' most frequent answers are the line (24 of 108)
  and the shape that flattens almost at once (19): a trend that continues, or one that stops."
- Lines 89 to 90, "from four or five numbers a subject": a case file also gives the number of subjects, the
  record's whole input range in the file's own units and the fleet's mean (`pilot/windows/*.txt`). Replace with:
  "from the first four or five observations of nine or ten subjects, in the file's own units and with the
  record's whole input range."

### Section 5

The twelve rows of the table agree with `posthoc2/read19b_out.txt`. The ten verdicts agree with the wording of
`posthoc2/EXPECT.md`; seven held; the probabilities sum to 5.55. G1 and G2 hold on means whose intervals include
0, with 18 to 18 and 16 to 20 datasets; the table shows both. The second item (arm N against the best rule) and
the dataset figures of lines 157 to 160 agree with `posthoc2/read19b_out.txt` and `posthoc2/lead19_out.txt`.
-0.192 is not printed anywhere but is right (finding 1).

**19. OMISSION. Leans neither.** Lines 122 to 123: "Script and ten expectations at `posthoc2/`, committed before
the run". Also line 18: "each with its script and expectations committed first."

The files show: `posthoc2/EXPECT.md` says the fitting script had been run on two of the 36 datasets
(`geepack/dietox` and `agridat/hernandez.nitrogen`) before the expectations were written, to see that it ran,
with only the structure of its output, the count of failed fits and the check of the line looked at.

Replace the opening with: "Script and ten expectations at `posthoc2/`, committed before the run on the 36
datasets; before the expectations were written the fitting script had been run once on two of the 36 to see
that it ran, with no rule's error looked at (`posthoc2/EXPECT.md`). 7 of 10 held (the probabilities sum to
5.55):"

**20. CONTRADICTED. Leans neither.** Lines 127 to 129: "The rules are the forecasting literature's standard
benchmarks, which ARC-18's rivals for a start-of-series window did not include".

The files show: the ARC-18 form saved as `LINE` in every `ceiling/*.json` has the error of DRIFT in the matching
`posthoc2/forward/*.json` on all 36 datasets (largest difference 2e-14; recomputed, `audit_work/check1_out.txt`).
Both are -0.316 [-0.559, -0.094] against SMOOTH. None of the saved forms has the error of NAIVE, DAMPED or
DAMPEDP (`audit_work/check5_out.txt`). `posthoc2/EXPECT.md` says only "none was a damped trend", which the saved
forms bear out; the draft's sentence says more.

Replace with: "The rules are the forecasting literature's standard benchmarks and a forward choice of the shape:
fit each shape on every subject's first three window points, predict the rest of the window, take the lowest
error. Of the benchmarks, ARC-18's rivals for a start-of-series window already held the straight trend (its
saved form `LINE` has DRIFT's error on all 36 datasets); none of its saved forms is the last value or a damped
trend."

**21. CONTRADICTED. Leans for the readers.** Lines 147 to 148: "No rule that beats SMOOTH by the mean is clearly
ahead of it by the median or the count: the best is 19 datasets ahead to 17 behind, with a median of +0.009."

The files show: that is the best of the nine rules of the table. The first post-hoc reading printed a rule that
does better on both: the criterion among the saturating shapes, +0.100 [-0.076, +0.264], ahead 21, behind 15,
median +0.029 (`posthoc1/read19_out.txt`, line 44; the same in `ceiling/report.txt`). That is the best count
printed for any rule with no reader. By the median some do a little better still: the criterion among the mm
shapes, +0.035 with 20 to 16 (`ceiling/report.txt`), and single fixed shapes up to +0.042 with 20 to 16
(recomputed, `audit_work/check10_out.txt`). The claim in bold still stands; the figure after the colon does not.

Replace with: "**No rule that beats SMOOTH by the mean is clearly ahead of it by the median or the count**: of
the nine in the table the best is 19 datasets ahead to 17 behind, with a median of +0.009; outside the table the
criterion among the saturating shapes is 21 ahead to 15 behind with a median of +0.029 (`posthoc1/read19_out.txt`,
section C). The readers are ahead by all three."

**22. OVERREACH. Leans against the readers.** Lines 155 to 156: "Six datasets carry the lead: their differences
sum to +3.37 of a total of +3.63."

The files show: this leaves out one end only. The same file has the six lowest at -0.59
(`posthoc2/lead19_out.txt`, line 6). The six largest are +3.37 of a net total that the negative differences have
already reduced. With six left out at each end the other 24 sum to +0.85, a mean of +0.035. Unrounded: 19
positive differences sum to +4.26 and 12 negative to -0.65; the six largest are +3.38, the six lowest -0.60, the
24 between them +0.84 (recomputed, `audit_work/check3_out.txt`). The lead is concentrated, and it is not six
datasets and nothing else.

Replace with: "The lead is concentrated: the six largest differences sum to +3.37 and the six lowest to -0.59,
of a total of +3.63, so the 24 datasets between them sum to +0.85, a mean of +0.035."

**23. NIT. Leans neither.** Lines 154 to 155: "within 0.05 of each other on 16 of the 36 datasets and within
0.10 on 26".

The files show: 16 comes from the two-decimal table, as the draft says. Unrounded it is 15:
`reshape2/french_fries` differs by 0.0514 (recomputed, `audit_work/check3_out.txt`, `check5_out.txt`). 26 stands.

Replace with: "Arm N and FORWARDslow are within 0.05 of each other on 15 of the 36 datasets (16 in the
two-decimal table) and within 0.10 on 26."

**24. CONTRADICTED. Leans neither.** Lines 163 to 164: "Both rules move by about 0.5 when the choice is kept to
the slowing shapes: the criterion from -0.389 to +0.121, the forward error from -0.028 to +0.186."

The files show: the sentence's own figures give 0.510 and 0.214. Paired and recomputed: +0.510 [+0.185, +0.892]
and +0.213 [+0.039, +0.462] (`audit_work/check3_out.txt`).

Replace with: "The criterion moves by 0.51 when the choice is kept to the slowing shapes (from -0.389 to +0.121)
and the forward error by 0.21 (from -0.028 to +0.186)."

### Section 6

The first and third items have no finding.

**25. OVERREACH. Leans for the readers.** Lines 174 to 176: "chooses a shape for extrapolation at about two
thirds of the hindsight ceiling, ahead of SMOOTH by the mean, the median and the count".

The files show: two thirds is the ratio of the means, +0.286 to +0.433. The ratio of the medians, +0.095 to
+0.378, is a quarter (`pilot/score19_out.txt`, line 23; `posthoc2/read19b_out.txt`, line 44). The sentence goes on
to speak of the median.

Replace with: "It shows, on 36 seen datasets, that a reader given four or five points of nine or ten subjects
and the fleet's mean chooses a shape for extrapolation at about two thirds of the hindsight ceiling by the mean
(+0.286 of +0.433) and a quarter of it by the median (+0.095 of +0.378), ahead of SMOOTH by the mean, the median
and the count, and ahead of nine rules without a reader by the mean."

**26. NIT. Leans neither.** Line 174: "of ten subjects".

The files show: `pilot/windows/025.txt` and `pilot/windows/032.txt` show nine subjects; `PILOT.md` says "up to
10". The replacement of finding 25 has "nine or ten".

**27. OMISSION. Leans neither.** Line 182: "the nine rules are the ones I thought of." Also line 20: "the best
of nine".

The files show: nine is the count of one reading. The files hold other rules with no reader: the criterion kept
to one family (`ceiling/report.txt`; `posthoc1/read19_out.txt`, section C, best +0.119 for line and sat), any one
fixed shape (best +0.067), one fixed damping rate (`posthoc2/read19b_out.txt`, section A, best +0.081), and the
ARC-18 forms saved in `ceiling/*.json`, of which `CV` is +0.099 [-0.019, +0.227] against SMOOTH (recomputed,
`audit_work/check1_out.txt`). None is above +0.186 by the mean (`audit_work/check10_out.txt`), so "no rule that I
tried reaches the readers" stands over all of them; but the best was picked among more than nine.

Replace with: "The menu, its dials and the slowing set were all fixed after seeing these datasets; the readers'
brief was mine; the nine rules of section 5 are the ones I thought of for that reading, and the files hold
others with no reader (the criterion kept to one family, any one fixed shape, one fixed damping rate, ARC-18's
saved form `CV` at +0.099), none of them above +0.186 by the mean."

### Section 7

**28. OMISSION. Leans for the readers.** Lines 186 to 188: "One registered test, if the outside reviewer agrees
it is worth the run".

The files show: the only rule written before the readers were asked says "Stop" (`PILOT.md`), and both post-hoc
files say they decide nothing. The proposal does follow what those files wrote before each reading
(`posthoc1/EXPECT.md`: E1 holds, E2 and E5 fail; `posthoc2/EXPECT.md`: arm N ahead of every rule by more than
0.05 with an interval above 0, which holds by the mean, the smallest lead being +0.100 [+0.030, +0.189]). The
draft says neither, so a reader cannot tell a proposal made against the pilot's rule from an outcome of it.

Add as the first sentence of the section: "The pilot's own rule says stop, and both post-hoc files say they
decide nothing, so what follows is a proposal and not an outcome of the pilot; it rests on the readings written
in `posthoc1/EXPECT.md` and `posthoc2/EXPECT.md` after the scores were known (E1 held while E2 and E5 failed; arm
N is ahead of each of the nine rules by more than 0.05 by the mean, with an interval above 0)."

**29. NIT. Leans neither.** Lines 189 to 190: "The description arm stays in only as a secondary comparison, on
the split of section 4."

The split is by whether a numbers-only reader named the dataset. On series the readers cannot have met, none can
be named, so the split has one side.

Replace with: "The description arm stays in only as a secondary comparison; the split of section 4 cannot be
carried over, since on series the readers cannot have met no dataset can be named."

### Section 8

No finding. Every file listed is in `pilot/`; `posthoc2/forward/` holds 36 files; no `used.csv` exists. The two
statements of when ("committed before scoring", "written after the reading") are under "Could not check".

## Could not check

No file here can show when anything was written or committed. The copies carry no history. The times below are
only what the files say of themselves; they are in order among themselves.

- Line 3: the draft was "written 2026-12-24 10:00 UTC". `posthoc2/forward_log.txt` ends at 09:58:22Z, and the
  reading, `lead19.py` and the draft all come after it.
- Line 4: `PILOT.md` was "committed before any reader was asked". `PILOT.md` says of itself 09:12 UTC. The copy
  here also carries two later notes, so it is not the file as first committed.
- Line 6: each output was "made by a script committed before it was run". Lines 18, 73, 122: the same for the
  two post-hoc readings. `posthoc1/EXPECT.md` says it was written at 09:51 UTC, before `read19.py` was run on
  anything; `posthoc2/EXPECT.md` says it was written at 09:55 UTC, after a trial run on two datasets (finding 19).
- Lines 57 to 59: the note of 09:35 was written "before any answers file was opened".
- Lines 62 to 64: that the follow-up question was stopped "as a request for the reader's own reasoning". Only
  the note of 09:36 says so. No `used.csv` exists, which agrees.
- Lines 66 to 67: that the second run used "the same committed scorer". The scorer here fails and succeeds as
  described; that it is unchanged since the first run cannot be shown.
- Lines 55 to 57: what any hand-back message said. The messages are not here. Two are summarised in `PILOT.md`;
  the third is finding 8.
- Lines 90 to 94: the judgment by eye that five of the six unmatched answers are right. The readers' texts and
  the descriptions of cases 015, 028 and 031 do not speak against it.
- Lines 68 to 69: that the readers, the describer and the author are of one family. Only `PILOT.md` says so.
- Line 165: that ARC-18's expectation failed. Only `PILOT.md` says so ("A9").
- Lines 194 to 198: answers and swap table "committed before scoring"; `lead19.py` "written after the reading".

## Audit work

`audit_work/common.py` (loader), `check1.py` to `check10.py` with `check1_out.txt` to `check10_out.txt`, the four
re-run outputs `rerun_*.txt`, the note `rerun_score19_on_full_folder.err`, and `ceiling_json/` (a copy of the 36
fit files for the scorer).
