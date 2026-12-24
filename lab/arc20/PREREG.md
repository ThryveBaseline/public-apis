# ARC-20: does a reader choose the forecasting mechanism better than rules do, on values it cannot have seen?

Registration. Written 2026-12-24 12:22 UTC, after a code audit by a fresh assistant instance and its repairs,
after a second check of those repairs by another fresh instance and its repairs (both in `audit/`), after an
outside review of the proposal that asked for one more rival (section 5), and before any value of the 2025 or
2026 season was built or looked at (section 8 says exactly what was seen). Frozen by `FREEZE.sha256`. Outcomes
are public data; nothing here is hidden material.

## 1. Question

A fleet of subjects is followed week by week. Five weeks are known and the next 7 to 13 are wanted. A fresh
assistant instance (the reader) chooses, for each fleet, how the forecast is made: every subject stays at its
last value, every subject repeats last year's course, or the subjects follow one of 35 law shapes fitted to
the five weeks. A numeric tool then makes the forecast. Three questions, in this order of weight:

1. **Knowledge.** Does a reader that is told what the subjects and the outcome are and when the weeks fall
(arm K) choose better than a reader shown the numbers only (arm N), on values from after the readers'
knowledge ends?
2. **Reader against rules.** Does either arm choose better than rules that use no reader: last value, last
year's course, a rule that picks between those two from the five weeks, a chooser over the reader's whole menu
validated inside the five weeks, last season's winner, the best fixed shape of an earlier season?
3. **Earlier seasons against the latest.** Is the description worth more on seasons whose values the readers
could have met (2024, 2025) than on the season whose values they cannot have met (2026)? A difference between
seasons would not by itself show memory (section 9).

## 2. Why this test, after the ARC-19 pilot

The pilot (`../arc19/pilot/PILOT_RESULT.md`) ran on 36 public datasets that existed when the readers were
made. K minus N was +0.030 [-0.013, +0.083], under its +0.05 line, and the pilot stopped by its own rule. The
numbers-only readers were +0.100 above the best of nine rules without a reader by the mean and +0.010 by the
median, and they named the dataset in 44 of 108 answers. Two audits of that text ended at: the pilot shows
neither that recognition helped nor that it did not. A test on public data that existed when the readers were
made cannot settle that. This one uses weekly series for August to December 2026, which lie after the date the
platform gives for the end of the readers' knowledge (June 2026), beside the same panels in 2025 and 2024.

Two things changed between the pilot and this design, both decided on the 2024 development season (section 6)
before any 2025 or 2026 value was built:

- On these panels the choice of a shape alone has limited room. In 2024 "every subject stays at its last
  value" is +0.193 against SMOOTH and the best shape in hindsight +0.411. The mechanism matters more than the
  shape: last year's course is +0.80 on the weather panel where the last value is -0.17, and -0.77 on one
  virus panel where the last value is +0.22. So the menu gains two answers, `persist` and `seasonal`, and the
  best answer in hindsight is +0.519.
- Which mechanism suits a series is what knowing the quantity should tell. A reader of numbers alone cannot
  know whether five weeks belong to a seasonal series. That makes arm K against arm N a sharper test here than
  it was for shapes.

ARC-18's learner, whose development as a predictor for real panels was stopped by agreed decision
(`../arc18/RESULTS.md`, section 16), is not reopened: its straight-line fit in a given shape and its harness
are used as fixed tools, unchanged.

## 3. Prior art (search summaries only; no paper was read)

- Judgmental selection of forecasting models by people is established. Petropoulos, Kourentzes, Nikolopoulos
  and Siemsen (Journal of Operations Management, 2018) report, from about 700 participants, that people
  choosing among models did on par with or better than selection by information criteria, avoided the worst
  model more often, and that combining the two did best. This test puts a language model in the place of those
  people.
- Language models as forecasters of number sequences: Gruver et al. (LLMTime, 2023) report zero-shot forecasts
  competitive with purpose-built methods; later work disputes how much the language model adds, and one
  summary reports that small noise breaks large models. Williams et al. ("Context is Key", 2025) is a
  benchmark where text is needed for the forecast. Seasonal-naive is the usual yardstick (Chronos normalises
  by it).
