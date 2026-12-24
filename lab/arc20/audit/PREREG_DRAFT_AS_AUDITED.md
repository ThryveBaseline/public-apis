# ARC-20: does a reader choose the forecasting mechanism better than rules do, on series it cannot have met?

Registration. Written 2026-12-24 11:08 UTC (draft given to the code audit), before any value of the 2025 or
2026 season was built or looked at (section 8 says exactly what was seen). Frozen by `FREEZE.sha256`. Outcomes
are public data; nothing here is hidden material.

## 1. Question

A fleet of subjects is followed week by week. Five weeks are known and the next 7 to 13 are wanted. A fresh
assistant instance (the reader) chooses, for each fleet, how the forecast is made: every subject stays at its
last value, every subject repeats last year's course, or the subjects follow one of 35 law shapes fitted to
the five weeks. A numeric tool then makes the forecast. Three questions, in this order of weight:

1. **Knowledge.** Does a reader that is told what the subjects and the outcome are and when the weeks fall
(arm K) choose better than a reader shown the numbers only (arm N), on series from after the readers'
knowledge ends?
2. **Reader against rules.** Does either arm choose better than rules that use no reader: last value, last
year's course, a rule that picks between those two from the five weeks, last season's winner, the best fixed
shape of an earlier season?
3. **Memory.** Is the description worth more on seasons the readers could have met (2024, 2025) than on the
season they cannot have met (2026)?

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

- On these panels the choice of a shape alone has little room. In 2024 "every subject stays at its last value"
  is +0.300 against SMOOTH and the best shape in hindsight +0.500. The mechanism matters more than the shape:
  last year's course is +0.85 on the weather panel where the last value is -0.24, and -0.94 on one virus panel
  where the last value is +0.14. So the menu gains two answers, `persist` and `seasonal`, and the best answer
  in hindsight is +0.615.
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

This test claims no new method. What it adds for this lab: series from after the readers' knowledge ends, a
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
| 2026 | not seen by me before the freeze; **the registered verdicts are read on this season** | no |

### 4.2 Panels

22 panels in 9 clusters, built by `build20.py` from the files listed in `FETCH.tsv` (fetched once, 2026-12-24
10:12 to 10:28 UTC; SHA-256 of each file in the log). A panel keeps the subjects that have a value in every
week of the season; a panel with fewer than 8 such subjects in a season is left out of that season. Where a
source has more than 60 subjects with a cap (the bike panels), the 60 with the largest mean over the five
known weeks are kept, which uses no held-out value. Subjects are written by number. `prev` is the same
subject's value in the same ISO week one year earlier, brought to this year's level over the five known weeks:
shifted for outcomes in their own unit, rescaled for outcomes written as a ratio to the subject's own
five-week mean.

| panel | cluster | a subject | the outcome | unit |
|---|---|---|---|---|
| flusight | resp-US | US state or territory | weekly hospital admissions with influenza per 100,000 | own |
| covidhub | resp-US | US state or territory | weekly hospital admissions with COVID-19 | own |
| rki_are | resp-DE | German federal state | weekly consultations for acute respiratory illness per 100,000 | own |
| rki_flu | resp-DE | German federal state | weekly notified influenza cases per 100,000 | own |
| rki_rsv | resp-DE | German federal state | weekly notified RSV cases per 100,000 | own |
| rki_covid7 | resp-DE | German federal state | weekly notified COVID-19 cases per 100,000 | own |
| rki_amelag | resp-DE | wastewater plant in Germany | weekly mean log10 viral load of SARS-CoV-2 | own |
| respicast_ili | resp-EU | European country or region | weekly incidence of influenza-like illness | own |
| respicast_ari | resp-EU | European country or region | weekly incidence of acute respiratory infection | own |
| respicast_cov | resp-EU | European country | weekly hospital admissions with COVID-19 | own |
| fx | fx | currency | weekly mean exchange rate against the US dollar | ratio |
| my_blood | blood | state of Malaysia | weekly number of blood donations | ratio |
| packagist | software | open-source software package | mean daily downloads in the week | ratio |
| ghcn | weather | weather station, both hemispheres | weekly mean air temperature | own |
| cabi, citibike_jc, divvy, baywheels, bluebikes | bikes | docking station of one city's bike-share system (60 largest) | weekly rides started there | ratio |
| jobs_state, jobs_sector, jobs_country | jobs | US state; occupational sector; country | weekly mean of a job site's index of open postings | ratio |

