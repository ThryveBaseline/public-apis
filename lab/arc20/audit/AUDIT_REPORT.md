# ARC-20 code audit before the freeze

**Count by class: FAULT 3, LEAK 0, MISMATCH 2, RISK 6, NIT 6.** The three that matter most: (1) the software
panel's subjects come from a popularity list fetched on 2026-12-24, after every season: in 2024 one package that
was new that year carries 95% of the panel's squared error and turns `persist` from -0.07 to +0.47, a second
newborn is in the 2025 panel, and for 2026 membership is itself a function of the held-out weeks; (2) two
sources write a zero as "no row", and the builder reads "no row" as "no value", so subjects are dropped because
of a held-out value: German states with a zero-case week in the influenza panel (2 of 16 dropped in 2024, 6 of
14 wrongly told to have no last-year values), and bike stations that close during the held-out weeks (4 of the
60 largest in one system, 2 in another), which contradicts the sentence "uses no held-out value" in section
4.2; (3) the two US hospital panels of 2024 contain a reporting break (the national COVID-19 total halves in
one week and rises 73% in another), which sits in the development table, becomes `prev` for 2025 and reaches
2026 through LASTWIN. Repairing (1) and (2) moves the 2024 table by about -0.03 on most of the simple rules
(FORWARDslow -0.07) and -0.06 on the ceilings; nothing found changes which shape FIXED is. The analysis script
applies the registered verdict rules as written. No reader file leaks.

Everything below is from 2024 and 2023 values, or from structure and counts. No value, mean, trend or error of
2025 or 2026 was printed into this report or left in `audit_work/`. (While probing structure I saw two
per-year row tallies that hint at levels in the later years: the number of zero rows in the RSV file and the
number of below-limit flags in the wastewater file. They are not reported, and `probe_text.py` now prints them
for 2024 and earlier only.)

The 2024 season re-run end to end (`audit_work/s2024`) is byte-identical to `lab/arc20/dev2024` in every panel
file, description, window file, `pool.json`, `rules.json` and `rules_out.txt`.

---

## Findings

### 1. FAULT. The software panel's subjects are chosen with knowledge of all three seasons

- Where: `lab/arc20/fetch/fetch_more.sh:6` (the first 60 names of `packagist_meta/popular.json`, fetched
  2026-12-24T10:12Z); `lab/arc20/build20.py:166-173` and `:240` (no rule on how old or how large a package is).
- What: "among the most downloaded" means "in December 2026". A package that grew into that list is in every
  earlier season's panel at whatever size it then had.
- Evidence (2024, 2023):
  - `symfony/polyfill-php84` (rank 58 of the list): mean daily downloads 713, 490, 736, 3838, 5696 in the five
    known weeks of 2024 and 14,541 in the last week; 0 in every week of 2023. It is `s052` in
    `dev2024/data/packagist__s2024.csv`, y from 0.31 to 6.34.
  - It carries 95% of NAIVE's squared error beyond the window (the next subject under 1%). The fleet's window
    spread is 0.1224 with it and 0.0273 without it.
  - Panel rebuilt keeping only packages that have last year's values (58 subjects), scored by the frozen code:
    NAIVE +0.47 -> -0.07, SEASONAL +0.47 -> +0.07, FIXED +0.48 -> -0.01, FORWARDslow +0.59 -> -0.64,
    BEST +1.87 -> +0.81.
  - `symfony/polyfill-php85` (rank 47 of the list) has 0 in every week of 2023 and 2024; only the zero-mean
    rule kept it out of 2024. The counts-only build for 2025 writes 60 packages of which 59 have last year's
    values, so a newborn is in the 2025 panel.
  - For 2026 the list is dated 18 days after the last held-out week.
- Smallest repair: keep a package only if its previous-year season is complete with a positive first-five-week
  mean (that is, it has `prev`). This uses nothing after the window and removes the newborns. It does not
  remove the survivorship of a December-2026 list; say that in section 9, or take the list from a snapshot
  dated before week 32 of each season if one can be had.

### 2. FAULT. Influenza panel: a zero-case week is read as a missing week