- Leakage in testing language models on forecasting: a 2026 study ("Simulated Ignorance Fails") reports that
  telling a model to ignore what it knows does not remove the knowledge and recommends questions from after
  the cutoff; others catalogue leakage through retrieval and through dated documents. That is the reason for
  the 2026 season here.

This test claims no new method. What it adds for this lab: values from after the readers' knowledge ends, a
numbers-only arm beside the description arm, and rules without a reader that choose the mechanism (from the
window, and from last season).

## 4. Design

### 4.1 Seasons

A season is ISO weeks 32 to 49 of a year (bike panels end at week 47 and the blood panel at week 43, where the
fetched files end). Week 32 of 2026 began on 3 August 2026. x is the week counted from 0, the first five weeks
are known, and the rest are held out (13, 11 or 7 weeks).

| season | role | could the readers have met it |
|---|---|---|
| 2024 | development: I have seen every value and every rule's error; the fixed shape and the rules were chosen on it | yes |
| 2025 | not seen by me before the freeze | yes |
| 2026 | not seen by me before the freeze; **the registered verdicts are read on this season** | its values, no; the source and its earlier years, yes |

### 4.2 Panels

22 panels in 9 clusters, built by `build20.py` from the files listed in `FETCH.tsv` (fetched once, 2026-12-24
10:12 to 10:28 UTC; SHA-256 of each file in the log).

| panel | cluster | a subject | the outcome | unit |
|---|---|---|---|---|
| flusight | resp-US | US state, the District of Columbia or a US territory | weekly hospital admissions with influenza per 100,000 | own |
| covidhub | resp-US | the same | weekly count of hospital admissions with COVID-19 | log |
| rki_are | resp-DE | German federal state | weekly consultations for acute respiratory illness per 100,000 | own |
| rki_flu | resp-DE | German federal state | weekly notified influenza cases per 100,000 | own |
| rki_rsv | resp-DE | German federal state | weekly notified RSV cases per 100,000 | own |
| rki_covid7 | resp-DE | German federal state | weekly notified COVID-19 cases per 100,000 | own |
| rki_amelag | resp-DE | wastewater plant in Germany | weekly mean log10 viral load of SARS-CoV-2 | own |
| respicast_ili | resp-EU | European country | weekly incidence of influenza-like illness | log |
| respicast_ari | resp-EU | European country | weekly incidence of acute respiratory infection | log |
| respicast_cov | resp-EU | European country | weekly count of hospital admissions with COVID-19 | log |
| fx | fx | currency | weekly mean exchange rate against the US dollar | ratio |
| my_blood | blood | state of Malaysia | weekly number of blood donations | ratio |
| packagist | software | open-source software package | mean daily downloads in the week | ratio |
| ghcn | weather | weather station | weekly mean air temperature | own |
| cabi, citibike_jc, divvy, baywheels, bluebikes | bikes | docking station of one city's bike-share system (60 largest) | weekly rides started there | ratio |
| jobs_state, jobs_sector | jobs | US state; occupational sector | weekly mean of a job site's seasonally adjusted index of open postings | ratio |
| jobs_country | jobs | country | the same index, not seasonally adjusted | ratio |

Units. "own" is the source's unit. "log" is log10(1 + value), used where the subjects have no common scale (a
count that grows with a state's size; incidences that each country reports in its own way): in the source's
unit one subject carried up to 0.90 of such a panel's error in 2024, and 0.18 to 0.32 after the logarithm.
"ratio" is the value divided by the subject's own mean over the five known weeks.

Rules of the builder, the same in every season:

- A panel keeps the subjects that have a value in every week of the season. Membership therefore depends on
  whether a held-out week has a value, though not on what the value is, with one exception: a bike station
  with no ride in some week has no value for that week and is left out, so the bike panels hold stations that
  were in use in every week of the season (a station that closed, moved or was renamed during the season is
  not in them). The influenza file of the German source writes no row for a week without a case; there, inside
  the span of the file, no row is read as zero.
- A subject whose outcome never changes over the season is left out (the harness cannot use it). In a ratio
  panel a subject needs a positive five-week mean.
- Where a panel has a cap (the bike panels, 60), the subjects with the largest mean over the five known weeks
  are kept.