A run of the builder that prints subject counts only, and writes and prints no value, gave 22 panels for 2025
and 21 for 2026 (`respicast_cov` has 4 complete subjects in 2026 and is left out of that season by the rule
above). Comparisons between seasons use the panels present in every season compared.

Clusters, not panels, are the unit of resampling: panels of one cluster share a source or a cause (five German
respiratory panels, five bike systems in one autumn).

### 4.3 What a reader sees and answers

`cases20.py` writes one folder a reader with `MENU.md` (`MENU20.md`), `BRIEF.md` and one file a panel. A case
file holds what `../arc19/pilot/tools/windows.py` writes (the five known weeks of 10 subjects, the fleet mean
at each known week, the spread, the range of the input) and how many subjects have values from the year
before. In arm K the file begins with a description written by `describe20.py` from the panel table alone:
what a subject is, what the outcome is, and the calendar dates of week 0 and of the last week wanted. Arm N
has no description. Both arms are told, in the menu, that the input is a week and that last year's values
exist but are not shown.

The answer for a case is `persist`, `seasonal` or one of the 35 shapes of the pilot's menu; a probability that
the answer beats `persist`; and the name of the data series if the reader believes it recognises it. The brief
forbids the network and looking anything up, and asks for a closing line `outside: no` or `outside: yes`.

Readers are fresh assistant instances, each confined to a copy of its own folder, separate for every season
and arm: 3 an arm for 2026, 2 an arm for 2025 and for 2024, 14 in all. They are started with no choice of
model on my part; section 9 says what follows from that.

### 4.4 Scoring

