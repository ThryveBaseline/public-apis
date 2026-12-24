# Code audit before a freeze: ARC-20

You are auditing the code and the registration draft of an experiment before it is frozen. Nothing has been
run on the test data yet. Your job is to find faults now, while they can still be repaired.

## What the experiment is

Read `lab/arc20/PREREG.md` first. In short: weekly public series (22 panels); five weeks are known, the rest
of a season is held out; a reader chooses how to forecast (persist, seasonal, or one of 35 shapes); rules
without a reader are the rivals. Season 2024 is the development season and is fully built in
`lab/arc20/dev2024/`. Seasons 2025 and 2026 are the test and have NOT been built.

## The one hard rule

The author must stay blind to 2025 and 2026 values, and so must your report.
- You may read the raw source files under
  `<SCRATCH>/arc20/raw` (read only; write nothing there). They contain all years.
- You may build or print values of 2024 and 2023 only. Do not run the builder for 2025 or 2026 except in its
  counts-only mode (`<out dir>` given as `-`). Do not print, plot, summarise or report any value, mean, trend
  or error of 2025 or 2026, in your report or in any file you leave behind. Structure (column names, date
  ranges, row counts, subject counts) is fine for any year.

## Where to work

Work only inside this folder: `<SCRATCH>/arc20audit`. Write your scripts and outputs under `audit_work/` and your report to
`AUDIT_REPORT.md` here. Do not use the network. Do not touch any other folder except reading the raw files.
Run python as `python3 -s -B` (and `-I` for anything that reads raw files) with OPENBLAS_NUM_THREADS=1, from
this folder as the working directory, so that `lab/...` paths resolve. The machine has 4 CPUs; no installs;
numpy and pandas only.

## What to check, in this order of weight

1. **Does each panel hold what its description says?** `lab/arc20/build20.py`: for each of the 22 adapters,
   check against the raw file's columns that the outcome is what the panel table says (the quantity, per
   100,000 or a count, weekly sum or mean, which rows are excluded), that ISO weeks are assigned rightly
   (week boundaries, year boundaries, a date that names the end of a week against one that names its start),
   that subjects are what the table says, and that nothing is double counted. An arm of the experiment is told
   these descriptions, so a description that does not fit the numbers is a serious fault.
2. **Does anything that selects or shapes a panel use held-out values?** The subjects kept, the 60 largest,
   the ratio to the first-five-week mean, and `prev` (last year's course brought to this year's level) must
   use only the five known weeks of the season and the earlier year. Check `prev` is the same ISO week one
   year earlier and never the same year.
3. **Do the rules do what the registration says, with only the information it says?** `lab/arc20/rules20.py`:
   NAIVE, SEASONAL, WINSEAS, LASTWIN, FIXED, BESTALL, the lookups for `persist` and `seasonal`, the check
   lines. In particular, WINSEAS must use the five known weeks and `prev` only.
4. **Does the analysis apply the registered verdict rules?** `lab/arc20/analyse20.py` against sections 4.4,
   5 and 7 of the registration: the scoring lookup, what happens to an answer that is not in the menu, the mean
   over readers, the cluster resampling, V1, V2, V3, discrimination, the choice of the season's top rule, the
   cross-season part (common panels, contrast, pooled).
5. **Can a reader's folder leak?** `lab/arc20/cases20.py`, `describe20.py`, `MENU20.md`, and
   `lab/arc19/pilot/tools/windows.py`: an arm-N file must hold no description, date or name; no file of either
   arm may hold a held-out value or a value of the year before; the description must not say how the outcome
   went. Build the reader folders for dev2024 into `audit_work/` and look.
6. **Is the registration true to the files?** Every figure in section 6 against `lab/arc20/dev2024/`; the panel
   table against `build20.py`; the description of each rule against the code; section 10 against
   `season_run.sh`. Say where the text promises something the code does not do.
7. **Anything else that would make the 2026 result wrong or unreadable**, including a builder that would
   fail or silently change on 2025 or 2026 (a file format that changes between years, a source whose last weeks
   are incomplete, provisional recent values). Use structure and counts only for those years.

You may re-run the 2024 season end to end into `audit_work/` with
`bash lab/arc20/season_run.sh panels <raw dir> audit_work/s2024 2024` and then
`bash lab/arc20/season_run.sh rules audit_work/s2024 4`, and compare with `lab/arc20/dev2024/`.

## The report

For each finding: a number; a class (FAULT: would make a result wrong; LEAK; MISMATCH: text and code disagree;
RISK: could go wrong on the test seasons; NIT); the file and line; what is wrong, with the evidence (a
computed witness where one can be computed, from 2024 or 2023 values or from structure); and the smallest
repair. Start the report with the count by class and the two or three findings that matter most. Say plainly
what you checked and found right, and what you could not check. Do not soften a fault and do not pad with
praise. When done, hand back with the path of the report and its first paragraph.