- The list of software packages is the registry's list of the 60 most downloaded as of December 2026. A
  package is kept only if it was already downloaded in the season of 2023 (a complete season with a positive
  mean over weeks 32 to 36), so that the panel has the same 58 members in every season and no package enters
  with its first year as last year's course; and only if its season one year before is complete with a
  positive mean over its first five weeks. This does not remove the fact that the list was drawn after every
  season (section 9). Arm K is not told when or how the list was drawn: its description says "a widely used
  open-source software package of one language's package registry".
- Daily sources become weekly means of at least 3 days (exchange rates, job index, temperature); blood
  donations are weekly sums of 7 days.
- `prev` is the same subject's value in the same ISO week one year earlier, brought to this year's level over
  the five known weeks: shifted for own and log units, rescaled for ratio units. Where the outcome cannot be
  negative (the respiratory panels except wastewater) the shifted course is not let below zero. A subject
  without a complete earlier year has no `prev`; in a ratio panel it also needs a positive mean over the first
  five weeks of the earlier year.
- Subjects are written by number, in the order of their names.
- A panel with fewer than 8 subjects in a season is left out of that season.

Three exceptions, each fixed here with its reason:

| panel and season | what | why |
|---|---|---|
| flusight and covidhub, 2024 | left out | to my knowledge hospitals' reporting to the source system was voluntary from May to October 2024; in the file the national COVID-19 total falls from 4,197 in week 40 of 2024 to 1,989 in week 41 and stands at 7,952 in week 45 |
| flusight and covidhub, 2025 | `prev` not used (every subject without it) | the year before is 2024 |
| rki_rsv, 2024 | `prev` not used | the source file begins in week 31 of 2023, when notification began |

So 2024 has 20 panels in 8 clusters. A run of the builder that prints subject counts only, and writes and
prints no value, gives 22 panels for 2025 (`respicast_cov` with exactly 8 subjects) and 21 for 2026
(`respicast_cov` has 4 and is left out). Comparisons between seasons use the panels present in every season
compared.

Clusters, not panels, are the unit of resampling: panels of one cluster share a source or a cause (five German
respiratory panels, five bike systems in one autumn).

### 4.3 What a reader sees and answers

`cases20.py` writes one folder a reader with `MENU.md` (`MENU20.md`), `BRIEF.md` and one file a panel. A case
file holds what `../arc19/pilot/tools/windows.py` writes (the five known weeks of 10 subjects, the fleet mean
at each known week, the spread, the range of the input) and how many subjects have values from the year
before. In arm K the file begins with a description written by `describe20.py` from the panel table alone:
what a subject is, what the outcome is and in which unit, and the calendar dates of week 0 and of the last
week wanted (for the two US panels the week runs from Sunday, and the dates say so by a day). For the weather
panel it also says how many stations lie in each hemisphere, from the station list. Arm N has no description.
Both arms are told, in the menu, that the input is a week and that last year's values exist but are not shown.

The answer for a case is `persist`, `seasonal` or one of the 35 shapes of the pilot's menu; a probability that
the answer beats `persist` (left empty for the answer `persist`); and the name of the data series if the
reader believes it recognises it. The brief forbids the network and looking anything up, and asks for a
closing line `outside: no` or `outside: yes`.

Readers are fresh assistant instances, each confined to a copy of its own folder, separate for every season
and arm: 3 an arm for 2026, 2 an arm for 2025 and for 2024, 14 in all. They are started with no choice of
model on my part; section 9 says what follows from that.

### 4.4 Scoring