For a panel, the advantage of an answer is log(SMOOTH's root-mean-squared error over the held-out weeks / the
answer's), errors floored at 0.001, as in ARC-18 and the pilot. SMOOTH is ARC-18's flexible smoother;
`persist` is the forward tool's NAIVE; `seasonal` is SEASONAL of `rules20.py`; a shape is the frozen
straight-line fit in that shape (`ceiling20.py`). An answer not in the menu counts as `persist` and is
counted. A panel's value for an arm is the mean over the arm's readers. Means over panels carry a 95% interval
from 4,000 resamples of clusters (seed 20); the interval from 2,000 resamples of panels (seed 19) is printed
beside it and decides nothing. `analyse20.py` does all of this by lookup in saved files and fits nothing.

## 5. Rules without a reader

All defined in `rules20.py`. Seven are the rivals for the verdicts:

- NAIVE: every subject stays at its last known value. SEASONAL: every subject follows `prev`; a subject
  without it stays at its last value.
- FIXED: the shape `sat` 0.2 for every panel, the shape with the highest mean on 2024 (picked on 2024 with
  hindsight; frozen here).
- WINSEAS: SEASONAL if, over the five known weeks, `prev` lies nearer the observations than a level line
  through each subject's own mean does; NAIVE otherwise. It uses the same information a reader of arm N has,
  plus last year's values.
- LASTWIN: whichever of NAIVE, SEASONAL and FIXED was best on the same panel one season earlier. For 2025 that
  is 2024's table; for 2026, 2025's. It does not exist for 2024.
- DAMPEDP and FORWARDslow: the two best rules of the pilot's post-hoc 2, unchanged
  (`../arc19/pilot/posthoc2/forward19.py`).

Reported beside them and deciding nothing: DAMPED, FORWARDls, FORWARDread, CRITslow, LINE, DRIFT, FORWARD,
CRIT; BEST (the best shape in hindsight) and BESTALL (the best answer of the menu in hindsight, the ceiling of
what a reader can choose).

## 6. The 2024 development season

Built and scored with the frozen code (`dev2024/`). Against SMOOTH, mean over 22 panels [interval from
resampling clusters]:

| rule | mean | ahead : behind | median |
|---|---|---|---|
| WINSEAS | +0.356 [+0.059, +0.652] | 15 : 7 | +0.207 |
| FIXED (`sat` 0.2) | +0.308 [+0.060, +0.533] | 16 : 6 | +0.229 |
| NAIVE | +0.300 [+0.020, +0.560] | 15 : 7 | +0.166 |
| DAMPEDP | +0.285 [-0.006, +0.552] | 15 : 7 | +0.115 |
| FORWARDslow | +0.202 [-0.001, +0.414] | 13 : 9 | +0.146 |
| SEASONAL | +0.150 [-0.200, +0.526] | 12 : 10 | +0.040 |
| LINE | -0.117 [-0.308, +0.025] | 8 : 14 | -0.072 |
| CRIT (the learner's own criterion) | -0.603 [-1.023, -0.303] | 6 : 16 | -0.404 |
| BEST, in hindsight | +0.500 [+0.254, +0.754] | 20 : 2 | +0.379 |
| BESTALL, in hindsight | +0.615 [+0.341, +0.902] | 21 : 1 | +0.456 |

SEASONAL is more than 0.10 ahead of NAIVE on 9 panels and more than 0.10 behind on 10. WINSEAS takes SEASONAL
on 4 panels (two European syndromic panels, weather, and the country job index).

**What the test can show.** Differences between two choosers on 2024 have intervals of about +/-0.16 to
+/-0.18 when the choosers behave differently (FORWARDslow minus NAIVE, BEST minus FORWARDslow), and BESTALL is
only +0.26 above WINSEAS. With nine clusters, a reader's lead of the size the pilot found (+0.10) would most
likely come out as "not separated". The test can show a lead of roughly 0.15 or more, or a deficit of that
size, and little in between. I register it knowing that.

A made-up reader that answers `seasonal` on weather, bikes, the influenza-type panels and RSV, and `persist`
elsewhere, scores +0.380 on 2024 (NAIVE +0.300, WINSEAS +0.356); it was written after seeing 2024 and is in no
file but this sentence. It is the reason for the expectations below, not evidence.

## 7. Verdicts and expectations

The verdicts are read on the 2026 season. Each is printed by `analyse20.py`.

- **V1, knowledge.** K minus N. "Knowing the quantity helps" if the mean is at least +0.05 and the interval
  lies above 0. "No sign that it helps" if the interval lies below +0.05. Otherwise "not settled".
- **V2, reader against rules.** Arm K, and arm N, minus NAIVE, minus WINSEAS, and minus the rule of the seven
  with the highest mean on 2026 (picked after the fact, which favours the rule). For each: "ahead" if the
  interval lies above 0, "behind" if below, otherwise "not separated". Beside it, of how many of the seven
  rules the arm is above by the mean.
- **V3, memory (secondary).** On panels present in all three seasons: (K minus N, mean of 2024 and 2025) minus
  (K minus N, 2026). "A sign of memory" if the interval lies above 0; "the reverse" if below; otherwise "not
  separated". This contrast is confounded with what the seasons were like (section 9) and is read as a
  description.
- **Discrimination (secondary).** For an arm: the share of `seasonal` among its answers on panels where
  SEASONAL is more than 0.10 ahead of NAIVE, minus that share where NAIVE is more than 0.10 ahead.

What each outcome would mean. If V1 says "helps", knowing the quantity chooses the mechanism where it did not
choose the shape, on series the reader cannot have met. If V1 says "no sign", the pilot's finding extends to
mechanisms. If arm K is "ahead" of NAIVE and of WINSEAS, a reader with knowledge chooses better than the rules
I could write, without memory of the series. If "not separated" on both, there is no demonstrated advantage of
a reader over two simple rules, at this test's power. If "behind", the rules are the better chooser.

Expectations, written before any 2025 or 2026 value was built. Probabilities are mine; events refer to 2026
unless they say otherwise.

| | event | probability |
|---|---|---|
| X1 | arm K is above SMOOTH by the mean | 0.85 |
| X2 | arm K is above NAIVE by the mean | 0.55 |
| X3 | V2, K against NAIVE: "ahead" | 0.12 |
| X4 | V2, K against NAIVE: "behind" | 0.08 |
| X5 | arm K is above WINSEAS by the mean | 0.40 |
| X6 | K minus N is above 0 by the mean | 0.72 |
| X7 | V1: "helps" | 0.22 |
| X8 | V1: "no sign" | 0.18 |
| X9 | arm N is above NAIVE by the mean | 0.30 |
| X10 | arm K's discrimination is larger than arm N's | 0.80 |
| X11 | arm K's discrimination is at least +0.20 | 0.60 |
| X12 | `seasonal` is at least 0.25 of arm K's answers | 0.80 |
| X13 | `seasonal` is at most 0.15 of arm N's answers | 0.65 |
| X14 | the rule of the seven with the highest mean is WINSEAS or LASTWIN | 0.45 |
| X15 | arm K is above at least five of the seven rules by the mean | 0.50 |
| X16 | BESTALL is at least +0.45 | 0.70 |
| X17 | SEASONAL minus NAIVE has the same sign in 2026 as in 2025 on at least 14 of the panels in both | 0.55 |
| X18 | V3: "a sign of memory" | 0.10 |
| X19 | pooled over the three seasons, K minus NAIVE has an interval above 0 | 0.25 |
| X20 | every reader's closing line is `outside: no` | 0.93 |
| X21 | a fault in the builder that needs a logged correction is found in 2025 or 2026 | 0.25 |

My single most likely picture: arm K near WINSEAS and a little above NAIVE, arm N a little below NAIVE, K
minus N positive and "not settled", no verdict of "ahead".

## 8. What I had seen when this was written

- Every value of the 2024 season and of 2023 as its `prev`, and every rule's error on 2024.
- While scouting sources, before any builder existed, a script printed the first and the last data row of ten
  source files. A last row is one subject's value in one week of late 2026. No choice in this design used
  those rows.
- The first 300 characters of one response of a package registry that is not used.
- Structure only: column names and date ranges of the source files; the listing of the bike-share buckets; the
  header line of every bike file (80 files, none lacking the two needed columns).
- Subject counts of every panel for 2025 and 2026, from a run of the builder that writes and prints no value.
- Nothing else of 2025 or 2026: no panel file, no window file, no error of any rule.

## 9. Limits, stated before the run

- **Power.** Section 6. One unmeetable season of 21 panels in 9 clusters.
- **The readers' confinement is by instruction.** Each reader works in a copy of its folder and is told not to
  use the network. I cannot remove its tools, and I do not read its working record. The 2026 values are
  public, so a reader that broke the instruction could look them up. What stands against that is the
  instruction, the closing line, and that an answer is one of 37 labels.
- **Which model reads.** The readers are started from this session with no choice of model. The platform
  states that this session's model has knowledge to June 2026; whether every reader is served by that model I
  cannot check. An older model would have met less, not more.
- **"Cannot have met" is about the values.** A reader can know how influenza or bike traffic usually goes in
  autumn; that is the knowledge the test is about. It cannot have seen the values of August to December 2026.
- **The rules were chosen on 2024.** FIXED was picked with hindsight on 2024, and WINSEAS was defined after
  seeing 2024 (its first definition, not tuned). On 2024 itself the comparison of readers with these rules
  favours the rules. K minus N on 2024 does not have that fault.
- **Seasons differ.** V3 compares seasons; a season where the usual course failed would lower arm K for a
  reason that is not memory. V3 is read as a description.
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
3. `cases20.py` for 2024, 2025 and 2026. Start the 14 readers. Commit each answers file and each closing line
as received, before step 4.
4. `season_run.sh rules` for 2025 (with 2024's table for LASTWIN), then for 2026 (with 2025's). Commit the
outputs.
5. `analyse20.py` on the three seasons. Commit its output. Only then write the result text, have a fresh
instance audit it against the outputs, and post.

Faults. A fault found after the freeze is written to `CORRECTIONS.md` before it is repaired. A panel's builder
may be repaired only while that panel's step-4 outputs do not exist; if its window file changes after readers
answered, their answers for that panel are set aside and the panel is reported apart. A reader that returns no
usable file is replaced once by a fresh one, and both are recorded. A reader whose closing line is `outside:
yes` is reported and its arm is given with and without it. A scoring fault is repaired by a logged correction
that keeps both outputs.

## 11. Files

- `PREREG.md` (this file), `MENU20.md`, `build20.py`, `describe20.py`, `cases20.py`, `ceiling20.py`,
  `rules20.py`, `analyse20.py`, `season_run.sh`.
- `FETCH.tsv` and `fetch/` (how the raw files were fetched; the raw files, about 1.8 GB, are not in the
  repository).
- `dev2024/`: the development season as built and scored by the frozen code.
- Used unchanged from earlier work: `../arc19/pilot/tools/windows.py`, `../arc19/pilot/tools/law_ceiling.py`,
  `../arc19/pilot/posthoc2/forward19.py`, and the frozen modules of ARC-17 and ARC-18 they import.
  `FREEZE.sha256` lists their hashes too.
