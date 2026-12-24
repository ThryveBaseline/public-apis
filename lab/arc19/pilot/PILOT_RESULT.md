# ARC-19 pilot: result

Written 2026-12-24 10:38 UTC, after an audit of the first draft (section 9). A pilot on 36 datasets that had
all been seen, with a menu chosen after seeing them. Nothing here is a test. Protocol and ten expectations:
`PILOT.md`, committed before any reader was asked.

Where the figures are: `score19_out.txt`, `posthoc1/read19_out.txt` and `posthoc2/read19b_out.txt`, with these
exceptions. +0.067 and -0.161 come from the exploration quoted in `PILOT.md` (the first is also in
`ceiling/report.txt`). The counts of where the lead sits are in `posthoc2/lead19_out.txt`, whose script was
written after the reading. Figures marked † were first computed by the audit and are printed in
`audit/verify19_out.txt`, my own re-computation, written after I had read the audit's figures. And "44 of 45"
rests on my judgment by eye of six answers. Advantage means log(SMOOTH's error beyond the window / the
choice's error), averaged over the 36 datasets, or over answers where section 4 says so; positive is better
than SMOOTH. Intervals resample datasets.

## 1. In short

- **The question the pilot asked.** Does a reader who is told what the quantity is choose the law shape better
  than a reader who sees only the numbers? Not by the line I set: with the description +0.316 [+0.151,
  +0.482], numbers only +0.286 [+0.136, +0.444], difference +0.030 [-0.013, +0.083], against a line of +0.05.
  The estimate is under the line and its interval does not exclude the line. By the rule written beforehand
  the pilot stops there.
- **What I did not expect.** Both arms are far above SMOOTH. I gave 0.30 to the description arm reaching +0.10
  and 0.50 to the numbers-only arm being above 0. The best single shape for every dataset is +0.067, the
  learner's own criterion picks -0.389, and the best shape in hindsight is +0.433.
- **Memory was not excluded.** The numbers-only readers named the right dataset in 44 of their 108 answers and
  wrote things about some datasets that no case file holds. Those answers were less far ahead of SMOOTH than
  answers that named nothing (+0.157 against +0.375†), but on datasets where every chooser is less far ahead;
  among the 35 shapes they stood higher (in the best five in 0.68 of answers against 0.35†); and the arm's
  lead over the best rule is +0.136 where two or three readers named the dataset and +0.092 where none did†,
  two leads that do not differ clearly. The pilot does not show that recognition did not help, and does not
  show that it did (section 4).
- **No rule without a reader that I tried reaches the readers by the mean.** The best of the nine rules of
  section 5 is +0.186, and the numbers-only arm is +0.100 [+0.030, +0.189] above it by the mean, with a median
  difference of +0.010 over the 36 datasets, ahead on 19 datasets and behind on 12 (section 5).
- **What it is evidence of.** That on these 36 seen, public datasets, instances of one assistant family choose
  a shape for extrapolation better, by the mean, than the rules tried. It is not evidence that they would on
  series they have not met, and the swapped-description control failed by my design (section 3).

## 2. The ten expectations

| | statement | my probability | outcome | |
|---|---|---|---|---|
| P1 | K against SMOOTH is above 0 | 0.60 | +0.316 [+0.151, +0.482], ahead on 24 datasets, behind on 12 | held |
| P2 | K against SMOOTH is at least +0.10 | 0.30 | +0.316 | held |
| P3 | K minus N is at least +0.05 | 0.35 | +0.030 [-0.013, +0.083], ahead on 14, behind on 13, median +0.000 | failed |
| P4 | K minus S is at least +0.05 | 0.45 | -0.008 [-0.032, +0.015]; see section 3 | failed |
| P5 | N against SMOOTH is above 0 | 0.50 | +0.286 [+0.136, +0.444], ahead on 25, behind on 11 | held |
| P6 | K is above the best fixed shape's +0.067 | 0.40 | +0.316 | held |
| P7 | every arm is above the random shape's -0.161 | 0.85 | +0.316, +0.286, +0.324 | held |
| P8 | K's three readers choose the same family in at least half of the cases | 0.45 | 24 of 36 | held |
| P9 | most K readers say they recognise the dataset in at least 9 of the 36 cases | 0.40 | 34 of 36 | held |
| P10 | K with the switch is at least K without it | 0.50 | +0.321 against +0.316 | held |

Eight of ten held; the probabilities sum to 4.80. I underrated the readers throughout: P1, P2, P5 and P6 are
one mistake counted four times. K is the arm with the true description, N numbers only, S a description
swapped from another case. The three readers of an arm agree closely in their means (single readers are +0.297
to +0.330 in K, +0.284 to +0.288 in N, +0.320 to +0.327 in S), less so in their choices: all three take the
same family in 24, 21 and 25 of the 36 cases.

**The decision, by the rule in `PILOT.md`:** K is above 0 and K minus N is under +0.05, so the rule says "the
gain, if any, is a general prior for slowing shapes and not knowledge of the quantity. A fixed shape does that
without a reader. Stop." The first half stands as an estimate: K minus N is +0.030, with an interval that
reaches +0.083 and so does not exclude the +0.05 line. The second half is wrong on the pilot's own figures,
since no fixed shape is above +0.067. That sentence was my guess at the cause, written before the run, and
sections 4 and 5 are what I did about it.

## 3. What went wrong in the design and the run

- **The swapped arm could be undone, and was.** Each S reader had all 36 cases in one folder, so all 36 true
  descriptions were there, each on the wrong case. All three S readers wrote in their hand-back that the
  descriptions did not fit the numbers (two in every case, one in most) and that they chose from the numbers
  and from the dataset they took each case to be; two of the three wrote that they used another case's
  description where the numbers fitted it. The first two messages I recorded before any answers file was
  opened (`PILOT.md`, the note of 09:35 UTC). The third arrived at 09:47 UTC, before the answers were
  committed, and I recorded it only after the audit found that no file held it (`PILOT.md`, the last note).
  The answers agree with the messages†: the S readers name a dataset in 94 of their 108 answers (the
  numbers-only readers in 45), the mechanical match accepts 82 of those as the case's own dataset, and none as
  the dataset whose description the case carried. So P4 is not a test of anything, and S at +0.324 is a second
  arm of readers who had the true descriptions available. What the arm does show is that a start-of-series
  window and a description can be told apart when they do not belong together.
- **A follow-up question was not answered.** I asked two S readers which description they had used for each
  case. The platform stopped the question as a request for the reader's own reasoning. It was not put again
  (`PILOT.md`, the note of 09:36 UTC).
- **The scorer's first run failed before reading any answer**: the folder of fits also holds `report.txt`,
  which the scorer tried to read as a fit (`score19_first_run_err.txt`). The second run is the same committed
  scorer on a copy of the 36 fit files alone.
- **Nine instances, one family.** The readers, the describer and the author are instances of the same
  assistant family. Three readers an arm is three draws from one reader, not three readers.

## 4. Post-hoc 1: memory, a prior, or reading the window

Script and ten expectations at `posthoc1/`, committed before the script was run; 7 of 10 held (the
probabilities sum to 5.50). It asks no reader and fits nothing.

| | statement | my probability | outcome | |
|---|---|---|---|---|
| E1 | numbers-only answers that name no dataset are still above 0 | 0.80 | +0.375 | held |
| E2 | answers that name the right dataset are at least 0.10 above those that name none | 0.45 | +0.157† against +0.375 (+0.078 for the 39 answers the mechanical match accepts) | failed |
| E3 | at least half of the numbers-only answers that name a dataset name the right one | 0.55 | 44 of 45, one as to source only | held |
| E4 | the criterion among slowing shapes is above 0 | 0.70 | +0.121 [-0.024, +0.262] | held |
| E5 | the criterion among slowing shapes reaches +0.20 | 0.10 | +0.121 | failed |
| E6 | numbers-only answers are among the best 5 of 35 in at least 0.30 of answers | 0.50 | 0.48 | held |
| E7 | the reader's own dial is worth at least +0.05 over the criterion's in the same family | 0.55 | +0.122 [+0.039, +0.233] | held |
| E8 | without two datasets at each end the numbers-only arm is at least +0.15 | 0.75 | +0.245 [+0.126, +0.368] | held |
| E9 | without two datasets at each end K minus N is inside -0.03 to +0.03 | 0.60 | +0.013 [-0.011, +0.037] | held |
| E10 | the numbers-only readers' mean confidence is above the share of their answers that beat SMOOTH | 0.50 | 0.60 against 0.67 | failed |

- **Recognition is real.** The numbers-only readers named a dataset in 45 of their 108 answers, from the first
  four or five observations of nine or ten subjects, in the file's own units and with the record's whole input
  range. A mechanical match accepts 39 of the 45; of the other six, listed in the output, I judge five right
  under another name (three name the voter-turnout source of `usdatasets/voter_count_spec_tbl_df`, one names
  the same panel as `Ecdat/Males` under its other name, one names the same field trial as
  `agridat/miguez.biomass` under another package's name) and one right as to source only. The readers also
  wrote things that no case file holds†. All three give 23 weighing times for `agridat/diggle.cow`: its case
  file shows five observations a subject and nowhere the number 23, and the saved fit has 467 held-out values
  for 26 subjects, about 18 more a subject, which with the five makes 23. One gives the outcome's column name
  for `wooldridge/driving`, which is in no case file. That is recall of what a dataset's documentation says.
  Whether the readers recall the values themselves the pilot cannot show.
- **Against SMOOTH, recognised answers are not ahead.** The 44 answers that name the right dataset have an
  advantage of +0.157 (median -0.023, ahead of SMOOTH in 0.43 of answers; the 39 that the mechanical match
  accepts have +0.078, median -0.024, ahead in 0.38)†, and the 63 answers that name none have +0.375 (median
  +0.313, ahead in 0.83). By dataset, with the five answers I judge right counted as right†: where no
  numbers-only reader named it right (18 datasets) the arm is +0.432; where one did (4 datasets) +0.073; where
  two or three did (14 datasets) +0.159. By the mechanical match alone the groups are 20 datasets at +0.447
  and 13 at +0.072.
- **That comparison does not test recall.** The datasets the readers named are those where every chooser is
  less far ahead of SMOOTH†: on the 14 that two or three numbers-only readers named right the best shape in
  hindsight is +0.270 and FORWARDslow, a rule with no reader (section 5), is +0.023; on the 18 that none named
  right, +0.614 and +0.340.
- **Set against the other choosers the picture is mixed**†. For recognition helping: an answer that names the
  right dataset is among the best five of the 35 shapes in 0.68 of answers (median rank 3) and an answer that
  names nothing in 0.35 (median rank 7), where FORWARDslow's pick on the same cells is in the best five in
  0.39 and 0.30. By dataset the arm's share is 0.69 on the 14 and 0.33 on the 18, a difference of +0.36
  [+0.07, +0.62] (FORWARDslow's pick: 0.36 and 0.28). And the arm's lead over FORWARDslow is +0.136 [+0.015,
  +0.276] on the 14 against +0.092 [+0.001, +0.216] on the 18. Against it: the two leads do not differ clearly
  (+0.044 [-0.125, +0.224]); against two of the nine rules of section 5, the criterion among all shapes and
  among the slowing shapes, the lead is smaller on the named datasets; as a share of the best shape in
  hindsight the arm is lower on the named datasets (0.59 against 0.70); and on the six datasets that have both
  an answer naming it right and an answer naming nothing, the naming answer is ahead in two, behind in two and
  level in two. With the mechanical grouping the share is 0.67 against 0.38 (+0.28 [-0.01, +0.56]) and the
  leads are +0.147 and +0.075. So the pilot does not show that recognition did not help, and it does not show
  that it did. A reader can also know how a kind of series goes on without naming it. All of these groupings
  were made after the scores were seen, the last ones by the audit.
- **K minus N where the numbers do not give the dataset away**†. On the 18 datasets no numbers-only reader
  named right K minus N is +0.086, and -0.039 on the 14 where two or three did. Two datasets,
  `agridat/hanks.sprinkler` and `agridat/pederson.lettuce.repeated`, carry +1.02 of the 18 datasets' summed
  +1.56; without them it is +0.034. On 16 of the 18 at least two of the three description-arm readers named a
  dataset, so the split does not separate knowing the quantity from recognising the dataset through its
  description. It is a split found after the fact, and I draw nothing from it but a question.
- **A prior for slowing shapes.** 0.85 of the numbers-only answers are slowing shapes (a line, a curve that
  flattens, or one that slows without flattening). The other 16 answers (11 logistic, 3 a power above 1, 2
  exponential) are on eight datasets and carry +1.37 of the arm's summed lead of +3.61 over FORWARDslow, which
  cannot choose those shapes; seven of them, on `agridat/hanks.sprinkler`, `AER/USSeatBelts` and
  `fishdata/juvenile_growth`, carry +1.36†. Keeping the learner's criterion to the slowing shapes, a set I
  wrote down after seeing which families the readers chose, moves it from -0.389 to +0.121 [-0.024, +0.262],
  17 datasets ahead and 19 behind. By the mean that is past SMOOTH with no reader, and 0.510 of the 0.675
  between the criterion and the numbers-only arm; by the median it moves the criterion from -0.041 to -0.008,
  not past SMOOTH, against the arm's +0.095†.
- **The dial.** Keeping each reader's family and letting the criterion set the dial gives +0.164; the reader's
  own dial is worth +0.122 [+0.039, +0.233] more (ahead on 17 datasets, behind on 9, median +0.000), of which
  two datasets, `itsadug/eeg` and `agridat/diggle.cow`, carry +2.57 of the summed +4.39; without two datasets
  at each end it is +0.064†. The numbers-only readers' most frequent answers are the line (24 of 108) and the
  shape that flattens almost at once (19): a trend that continues, or one that stops.
- **Standing among the 35 shapes.** A numbers-only answer is among the best five shapes for its dataset in
  0.48 of answers and its median rank is 6; the criterion's pick is in the best five in 0.31, median rank 14;
  a blind draw would be in the best five in 0.14.
- **Both ends left out** (each row without its own two highest and two lowest datasets, so the third row drops
  other datasets than the first two and is not their difference): K +0.283, N +0.245 [+0.126, +0.368], K minus
  N +0.013 [-0.011, +0.037]; the intervals resample the 32 datasets kept and do not repeat the trimming.
- **Stated confidence carries some information about how often, not about how much.** Numbers-only readers
  gave a mean of 0.60 and were ahead of SMOOTH in 0.67 of answers; with confidence 0.7 or more (27 answers)
  they were ahead in 0.81, under 0.5 (14 answers) in 0.43. Those 14 answers still average +0.092 against
  SMOOTH†, so the switch written in `PILOT.md` lowers the numbers-only arm from +0.286 to +0.274.

## 5. Post-hoc 2: rules with no reader

Script and ten expectations at `posthoc2/`, committed before the run on the 36 datasets; before the
expectations were written the fitting script had been run once on two of the 36 to see that it ran, with no
rule's error looked at (`posthoc2/EXPECT.md`). 7 of 10 held (the probabilities sum to 5.55): G1 NAIVE above 0
(0.45, held); G2 DAMPED above 0 (0.60, held); G3 DAMPEDP reaches +0.20 (0.25, failed at +0.161); G4 arm N
above the better damped rule (0.70, held); G5 FORWARD among all 35 above 0 (0.55, failed at -0.028); G6
FORWARD reaches +0.20 (0.25, failed); G7 FORWARD above the criterion (0.90, held); G8 FORWARDslow above
CRITslow's +0.121 (0.55, held at +0.186); G9 arm N above FORWARD (0.70, held); G10 arm N above the rule with
the highest mean (0.60, held).

The rules are the forecasting literature's standard benchmarks and a forward choice of the shape: fit each
shape on every subject's first three window points, predict the rest of the window, take the lowest error. Of
the benchmarks, ARC-18's rivals for a start-of-series window already held the straight trend (its saved form
`LINE` has DRIFT's error on all 36 datasets†); none of its saved forms is the last value or a damped trend.

| rule | against SMOOTH | ahead : behind | median |
|---|---|---|---|
| DRIFT, each subject's own straight line | -0.316 [-0.559, -0.094] | 9 : 27 | -0.189 |
| NAIVE, each subject's last known value | +0.049 [-0.186, +0.273] | 18 : 18 | -0.008 |
| DAMPED, a slope that dies away, rate chosen inside the window | +0.135 [-0.045, +0.317] | 16 : 20 | -0.032 |
| DAMPEDP, the same with slopes shrunk to the fleet's | +0.161 [-0.019, +0.350] | 16 : 20 | -0.039 |
| CRIT, the learner's criterion among all 35 shapes | -0.389 [-0.784, -0.059] | 17 : 19 | -0.041 |
| CRITslow, the criterion among slowing shapes | +0.121 [-0.024, +0.262] | 17 : 19 | -0.008 |
| FORWARD, the forward error among all 35 | -0.028 [-0.323, +0.236] | 16 : 20 | -0.022 |
| FORWARDls, the forward error among line and sat | +0.171 [+0.003, +0.349] | 19 : 17 | +0.009 |
| FORWARDslow, the forward error among slowing shapes | +0.186 [+0.021, +0.363] | 19 : 17 | +0.009 |
| arm N, numbers-only readers | +0.286 [+0.136, +0.444] | 25 : 11 | +0.095 |
| arm K, readers with the description | +0.316 [+0.151, +0.482] | 24 : 12 | +0.194 |
| the best of the 35 shapes in hindsight | +0.433 [+0.272, +0.599] | 29 : 7 | +0.378 |

- **No rule that beats SMOOTH by the mean is clearly ahead of it by the median or the count**: of the nine in
  the table the best is 19 datasets ahead to 17 behind, with a median of +0.009; outside the table the
  criterion among the saturating shapes is 21 ahead to 15 behind with a median of +0.029
  (`posthoc1/read19_out.txt`, section C). The readers are ahead by all three.
- **Arm N against the best rule, FORWARDslow: +0.100 [+0.030, +0.189] by the mean**, ahead on 19 datasets,
  behind on 12, level on 5, median +0.010; +0.069 without two datasets at each end. Against DAMPEDP +0.125
  [+0.025, +0.242], ahead on 27 and behind on 9, median +0.030. FORWARDslow is the best of nine rules by the
  mean and was picked after the fact, which favours the rule, not the readers; it cannot choose the shapes of
  16 of the 108 numbers-only answers, which favours the readers (section 4). All nine single readers are above
  it by the mean.
- **Where the lead is** (`posthoc2/lead19_out.txt`, from the printed table). Arm N and FORWARDslow are within
  0.05 of each other on 15 of the 36 datasets† (16 in the two-decimal table) and within 0.10 on 26. The lead
  is concentrated: the six largest differences sum to +3.37 and the six lowest to -0.59, of a total of +3.63,
  so the 24 datasets between them sum to +0.85, a mean of +0.035. The six largest are
  `agridat/hanks.sprinkler` (arm N +0.56, the rule -0.40), `agridat/diggle.cow` (-0.02, -0.78),
  `AER/USSeatBelts` (+0.34, -0.38), `fpp3/aus_fertility` (+0.44, +0.03), `fishdata/juvenile_growth` (+0.24,
  -0.04) and `wooldridge/mathpnl` (+0.80, +0.56); all three numbers-only readers named `agridat/diggle.cow`,
  `AER/USSeatBelts` and `wooldridge/mathpnl` right†. The lowest dataset of arm N is -0.38 (`geepack/dietox`)
  and of arm K -0.48 (`nlme/Spruce`); of FORWARDslow -0.78 and of DAMPEDP -1.34 (both `agridat/diggle.cow`).
- **Choosing forward does not rescue the full menu.** FORWARD among all 35 is -0.028, above the criterion's
  -0.389 and not above SMOOTH. It still takes the logistic in 11 datasets and the exponential in 4 (the
  criterion: 14 and 4). The criterion moves by 0.51 when the choice is kept to the slowing shapes (from -0.389
  to +0.121) and the forward error by 0.21 (from -0.028 to +0.186). Why was not examined.
- **For ARC-18's reading.** On start-of-series windows the learner was -0.192† against SMOOTH and its
  expectation failed. On the same cells of the same datasets a forward choice among slowing shapes, with the
  learner's own straight-line fit, is +0.186. The set of slowing shapes was fixed after seeing these datasets,
  so this is a candidate repair and not a result.

## 6. What this does and does not show

- It does not show that knowing the quantity chooses the law. The pilot's own comparison says it adds little
  on these data, and the control built to test it failed.
- It shows, on 36 seen datasets, that a reader given four or five points of nine or ten subjects and the
  fleet's mean chooses a shape for extrapolation at about two thirds of the hindsight ceiling by the mean
  (+0.286 of +0.433) and a quarter of it by the median (+0.095 of +0.378), ahead of SMOOTH by the mean, the
  median and the count, and ahead of nine rules without a reader by the mean.
- It does not show the cause. Three candidates remain: memory of these public datasets, which the readers
  showed for the documentation of some of them and need not report where they have it; knowledge of how kinds
  of series behave, which is a prior and could be written down as a rule I have not tried; and judgement about
  the window that the rules lack. The first cannot be settled on public data that existed when the readers
  were made.
- The menu, its dials and the slowing set were all fixed after seeing these datasets; the readers' brief was
  mine; the nine rules of section 5 are the ones I thought of for that reading, and the files hold others with
  no reader (the criterion kept to one family, or to the line and the saturating shapes; any one fixed shape;
  one fixed damping rate; ARC-18's saved form `CV` at +0.099†), none of them above +0.186 by the mean.

## 7. What follows

The pilot's own rule says stop, and both post-hoc files say they decide nothing, so what follows is a proposal
and not an outcome of the pilot; it rests on the readings written in `posthoc1/EXPECT.md` and
`posthoc2/EXPECT.md` after the scores were known (E1 held while E2 and E5 failed; arm N is ahead of each of
the nine rules by more than 0.05 by the mean, with an interval above 0).

One registered test, if the outside reviewer agrees it is worth the run: the reader as the chooser of the
shape, against rules frozen beforehand, on series the readers cannot have met: public weekly panels whose
windows and held-out values both lie after the date the readers' knowledge ends, beside the same panels a year
earlier, which the readers may have met. The description arm stays in only as a secondary comparison; the
split of section 4 cannot be carried over, since on series the readers cannot have met no dataset can be
named. The swapped arm is dropped. The test would not reopen the learner of ARC-18, whose development as a
predictor for real panels was stopped by agreed decision (ARC-18 `RESULTS.md`, section 16): its straight-line
fit and the menu would be used as fixed tools.

## 8. Files

- `readers/<arm><r>/answers.csv`, `readers/swap.json`: the nine readers' answers and the swap table, committed
  before scoring. `score19_out.txt`: the scorer's output. `score19_first_run_err.txt`.
- `posthoc1/EXPECT.md`, `read19.py`, `read19_out.txt`.
- `posthoc2/EXPECT.md`, `forward19.py`, `forward/` (one file a dataset), `forward_log.txt`, `read19b.py`,
  `read19b_out.txt`, `lead19.py`, `lead19_out.txt` (written after the reading, to count where the lead sits).
- `audit/AUDIT_REPORT.md`, `audit/NOTES_FOR_AUDITOR.md`, `audit/RESULT_DRAFT_AS_AUDITED.md`,
  `audit/audit_work/` (the auditor's check scripts and their outputs), `audit/verify19.py`,
  `audit/verify19_out.txt`.

## 9. The audit of this text

A fresh assistant instance, confined to a copy of the pilot folder and the first draft, checked the draft
against the files. Its report has 29 findings: 6 statements contradicted by a file, 1 unsupported, 4 that
reach beyond their figures, 7 omissions and 11 minor points. No figure was mis-copied, and the scorer and the
three reading scripts reproduced their saved outputs byte for byte. Three findings changed the reading:

- The memory paragraph set a mean over 39 answers beside a count of 44, put one dataset in the group my own
  judgment excluded it from, and read a comparison against SMOOTH as evidence about recall. The draft said
  "That is not what recalling later values would give"; section 4 now says what the files carry.
- The sentence on what the three S readers wrote rested on two recorded messages. The third message existed
  and is now recorded, late and marked as late.
- "Six datasets carry the lead" gave one end only.

All 29 are applied above, several not in the audit's own words. Where the difference matters: for finding 11
the audit's replacement sentence gave only the figures on one side, and its own list of what goes the other
way is restored. For finding 8 the third reader's message is recorded instead of declared missing. For finding
13 the interval and the count are added, for finding 14 the families of the 16 answers, and for finding 27
"one family" is widened to name the two-family rule it cites. Every figure taken from the audit was
re-computed by `audit/verify19.py`, committed before it was run: 60 lines, 0 differ.

The audit could not check when anything was written or committed. The order is in the repository's history:
the protocol, the two notes on the swapped arm, the answers, the scores, post-hoc 1's script and expectations,
its output, post-hoc 2's script and expectations, its outputs, the count of the lead, the audit with the unrun
re-check, the re-check's output, this text. Section 7's second paragraph, the last note in `PILOT.md` and this
section were written after the audit and have not been audited, and the corrections as applied have not been
through a second audit.