For a panel, the advantage of an answer is log(SMOOTH's root-mean-squared error over the held-out weeks / the
answer's), errors floored at 0.001, as in ARC-18 and the pilot. SMOOTH is ARC-18's flexible smoother;
`persist` is the forward tool's NAIVE; `seasonal` is SEASONAL of `rules20.py`; a shape is the frozen
straight-line fit in that shape (`ceiling20.py`). An answer not in the menu counts as `persist` and is
counted. A shape that the tool cannot fit on a panel scores as `persist` there and is listed. A panel's value
for an arm is the mean over the arm's readers. Means over panels carry a 95% interval from 4,000 resamples of
clusters (seed 20); the interval from 2,000 resamples of panels (seed 19) is printed beside it and decides
nothing. `analyse20.py` does all of this by lookup in saved files and fits nothing.

Panels of one source group are not independent tests. Beside the interval from resampling clusters, every mean
is printed with the mean of the cluster means, the number of clusters ahead and behind, and the lowest and
highest mean with one cluster left out.

The error of a panel is pooled over its subjects, so a subject on a larger scale counts for more. `rules20.py`
prints, for every panel and season, the largest part of NAIVE's squared error that one subject carries.

## 5. Rules without a reader

All defined in `rules20.py`. Nine are the rivals for the verdicts:

- NAIVE: every subject stays at its last known value. SEASONAL: every subject follows `prev`; a subject
  without it stays at its last value.
- FIXED: the shape `logis` 0.1/0.1 for every panel, the shape with the highest mean on 2024 (picked on 2024
  with hindsight; the next two are within 0.011; frozen here).
- WINSEAS: SEASONAL if, over the five known weeks, `prev` lies nearer the observations than a level line
  through each subject's own mean does; NAIVE otherwise. It uses the same information a reader of arm N has,
  plus last year's values.
- LASTWIN: whichever of NAIVE, SEASONAL and FIXED was best on the same panel one season earlier (NAIVE on a
  tie, and for a panel the earlier season lacks). Where no subject of a panel has `prev`, SEASONAL is set to
  NAIVE exactly, so that the tie rule decides and not the rounding of two computations. For 2025 that is
  2024's table; for 2026, 2025's. It does not exist for 2024. The scripts stop if the earlier table is not
  given for a season after 2024, or if the table given is not of the season one year earlier.
- ROLL, the rival the outside review required: a chooser over the reader's whole menu from the known weeks
  alone. Each of the 37 answers forecasts known weeks 4 and 5 from known weeks 1 to 3; the answer with the
  lowest pooled root-mean-squared error there is taken, and scored as fitted on all five weeks. One origin and
  a horizon of two weeks, because five weeks allow no more. For a shape the error is the forward tool's; for
  `persist`, week 3's value; for `seasonal`, last year's course brought to the level of weeks 1 to 3 (a
  subject without it: week 3's value). Ties go to `persist`, then `seasonal`, then the menu's order; a shape
  without a forward error is not a candidate.
- LASTALL: LASTWIN over the reader's whole menu: the answer of the 37 that was best on the same panel one
  season earlier (ties as for ROLL; `persist` for a panel the earlier season lacks). The earlier season is
  legal history for a forecast made in August.
- DAMPEDP and FORWARDslow: the two best rules of the pilot's post-hoc 2, unchanged
  (`../arc19/pilot/posthoc2/forward19.py`).

Reported beside them and deciding nothing: DAMPED, FORWARDls, FORWARDread, CRITslow, LINE, DRIFT, FORWARD,
CRIT; BEST (the best shape in hindsight) and BESTALL (the best answer of the menu in hindsight, the ceiling of
what a reader can choose).

## 6. The 2024 development season

Built and scored with the frozen code (`dev2024/`). Against SMOOTH, mean over 20 panels [interval from
resampling clusters]:

| rule | mean | ahead : behind | median |
|---|---|---|---|
| WINSEAS | +0.231 [-0.027, +0.476] | 12 : 8 | +0.102 |
| SEASONAL | +0.220 [-0.119, +0.554] | 13 : 7 | +0.107 |
| FIXED (`logis` 0.1/0.1) | +0.216 [+0.008, +0.434] | 12 : 8 | +0.111 |
| NAIVE | +0.193 [-0.024, +0.440] | 11 : 9 | +0.075 |
| DAMPEDP | +0.192 [-0.032, +0.431] | 14 : 6 | +0.072 |
| FORWARDslow | +0.162 [-0.111, +0.396] | 11 : 9 | +0.121 |
| ROLL | +0.138 [-0.211, +0.476] | 11 : 9 | +0.146 |
| LINE | -0.167 [-0.375, -0.049] | 7 : 13 | -0.147 |
| CRIT (the learner's own criterion) | -0.698 [-1.386, -0.253] | 5 : 15 | -0.433 |
| BEST, in hindsight | +0.411 [+0.225, +0.595] | 18 : 2 | +0.345 |
| BESTALL, in hindsight | +0.519 [+0.300, +0.751] | 19 : 1 | +0.456 |

SEASONAL is more than 0.10 ahead of NAIVE on 10 panels and more than 0.10 behind on 8. WINSEAS takes SEASONAL
on 3 panels (two European syndromic panels and the country job index) and misses the weather panel and the
German influenza panel, where SEASONAL is ahead by 0.97 and 0.54. On 2024 it is a weak chooser: +0.038
[-0.031, +0.165] above NAIVE. ROLL was defined once, from the review's wording, and run once on 2024; nothing
in it was tuned. It takes a shape on 17 of the 20 panels and `seasonal` on 3 (the weather panel, one bike
system, one European panel), and ends below NAIVE by the mean and above it by the median: with three weeks to
fit and two to judge, a fitted shape usually looks better inside the window than staying level does. LASTWIN
and LASTALL do not exist for 2024. One subject carries more than 0.3 of NAIVE's squared error in four panels:
fx 0.65, jobs_country 0.41, rki_rsv 0.39, respicast_cov 0.32. For SEASONAL's squared error there are seven:
jobs_state 0.59, packagist 0.47, jobs_country 0.39, rki_rsv 0.39, respicast_cov 0.33, rki_flu 0.33, fx 0.31.

**The table before the audit.** My first build of 2024 gave NAIVE +0.300, WINSEAS +0.356 and BESTALL +0.615 on
22 panels. The code audit found faults in the builder (`audit/AUDIT_REPORT.md`; what was done about each
finding is in `audit/REPAIRS.md`), and the table above is the repaired one. The first table is kept in
`audit/REPAIRS.md` and decides nothing. A second check of the repairs by another fresh instance
(`audit/check2/CHECK_REPORT.md`) found the repairs right and three more things: a tie between NAIVE and
SEASONAL decided by rounding, a package that would have entered the software panel of a later season with its
first year as `prev`, and a sentence that told arm K the software list was drawn after the outcome. Each is
repaired (`audit/REPAIRS.md`, second part); none of them changes a figure of the 2024 table.

**What the test can show.** Differences between two choosers on 2024 have intervals of about +/-0.10 (WINSEAS
minus NAIVE) to +/-0.21 (SEASONAL minus NAIVE); BESTALL is +0.288 [+0.174, +0.458] above WINSEAS. A made-up
reader that answers `seasonal` on weather, the five bike panels, the two German and two European
influenza-type panels and RSV, and `persist` elsewhere, scores +0.371 on 2024: +0.178 [+0.066, +0.325] above
NAIVE and +0.140 [+0.038, +0.282] above WINSEAS. It was written after seeing 2024 and is in no file but this
paragraph, so it shows the size of lead this test could separate, about 0.15, and not what a reader will do. A
lead of the size the pilot found (+0.10) could fall on either side of "not separated". The test has one
unmeetable season and nine clusters, and I register it knowing that.

## 7. Verdicts and expectations

The verdicts are read on the 2026 season. Each is printed by `analyse20.py`.

- **V1, knowledge.** K minus N. "Knowing the quantity helps" if the mean is at least +0.05 and the interval
  lies above 0. "No sign that it helps" if the interval lies below +0.05. Otherwise "not settled".
- **V2, reader against rules.** Arm K, and arm N, minus NAIVE, minus ROLL, and minus the rule of the nine with
  the highest mean on 2026 (picked after the fact, which favours the rule). For each: "ahead" if the interval
  lies above 0, "behind" if below, otherwise "not separated". Beside it, of how many of the nine rules the arm
  is above by the mean.
- **V3, earlier seasons against the latest (secondary).** On panels present in all three seasons: (K minus N,
  mean of 2024 and 2025) minus (K minus N, 2026). "The description was worth more in the earlier seasons" if
  the interval lies above 0; "worth more in the latest" if below; otherwise "not separated". This is a
  comparison of how the readers generalise over time. A difference between years does not identify memory as
  its cause (section 9), and whatever it shows is read as a description.
- **Discrimination (secondary).** For an arm: the share of `seasonal` among its answers on panels where
  SEASONAL is more than 0.10 ahead of NAIVE, minus that share where NAIVE is more than 0.10 ahead.
- **Printed beside these and deciding nothing:** each arm as a share of the best answer in hindsight; each arm
  "with the switch" (`persist` wherever the reader's stated probability is under 0.5); each reader alone; what
  the readers wrote under "recognised"; and every comparison pooled over the three seasons.

What each outcome would mean. If V1 says "helps", knowing the quantity chooses the mechanism where it did not
choose the shape, on values the reader cannot have seen. If V1 says "no sign", the pilot's finding extends to
mechanisms. If arm K is "ahead" of NAIVE, of ROLL and of the season's top rule, a reader with knowledge
chooses better than the rules I and the outside reviewer could write, on values it cannot have seen. If "not
separated", there is no demonstrated advantage of a reader over simple rules, at this test's power. If
"behind", the rules are the better chooser.

Expectations, written before any 2025 or 2026 value was built. Probabilities are mine; events refer to 2026
unless they say otherwise.

| | event | probability |
|---|---|---|
| X1 | arm K is above SMOOTH by the mean | 0.82 |
| X2 | arm K is above NAIVE by the mean | 0.65 |
| X3 | V2, K against NAIVE: "ahead" | 0.25 |
| X4 | V2, K against NAIVE: "behind" | 0.06 |
| X5 | arm K is above WINSEAS by the mean | 0.58 |
| X6 | K minus N is above 0 by the mean | 0.75 |
| X7 | V1: "helps" | 0.33 |
| X8 | V1: "no sign" | 0.12 |
| X9 | arm N is above NAIVE by the mean | 0.35 |
| X10 | arm K's discrimination is larger than arm N's | 0.82 |
| X11 | arm K's discrimination is at least +0.20 | 0.60 |
| X12 | `seasonal` is at least 0.25 of arm K's answers | 0.80 |
| X13 | `seasonal` is at most 0.15 of arm N's answers | 0.65 |
| X14 | the rule of the nine with the highest mean is WINSEAS, LASTWIN or LASTALL | 0.50 |
| X15 | arm K is above at least six of the nine rules by the mean | 0.50 |
| X16 | BESTALL is at least +0.45 | 0.65 |
| X17 | SEASONAL minus NAIVE has the same sign in 2026 as in 2025 on at least 14 of the 21 panels in both; a panel where the difference is zero in either season, as it is for the two US panels in 2025 by design, is not counted as the same | 0.35 |
| X18 | V3: "the description was worth more in the earlier seasons" | 0.10 |
| X19 | pooled over the three seasons, K minus NAIVE has an interval above 0 | 0.35 |
| X20 | every reader's closing line is `outside: no` | 0.93 |
| X21 | a fault in the builder that needs a logged correction is found in 2025 or 2026 | 0.25 |
| X22 | arm K is above LASTWIN by the mean | 0.45 |
| X23 | arm K is above ROLL by the mean | 0.72 |
| X24 | V2, K against ROLL: "ahead" | 0.28 |
| X25 | ROLL is above NAIVE by the mean | 0.35 |
| X26 | LASTALL is above LASTWIN by the mean | 0.40 |

My single most likely picture: arm K above NAIVE and ROLL and near LASTWIN, arm N near NAIVE, K minus N
positive and "not settled", and no verdict of "ahead" against the season's top rule.

## 8. What I had seen when this was written

- Every value of the 2024 season and of 2023 as its `prev`, and every rule's error on 2024, in several builds:
  before the audit and after each round of repairs. The last is `dev2024/`.
- While scouting sources, before any builder existed, a script printed the first and the last data row of ten
  source files. A last row is one subject's value in one week of late 2026. No choice in this design used
  those rows.
- The first 300 characters of one response of a package registry that is not used.
- Structure only: column names and date ranges of the source files; the listing of the bike-share buckets; the
  header line of every bike file (80 files, none lacking the two needed columns); the last week label of the
  German influenza file; the readme of the job index's public repository (which says which columns are
  seasonally adjusted).
- Subject counts of every panel for 2025 and 2026, from runs of the builder that write and print no value,
  before the repairs and after each round of them. The two checking instances ran the same counts and, for
  structure, counted rows by year in some source files.
- From the second check: its report, which holds 2024 and 2023 values, structure and counts, and one figure it
  labels hypothetical (what one package's error would be if it held its level), computed from 2024 values.
- From the code audit: its report, which holds 2024 and 2023 values, structure and counts. The auditing
  instance worked under the same rule and reports that, while probing structure, it saw two per-year row
  tallies that hint at levels in later years (zero rows in the RSV file, below-limit flags in the wastewater
  file); they are not in its report and I have not seen them. Its statement that 34 of the 80 weather-station
  files hold no temperature after August 2025 is structure and is in the report.
- The outside review of the proposal, which arrived in the shared channel before this freeze: it judged the
  test worth running, required ROLL, and asked for the points on recognition, identity, the reading of the
  season contrast and source groups that sections 4.4, 7, 9 and 10 now carry. It reports having read the
  pilot's files; it holds no value of 2025 or 2026.
- Nothing else of 2025 or 2026: no panel file, no window file, no error of any rule.

## 9. Limits, stated before the run

- **Power.** Section 6. One unmeetable season of 21 panels in 9 clusters.
- **The readers' confinement is by instruction.** Each reader works in a copy of its folder and is told not to
  use the network. I cannot remove its tools, and I do not read its working record. The 2026 values are
  public, so a reader that broke the instruction could look them up. What stands against that is the
  instruction, the closing line, and that an answer is one of 37 labels.
- **Which model reads.** The readers are started from this session with no choice of model, and by the
  platform's rule they then run on this session's model. The evidence I can give is what the platform reports
  for this session (the configured model and the model that served its latest turn), read before the first
  reader starts and after the last ends, and the platform's statement that this model's knowledge ends in June
  2026. That is the platform's word about itself, not a check of mine; I cannot see which model served each
  reader. An older model would have met less, not more. The exact identifiers are given in the shared channel
  and not in this repository.
- **"Cannot have met" is about the values.** A reader can know how influenza or bike traffic usually goes in
  autumn; that is the knowledge the test is about. It can also recognise the source, the subjects and the
  earlier years of a continuing series, in 2026 as in any season: recognising a dataset is compatible with its
  new values being unseen. What it cannot have seen are the values of August to December 2026. The
  "recognised" column is therefore read in every season, and a named source in 2026 is not a sign of a leak.
- **The rules were chosen on 2024.** FIXED was picked with hindsight on 2024, and WINSEAS was defined after
  seeing the first 2024 table (its first definition, not tuned, and weak on the repaired table). On 2024
  itself the comparison of readers with these rules favours the rules. K minus N on 2024 does not have that
  fault.
- **What neither check covered.** The frozen modules of ARC-17 and ARC-18 and the pilot's tools were read and
  not tested; the bike panels were not recounted independently after the repairs; the rule ROLL was added
  after the second check and has my own check only (`audit/verify_roll.py`).
- **The builder was repaired on 2024.** The audit's faults were found and repaired with 2024 and 2023 values
  only. The same faults could take another form in 2025 or 2026, where I cannot look before the answers are
  in; section 10 says what happens then.
- **Membership needs a complete season.** A subject with a missing held-out week is not in the panel, and a
  bike station with a week without a ride is not either. Every answer and every rule is scored on the same
  subjects, so this does not favour one chooser, but the panels are the survivors of their season.
- **The software list is of December 2026.** The panel's 58 packages were in use in 2023 and are still among
  the 60 most downloaded in December 2026: they are survivors, in every season, and for 2026 the list was
  drawn 18 days after the last held-out week. In 2024 all 58 end the season above their last known week.
  Growth is over-represented, and every answer that rises is favoured there for a reason no reader is told. It
  is one panel and one cluster; every mean is also printed with one cluster left out.
- **One subject can carry a panel.** Section 6 gives the 2024 figures; the shares of NAIVE's and of SEASONAL's
  error are printed for every season. The resp-EU panels have 9 to 14 subjects in 2024, and `respicast_cov`
  sits on the threshold of 8 in 2025.
- **The US hospital panels.** They are missing from 2024 and have no `prev` in 2025, so `seasonal` equals
  `persist` there in 2025 and LASTWIN for 2026 learns nothing about `seasonal` from them. In 2026 they are
  built like the others.
- **The weather panel shrinks.** 58 stations in 2024; the counts-only runs give 28 for 2025 and 26 for 2026,
  because many station files stop in 2025. Arm K is told the count by hemisphere.
- **The wastewater panel** takes every measured value: the source's flags for values under the limit of
  quantification and for a change of laboratory are ignored, and a weekly mean is often one sample.
- **Seasons differ.** V3 compares seasons; a season where the usual course failed would lower arm K for a
  reason that is not memory, and the panels, their subjects and the state of the sources differ between
  seasons too. V3 is a statement about generalisation over time and is read as a description.
- **ROLL has one origin.** Five known weeks allow one split (three to fit, two to judge). A chooser with more
  history could do better; LASTALL is the form that uses the season before.
- **The latest weeks of 2026 are as published on the day of the fetch.** Week 49 of 2026 ended on 6 December
  and the files were fetched on 24 December. Surveillance counts of recent weeks are often revised upward
  later; the 2024 and 2025 values are settled. So the held-out end of 2026 may sit lower in these files than
  it will in a year's time, which would favour answers that stay low. Every answer and every rule is scored
  against the same values, so this moves levels more than it moves comparisons, but it is one more way in
  which 2026 differs from the other seasons.
- **The description gives the date.** Arm K is told what and when; arm N neither. V1 is about the two
  together.
- **`seasonal` leans on one earlier year.** Subjects without it fall back to their last value (most of the
  wastewater panel). A reader is told how many have it.
- **The menu, the brief and the panel table are mine.** Another menu could give another answer.
- **Not tested here:** letting the reader write the rule, giving it last year's numbers, or combining readers
  with rules.

## 10. Procedure after the freeze

1. Commit the freeze. Post it in the shared channel.
2. `season_run.sh panels` for 2025 and 2026: panel files, descriptions, window files. This computes no error.
I look at the build reports (subject counts) and at nothing else. Commit.
3. `cases20.py` for 2024, 2025 and 2026. Read what the platform reports as this session's model; start the 14
readers, each in a copy of its own folder that holds its menu, brief and case files and nothing else; read the
platform's report again when the last has ended. Commit each answers file and each closing line as received,
and the two reports in words, before step 4.
4. `season_run.sh rules` for 2025 with 2024's table for LASTWIN, then for 2026 with 2025's. Commit the
outputs.
5. `analyse20.py` on the three seasons. Commit its output. Only then write the result text, have a fresh
instance audit it against the outputs, and post.

Faults. A fault found after the freeze is written to `CORRECTIONS.md` before it is repaired. A panel's builder
may be repaired only while that panel's step-4 outputs do not exist; if its window file changes after readers
answered, their answers for that panel are set aside and the panel is reported apart: the analysis is run with
and without it (`ARC20_DROP_PANELS`), and both outputs are committed. A reader that returns no usable file is
replaced once by a fresh one, and both are recorded. A reader whose closing line is `outside: yes` is
reported, and the analysis is run with and without it (`ARC20_DROP_READERS`). A scoring fault is repaired by a
logged correction that keeps both outputs. The stage scripts stop at a failed step and refuse to write over
existing outputs; a mistyped entry in either variable, or one that names a reader or panel the seasons do not
have, stops the analysis.

## 11. Files

- `PREREG.md` (this file), `MENU20.md`, `build20.py`, `describe20.py`, `cases20.py`, `ceiling20.py`,
  `rules20.py`, `analyse20.py`, `season_run.sh`.
- `FETCH.tsv` and `fetch/` (how the raw files were fetched; the raw files, about 1.8 GB, are not in the
  repository).
- `dev2024/`: the development season as built and scored by the frozen code. Its ceiling and forward files
  carry the seconds each fit took, so a rebuild reproduces every result and differs in that field.
- `audit/`: the code audit before the freeze (the brief, the report, the auditing instance's scripts),
  `REPAIRS.md`, and my own checks of its findings and of the repairs with their outputs, the second check of
  the repairs (`check2/`: its brief, its report and its scripts with their outputs), and the check of ROLL
  (`verify_roll.py`).
- Used unchanged from earlier work: `../arc19/pilot/tools/windows.py`, `../arc19/pilot/tools/law_ceiling.py`,
  `../arc19/pilot/posthoc2/forward19.py`, and the frozen modules of ARC-17 and ARC-18 they import.
  `FREEZE.sha256` lists their hashes too.