- Where: `lab/arc20/build20.py:91-98` (adapter), `:256` (complete-in-every-week rule), `:266` (`prev`).
- What: `IfSG_Influenzafaelle.tsv` holds no row for a week without cases. The builder treats the absent row as
  no value, drops the state, and, where the absent row is in the year before, declares that the state has no
  last-year values.
- Evidence:
  - 0 of the 5,287 all-age rows of the file have `Fallzahl` 0. The sister file for RSV does write zero rows
    (Bavaria 2023: `0/0.00`).
  - 2024: Saarland has rows in 16 of 18 season weeks; weeks 35 and 38 are absent between weeks of 1 to 3
    cases. Bremen lacks weeks 32-38, 42 and 44. Both are dropped (14 of 16 written). Weeks 38, 42 and 44 are
    held-out weeks: the subject is removed because of its held-out value.
  - 2023 has such a week in 8 states, so 6 of the 14 subjects of 2024 are written without `prev`. Both arms
    are told "8 of 14", and SEASONAL is `persist` for those six.
  - Rebuilt with an absent week as 0 (16 subjects, 16 with `prev`): SEASONAL +0.04 -> +0.35, NAIVE -0.14 ->
    -0.19, so SEASONAL minus NAIVE goes from +0.18 to +0.54.
  - Counts-only: 13 of 16 states are written for 2025 and 14 of 16 for 2026, so the same happens there.
- Smallest repair: in the influenza adapter give every state a 0.0 for each week 32-49 that has no row. The
  file's last week label is 2026-W51, so no season week is merely unreported.

### 3. FAULT (and the text is wrong). Bike panels: the 60 largest are taken among stations that survive the held-out weeks

