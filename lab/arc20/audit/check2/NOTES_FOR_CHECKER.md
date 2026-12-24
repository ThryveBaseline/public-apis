# Second check before a freeze: the repairs to ARC-20

A first audit of this experiment's code found faults, and the author repaired them. You are a fresh, independent
checker of the REPAIRS. Nothing has been run on the test data. Find what is still wrong, or newly wrong, now.

## What to read, in this order

1. `lab/arc20/PREREG.md` — the registration draft as it would be frozen.
2. `lab/arc20/audit/AUDIT_REPORT.md` — the first audit (17 findings).
3. `lab/arc20/audit/REPAIRS.md` — what the author says was done about each finding.
4. `REPAIRS.diff` — every change to the code since the first audit (`before/` holds the audited files,
   `lab/arc20/` the repaired ones). `cases20.py` and `ceiling20.py` did not change.

Season 2024 is the development season, fully built in `lab/arc20/dev2024/` by the repaired code. Seasons 2025
and 2026 are the test and have NOT been built.

## The one hard rule

The author must stay blind to 2025 and 2026 values, and so must your report.
- You may read the raw source files under `<SCRATCH>/arc20/raw` (read only). They contain all years.
- You may build or print values of 2024 and 2023 only. Do not run the builder for 2025 or 2026 except in its
  counts-only mode (`<out dir>` given as `-`). Do not print, plot, summarise or report any value, mean, trend
  or error of 2025 or 2026, in your report or in any file you leave behind. Structure (column names, date
  ranges, row counts, subject counts) is fine for any year.

## Where to work

Only inside this folder: `<SCRATCH>/arc20check2`. Scripts and outputs under `check_work/`, your report in `CHECK_REPORT.md`
here. No network. Touch no other folder except reading the raw files. Run python as `python3 -s -B` (`-I` for
anything that reads raw files) with OPENBLAS_NUM_THREADS=1, with this folder as the working directory so that
`lab/...` paths resolve. 4 CPUs; numpy and pandas only; no installs.

## What to check, heaviest first

1. **Is each repair right, and does it do what REPAIRS.md and PREREG.md say?** Especially, in
   `lab/arc20/build20.py`: the zero-fill of the influenza file (only that file; only inside the span of the
   file; could it invent zeros for a state or a week that was truly unreported?); the logarithm for four
   panels (applied to both years before `prev` is shifted? what happens to a negative or missing value?); the
   rewritten `panel()` (order of the cuts; the 60 largest; `has_prev`; the floor at zero; the exceptions
   table for 2024 and 2025; the weather panel's hemisphere count); the 3-day floor for weather.
2. **Did a repair bring a new use of held-out values, or a new leak to readers?** The description for the
   weather panel now carries a count from the station list; the software description names December 2026;
   check nothing else in a reader folder changed in a way that tells a reader how the outcome went. Build the
   2024 reader folders into `check_work/` with `lab/arc20/cases20.py` and look at both arms.
3. **Do `rules20.py` and `analyse20.py` still apply the registered rules after their changes?** The fixed
   shape; LASTWIN's requirement and tie rule; a failed shape scored as persist; the one-subject share; reader
   folder matching; the two environment variables; the sign count for X17. Exercise them with made-up readers
   on the 2024 table if you need to (label any relabelled copy clearly as not being another year's data).
4. **Is the registration true to the repaired files?** Every figure of section 6 against
   `lab/arc20/dev2024/`; the panel table and the builder rules of section 4.2 against `build20.py`; the
   three exceptions; section 5 against `rules20.py`; section 10 against `season_run.sh` and
   `analyse20.py`; the sentences of REPAIRS.md against the outputs in `lab/arc20/audit/`.
5. **Does the repaired 2024 season rebuild byte for byte?** Re-run it into `check_work/s2024` with
   `bash lab/arc20/season_run.sh panels <raw dir> check_work/s2024 2024` then
   `bash lab/arc20/season_run.sh rules check_work/s2024 4`, and compare with `lab/arc20/dev2024/` (log
   files differ by their time stamps only).
6. **Anything in the repaired builder that would fail or silently change on 2025 or 2026** (structure and
   counts only for those years). The counts-only runs after the repairs are in
   `lab/arc20/audit/counts_2025_after_repairs.txt` and `counts_2026_after_repairs.txt`.

Keep it proportionate: about 15 minutes of work. Do not repeat the first audit's checks of things that did not
change.

## The report

For each finding: a number; a class (FAULT, LEAK, MISMATCH, RISK, NIT); file and line; what is wrong with the
evidence (a computed witness from 2024 or 2023 values or from structure where one can be computed); the
smallest repair. Begin with the count by class and the findings that matter most. Say plainly what you checked
and found right, and what you did not get to. Do not soften a fault and do not pad. When done, hand back the
path of the report and its first paragraph.