- Where: `lab/arc20/build20.py:208` (a station-week exists only if it has a ride), `:256`, `:258-259`;
  `lab/arc20/PREREG.md:88-90` ("the 60 with the largest mean over the five known weeks are kept, which uses no
  held-out value").
- What: a week with no ride is a count of 0, but the builder reads it as missing and removes the station before
  the 60 are picked.
- Evidence (2024, among stations with a ride in each of the five known weeks):
  - baywheels: 4 of the 60 largest are not in the panel. Rank 2: 674, 747, 708, 695, 652 | 198, 0, 0, ...;
    rank 14: ... 494, 6, 0, 0, 0; rank 36: ... 371, 9, 0, ...; rank 38: ... 396, 122, 0, 0, 0, 0.
  - cabi: 2 of the 60. Rank 5: 853, 1004, 1011, 891, 962 | 1110, 916, 31, 0, ...; rank 53: one empty week (38).
  - bluebikes, divvy, citibike_jc: none in 2024.
  - Rebuilt with an empty week as 0: cabi NAIVE +1.49 -> +1.32, SEASONAL +1.39 -> +1.27, BEST +1.58 -> +1.38;
    baywheels SMOOTH's error 2.47 -> 3.39, NAIVE -0.13 -> -0.05.
- Smallest repair: for a station with a ride in each of the five known weeks, count an empty later week as 0,
  then take the 60 largest. Or leave the code and correct lines 88-90 to say that the 60 are taken among
  stations with a ride in every week of the season, which conditions on the held-out weeks.

**Findings 1 to 3 together, on the 2024 table (22 panels, frozen scoring code, `audit_work/alt2024`):**

| rule | as built | four panels repaired |
|---|---|---|
| NAIVE | +0.300 [+0.020, +0.560] | +0.270 [-0.019, +0.526] |
| SEASONAL | +0.150 [-0.200, +0.526] | +0.142 [-0.190, +0.497] |
| FIXED | +0.308 [+0.060, +0.533] | +0.276 [+0.020, +0.496] |
| WINSEAS | +0.356 [+0.059, +0.652] | +0.326 [+0.027, +0.614] |
| DAMPEDP | +0.285 [-0.006, +0.552] | +0.253 [-0.029, +0.511] |
| FORWARDslow | +0.202 [-0.001, +0.414] | +0.135 [-0.098, +0.341] |
| BEST | +0.500 [+0.254, +0.754] | +0.442 [+0.214, +0.638] |
| BESTALL | +0.615 [+0.341, +0.902] | +0.559 [+0.310, +0.793] |

`sat` 0.2 stays the best single shape, by under 0.001 over `logis` 0.1/0.1. Section 6 would need its figures
again after any of these repairs.

### 4. RISK. The two US hospital panels of 2024 hold a reporting break; it becomes `prev` for 2025

- Where: `lab/arc20/build20.py:67-80`, `:228-229`.
- Evidence (2024; the national row is the one the adapter leaves out, shown here as the total):
  - COVID-19, US: week 40 4,197; week 41 1,989; week 42 2,159; week 43 3,002; week 44 4,609; week 45 7,952.
    California: week 40 722, week 41 309.
  - Influenza, US: week 41 295; week 42 556; week 43 1,087; week 44 1,016; week 45 2,176.
  - Massachusetts, Minnesota and West Virginia are `NA` in 9, 6 and 5 of weeks 32-40 (36 `NA` rows in each
    file over 2024; no other season week of the four years is non-numeric), which is why 49 of 52 subjects
    are written.
  - A national total that halves in one week and rises 73% in another is not the disease. To my knowledge
    hospital reporting to the source system was voluntary from May to the end of October 2024; I could not
    check that here.
- What follows: (a) the whole resp-US cluster of the development season scores rules on the break; (b) for
  2025, `prev` on both panels is this course, so SEASONAL and the `seasonal` answer carry it and arm K is not
  told; (c) LASTWIN for 2025 reads these two rows of the 2024 table, and LASTWIN for 2026 reads a 2025 table
  whose SEASONAL was built on (b); (d) V3 uses 2024 and 2025.
- A second, smaller case of the same kind: the RSV file begins at 2023-W31, so the 2023 course used as `prev`
  for 2024 is the first 18 weeks that notification existed (Bavaria, weeks 32-43: 2023 `0 0 1 3 1 0 0 2 0 1 5
  3`, 2024 `6 5 3 2 1 4 5 5 5 4 17 12`). Section 2 quotes this panel's -0.94. Development season only.
- Smallest repair: none restores the data. Say both in section 9; for 2025 either blank `prev` on flusight and
  covidhub (SEASONAL falls back to `persist`) or report resp-US apart; do not read LASTWIN on those two panels.

### 5. RISK. In several panels one subject is most of the score

- Where: `lab/arc20/build20.py:228-238` (unit `raw`) with the harness's pooled error
  (`lab/arc17/real17.py:91-94`, `lab/arc20/ceiling20.py:19`).
- Evidence: share of NAIVE's squared error beyond the window carried by one subject, 2024: respicast_ari 90%
  (Cyprus, weekly values 8,100 to 20,200 beside France's 65 to 292), respicast_cov 76% (Italy), fx 65%
  (Venezuela, in a ratio panel), respicast_ili 57% (Greece), covidhub 55% (California), flusight 45%.
  The three resp-EU panels are one cluster of nine.
- Smallest repair: none to the scoring if it is declared. Print the largest one-subject share for each panel
  in `rules_out.txt` and name the limit in section 9. Building resp-EU and covidhub as ratios would be a design
  change.

### 6. RISK. Weather panel: one short week removes two thirds of 2024's stations; 2026 has one southern station

- Where: `lab/arc20/build20.py:191` (`reduce(out, mean, 5)`), `:241` ("both hemispheres").
- Evidence:
  - 2024: 57 of the 80 stations have at least 17 good weeks; 38 fail in week 47 only, each with exactly 3 days
    in that week. The panel is 19 stations (15 northern, 4 southern). It is the panel on which SEASONAL has its
    largest gain (+0.85 against -0.24).
  - Structure: 34 of the 80 station files have no temperature element after August 2025.
  - Counts-only: 27 stations for 2025 (17 with `prev`), 14 for 2026 (13 with `prev`). By the station list,
    the 14 of 2026 are 13 northern and 1 southern, under a description that says "(both hemispheres)".
- Smallest repair: a floor of 3 days, as for fx and jobs, would keep week 47 of 2024 (I did not rebuild this);
  for the description, give the count of each hemisphere or drop the bracket.

### 7. RISK. LASTWIN disappears without a word if the earlier season's table is not passed

- Where: `lab/arc20/season_run.sh:15,18`; `lab/arc20/rules20.py:66,85`; `lab/arc20/analyse20.py:68,77,115`.
- Evidence (by reading, and from the 2024 output): `bash season_run.sh rules <dir> 4` with no fourth argument
  writes a `rules.json` without LASTWIN; `analyse20.py` then prints "of NAIVE, SEASONAL, FIXED, WINSEAS,
  DAMPEDP, FORWARDslow", picks the top rule among six and counts "above k of the 6 rules". That is exactly
  what the 2024 folder prints, where LASTWIN is absent by design; nothing tells the two cases apart. V2 and
  X14, X15 are registered on seven.
- Smallest repair: in `rules20.py`, stop with an error when `pool["season"]` is after 2024 and no earlier table
  is given; the same check in `analyse20.py`.

### 8. RISK. A shape whose fit fails is scored as an answer "not in the menu"

- Where: `lab/arc20/rules20.py:59` (`if "rmse" in l`), `:63`, `:68`; `lab/arc20/analyse20.py:56`;
  `lab/arc20/ceiling20.py:26-27`.
- Evidence (by reading; in 2024 all 22 panels have all 37 answers): a shape that raises in `ceiling20.py` is
  left out of `laws`; a reader who gave it is scored as `persist` and counted as outside the menu. If the shape
  is `sat` 0.2, line 63 raises IndexError. An error that is not a number passes line 59 and turns every mean
  into nan (`max(nan, 0.001)` is nan).
- Smallest repair: after line 68, stop unless `opts` has 37 finite entries.

### 9. RISK. `seasonal` forecasts negative counts

- Where: `lab/arc20/build20.py:272` (shift for own-unit outcomes).
- Evidence (2024): negative `prev` beyond the window in 70 of 637 values for flusight, 98 of 637 for covidhub,
  13 of 91 for respicast_cov. Flooring at 0 moves covidhub's SEASONAL from -0.65 to -0.29 (the others by under
  0.01). The menu says "shifted" and does not say that a forecast can fall below zero.
- Smallest repair: floor `prev` at 0 for the non-negative own-unit panels (no held-out value is used), or say
  it in `MENU20.md` and section 9.

### 10. MISMATCH. Three things the registration promises have no code

- Where: `lab/arc20/PREREG.md:244` (X17), `:303-304` (answers set aside, panel reported apart), `:305-306`
  (an arm "with and without" a reader whose closing line is `outside: yes`); `lab/arc20/analyse20.py`.
- Evidence: `analyse20.py` prints no count of panels on which SEASONAL minus NAIVE keeps its sign between two
  seasons, and has no way to leave out a reader or a panel. All three would be done by hand after results are
  on screen.
- Smallest repair: add the sign count to the cross-season part; add an argument that excludes named readers
  and panels, or say in section 10 that it is done by moving folders before step 5.

### 11. MISMATCH. Descriptions that do not fit the numbers (arm K is told these)

- (a) `PREREG.md:104-105`, `build20.py:235-236`: "a European country or region". With `data_source ==
  "ERVISS"` every subject is a country; the regions (GB-ENG and others) are FluID rows and are excluded.
- (b) flusight, covidhub: every date in both files is a Saturday that ends a Sunday-to-Saturday week.
  `describe20.py:10-12` tells arm K "week 0 is the week beginning 5 August 2024" (a Monday); that week began
  on Sunday 4 August. One day.
- (c) jobs_state, jobs_sector (`build20.py:247-248`): the country files carry `_SA` and `_NSA` columns and the
  adapter takes NSA and says so. The state and sector files carry one index, which I believe is the seasonally
  adjusted one (not checkable here). If so, the description withholds from arm K the fact that decides
  `persist` against `seasonal` on two panels.
- (d) packagist: "among the most downloaded" is as of December 2026 (finding 1). ghcn: "both hemispheres"
  (finding 6). "US state or territory" includes the District of Columbia.
- Smallest repair: reword (a), (d); add "seasonally adjusted" to (c) after checking the source's notes; (b)
  can stand if section 9 says weeks of the two US panels run Sunday to Saturday.

### 12. NIT. Reader folders and answer files are read loosely

`analyse20.py:47`: any folder under `readers/` whose name begins with K or N counts, so a replaced reader left
in place is averaged in. `:49`: a byte-order mark or a blank in the header line makes every answer of that
reader "not in the menu" and scored as `persist`, visible only in the count. Repair: match `^[KN]\d+$`; open
with `utf-8-sig` and strip the header names.

### 13. NIT. `season_run.sh` runs on after a failed step and reuses old outputs

`season_run.sh:11-18` records each exit code and continues. `ceiling20.py:37` and `forward19.py:82` skip a
panel whose output file exists, so a stale file survives a builder repair unless it is deleted. The worker
count is positional before the earlier season's table.

### 14. NIT. Wastewater panel ignores two flags, and the "weekly mean" is often one sample

`build20.py:111-118` ignores `unter_bg` and `laborwechsel`. In 2024, 2,440 of the 15,736 measured SARS-CoV-2
rows are flagged under the limit of quantification. Structure: a site-week has two samples in 87% of 2024's
season site-weeks and one sample in about half of 2026's.

### 15. NIT. Section 6 interval widths

`PREREG.md:190-191` says "about +/-0.16 to +/-0.18" for FORWARDslow minus NAIVE and BEST minus FORWARDslow.
Their half-widths are 0.179 and 0.182.

### 16. NIT. Small gaps in the checks of `rules20.py`

SEASONAL has no cross-check line (my recomputation agrees on four panels). The "with values from the year
before" count shown to readers is the builder's, not the harness's; they agree in 2024 because no subject is
constant. LASTWIN's "NAIVE for a panel the earlier season lacks" (`rules20.py:67`) is not in section 5; it is
moot because every 2026 panel exists in 2025.

### 17. NIT. respicast_cov sits on the threshold in 2025

Counts-only: 8 subjects, 6 with `prev`. `ceiling20.py` does not enforce the harness's minimum of 8 if one of
them turns out constant.

---

## Checked and found right

- **Adapters against raw columns, all 22.** Quantity, unit, weekly sum or mean, and excluded rows are as the
  panel table says, apart from findings 1 to 3 and 11. In particular: `weekly_rate` is count per 100,000;
  the RKI seven-day figure on a Sunday is the Monday-to-Sunday sum (749 = 5+228+153+151+120+88+4) per 100,000;
  blood `daily` is the total (sum of four blood groups) and a week needs 7 days; all 22 fx series are currency
  per US dollar; national and all-Germany rows, age groups other than all ages, "new postings" and non-ERVISS
  rows are excluded.
- **No double counting.** No duplicate (subject, week) key in any text source in any year. No ride id occurs in
  two month files within weeks 32-47 of 2024 in any of the five systems. `bluebikes/202609` exists once, as a
  bare csv. `__MACOSX` members are skipped.
- **ISO weeks.** All week labels are `YYYY-Www`. Respicast `truth_date` is the Sunday of the labelled week.
  Packagist labels are the Mondays of weeks 32-49. Month files hold a few rides that started in the month
  before; they are placed by their start date, and weeks 32-47 lie inside August to November in all four years.
- **An independent recount** of citibike_jc 2024 with pandas equals the builder's file to 0.0.
- **`prev`.** Same ISO week of the year before, never the same year; shifted or rescaled by the five known
  weeks alone. Checked by hand on one subject (rki_are, Bavaria, shift 144.0) and in every dev file: the
  five-week mean of `prev` equals that of y to 1e-12, ratio panels have a five-week mean of 1, and `prev` is
  all or nothing for a subject.
- **Ratio to the five-week mean** uses the known weeks only. The 60 largest are ranked by the known weeks
  (but see finding 3 for the set they are ranked in).
- **`rules20.py`.** NAIVE, SEASONAL (with fallback), WINSEAS (five known weeks and `prev` only, strict
  comparison, over subjects with `prev`), LASTWIN, FIXED, BESTALL, the `persist` and `seasonal` lookups and the
  four check lines do what section 5 says.
- **`analyse20.py`**, exercised with made-up readers on the 2024 table and two relabelled copies of it:
  the lookup (`2` -> 002, `SAT `/`0.20` -> sat/0.2, `pow`/`2.0`, `exp`/`1.0`, `logis` m/s), an unknown or
  missing answer scored as `persist` and counted, the mean over readers (all-seasonal with all-persist gives
  +0.225 = (0.150 + 0.300)/2), cluster resampling (4,000, seed 20) and panel resampling (2,000, seed 19), V1,
  V2 with the season's top rule, discrimination, common panels (21 of 22), the contrast, pooled, V3.
- **Reader folders** built for 2024 into `audit_work/readers2024`: arm N files hold no description, date or
  name (eight line templates, all numbers); in both arms all 2,410 number pairs have an input of 4 or less, and
  no subject row shows a held-out value or a value of the year before;
  `windows/index.json`, which names the datasets, is not copied; the two readers of an arm get identical
  folders; the description says nothing of how the outcome went.
- **Section 6** figures, row by row, against `dev2024/rules_out.txt` and `rules.json`: all match (9 and 10
  panels beyond 0.10, WINSEAS's four panels, +0.26, the made-up reader's +0.380 if "influenza-type" means
  flusight, rki_flu, rki_are and the two respicast syndromic panels), apart from finding 15.
- **Panel table** against `PANELS`, season lengths (13, 11, 7 held-out weeks), 22 panels for 2025 and 21 for
  2026 with respicast_cov at 4 (counts-only runs, in `audit_work/counts_2025.txt` and `counts_2026.txt`).
- **`FETCH.tsv`**: identical to the copy in the raw folder; all 427 fetched files match their logged size and
  SHA-256; times run from 10:12:01 to 10:28:16 UTC. The three bucket listings and `ghcn_meta/picked.json` are
  in the raw folder but not in the log.
- **File formats across years**: every bike file of 2023 to 2026 has 13 columns with `started_at` and
  `start_station_name`, and timestamps that begin `YYYY-MM-DD`; one header for all years in every text source;
  no adapter fails on 2025 or 2026 (the counts-only runs complete).

## Not checked

- The frozen modules of ARC-17 and ARC-18 (`fleet17.py`, `fleet18.py`, the smoother) and the inside of
  `forward19.py`: read, not tested. DAMPEDP and FORWARDslow are taken as given.
- Section 2 (the pilot's figures) and section 8 (what the author had seen): the files they cite are not in
  this folder.
- Any value of 2025 or 2026, by the rule. So: whether the last weeks of 2026 are complete or provisional in
  value (the blood file ends on 2026-10-28, two months before the fetch, with all 12 weeks at 7 days for 13
  states; the job files end on 2026-12-04, so week 49 of 2026 is a mean of 5 days), and whether findings 1 to
  3 are large or small on the test seasons.
- Whether the state and sector job indices are seasonally adjusted (finding 11c), and the cause of the 2024
  break in the US hospital files (finding 4): both need the sources' notes.
- The weather panel rebuilt with a 3-day floor (finding 6).
- How a real reader behaves, and whether its confinement holds.

## Files left in `audit_work/`

Scripts: `probe_headers.py`, `probe_text.py`, `probe_pkg_ghcn.py`, `probe_bikes.py`, `check_dev.py`,
`check_packagist.py`, `check_sec6.py`, `check_misc.py`, `check_prev_clip.py`, `recount_citibike.py`,
`alt_build.py` (refuses any year but 2024), `make_fake_readers.py`, `make_fake_seasons.py`.
Outputs: `s2024/` (the re-run), `alt2024/` (four panels repaired, 2024), `readers2024/`, `an/` (made-up
readers; the folders `sB` and `sC` are the 2024 table relabelled 9002 and 9003, not 2025 or 2026 data),
`probe_bikes_*.out`, `counts_2025.txt`, `counts_2026.txt` (subject counts only).
