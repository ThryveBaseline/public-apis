# ARC-20: second check, of the repairs, before the freeze

**Count by class: FAULT 1, LEAK 1, MISMATCH 2, RISK 4, NIT 2.** The repairs themselves are right: the
zero-fill, the logarithm, the rewritten `panel()`, the 3-day floor and the hemisphere count do what
`REPAIRS.md` and `PREREG.md` say, an independent rebuild of five repaired panels agrees to 2e-14, every figure
of section 6 matches, and the 2024 season rebuilds identically in every file that carries a result. Three
things still matter. (1) FAULT: where no subject has `prev` (flusight and covidhub in 2025, by the new NOPREV
rule), SEASONAL is not bit-equal to NAIVE, because the two come from different code; LASTWIN's "NAIVE on a
tie" and the new X17 sign count are then decided by rounding at 1e-16. On the 2024 files this happens on 9 of
20 panels, and in an end-to-end run on a labelled copy LASTWIN takes SEASONAL where the registered rule gives
NAIVE (-0.055 instead of -0.175 on that panel). (2) RISK, the unrepaired half of audit finding 1: the package
that was new in 2024 is removed from 2024 but is in the 2025 software panel with its 2024 take-off as `prev`
(0.21 rising to 6.34 times its five-week mean, where no other package's 2024 course passes 1.19), and the
counts show the second such package is in 2026 with `prev`; the software cluster is that one panel. (3) LEAK,
brought by a repair: arm K is now told the software list is "as listed in December 2026", which is after every
held-out week, so the description tells one arm that every subject survived to the end; in 2024, 58 of 58
packages end above their last known week, and `persist` scores -0.07 there where `line` scores +0.18. Nothing
else in a reader folder tells how an outcome went, and no repair uses a held-out value in a way that section
4.2 does not declare.

No value, mean, trend or error of 2025 or 2026 was built, printed or left in `check_work/`. For those years
this report holds subject counts, row counts, label ranges and weekdays only. Three figures below describe the
2025 season's `prev` for one package: they are 2024 values rescaled by 2024 values. Folders named
`s9025...`, `s9026...` are relabelled copies of the 2024 season, not data of another year.

---

## Findings

### 1. FAULT. A tie between NAIVE and SEASONAL is decided by rounding, so LASTWIN's tie rule and X17 are not what is registered

- Where: `lab/arc20/rules20.py:74` (`adv["SEASONAL"] = L(srm)`, recomputed from the panel file, while
  `adv["NAIVE"]` is the forward tool's), `:77` (`max(LASTSET, ...)`), `lab/arc20/analyse20.py:144-145`
  (`sg(...) > 0`); `PREREG.md:200-202` ("NAIVE on a tie"), `:292` (X17), `:350-351` ("`seasonal` equals
  `persist` there in 2025 and LASTWIN for 2026 learns nothing about `seasonal` from them").
- What: the repairs made a design case of "a whole panel without `prev`" (flusight and covidhub in 2025;
  rki_rsv in 2024). There SEASONAL is NAIVE as `rules20.seasonal` recomputes it, and that differs from the
  forward tool's NAIVE in the last bits (the script's own check line reports up to 8.88e-16).
- Evidence (`check_work/c05_tie_noise.out`, `c11_tie_end_to_end.out`):
  - 2024 files: on 9 of 20 panels the recomputed NAIVE gives an advantage that is not bit-equal to the forward
    tool's (differences -2.5e-16 to +2.8e-16). On 5 of 20 (respicast_ili, fx, my_blood, jobs_state,
    jobs_sector) the recomputed one is the larger, so `max(("NAIVE", "SEASONAL"))` returns SEASONAL and
    `diff > 0` is True. rki_rsv, the one real case in the 2024 table, happens to be bit-equal (0.0), which is
    why the 2024 output does not show it.
  - End to end, copy 9025 = 2024 with fx's `prev` column blanked (as NOPREV will blank the two US panels):
    NAIVE -0.17510598519444207, SEASONAL -0.1751059851944418, FIXED -0.294. Copy 9026 (2024 unchanged) given
    that table: LASTWIN took SEASONAL on fx and scores -0.055; "NAIVE on a tie" gives -0.175.
    `analyse20.py` counts fx as "same sign" (20 of 20) on a difference of +2.8e-16.
  - In 2026 both US panels have `prev` for 52 of 52 subjects (counts file), so what LASTWIN takes there
    matters. LASTWIN is one of the seven rivals of V2 and decides X14, X15 and X22.
  - X17 has a second defect that does not need rounding: where the 2025 difference is exactly zero the code
    evaluates `(0 > 0) == (d2026 > 0)`, so the panel counts as "same sign" exactly when 2026's difference is
    not positive. The registration does not say how a zero counts. Two of the 21 panels in both seasons are
    such panels, against a threshold of 14.
- Smallest repair: `rules20.py`, after line 74: `if nprev == 0: adv["SEASONAL"] = adv["NAIVE"]` (line 78
  then gives the `seasonal` answer the same value). `analyse20.py:145`: count a panel only if both differences
  are larger than `TIE` in size and print how many were not counted; say in X17 how a zero counts.

### 2. RISK. Software panel: a package new in one season carries its take-off into the next season as `prev`

- Where: `lab/arc20/build20.py:290-292` (`has_prev`), `:296-297` (the NEEDPREV cut);
  `audit/REPAIRS.md:29-34` ("removes" the newborns); `PREREG.md:127-129`.
- What: the cut asks only for a positive five-week mean in the year before. It removes a package from the
  season in which it was new. One season later the same package passes, and its `prev` is its first year.
- Evidence (`check_work/c07_more.out` part b, `c09_php84.out`; 2024 and 2023 values, and counts):
  - `symfony/polyfill-php84`: 2023 season all zero, so it is out of 2024. Its 2024 five-week mean is 2,295,
    so `has_prev` is true for season 2025, and the 2025 counts-only run writes 59 of 60 packages, all 59 with
    `prev` (the one dropped is the package whose 2024 season is all zero).
  - Its `prev` in 2025 is fixed by 2024 values: 0.31, 0.21, 0.32, 1.67, 2.48 in the window, then 2.65 rising
    to 6.34 in the last week. The largest value any other package's 2024 course reaches is 1.19.
  - Scale: the whole 2024 panel's SEASONAL squared error beyond the window is 2.46 (58 packages). HYPOTHETICAL,
    not a 2025 value: if that package merely held its five-week level, its own SEASONAL squared error would be
    153, 62 times that. Inside the window its `prev` misses a level line by 4.20 against 0.26 for the whole
    2024 panel, so WINSEAS's choice on the panel would also be this one subject's.
  - `symfony/polyfill-php85` has no download in season 2024; the 2026 counts-only run writes 60 of 60 with
    `prev`, so it is in 2026 with a `prev` taken from its first year.
  - The software cluster is this one panel, one of nine resampling units. It feeds SEASONAL, the `seasonal`
    answer, WINSEAS, LASTWIN for 2026 and V3. The share `rules20.py` prints is of NAIVE's error only
    (finding 5), so the output would not show it.
- Smallest repair: one list for all seasons: keep a package only if its 2023 season has a positive five-week
  mean (58 packages in each season; uses 2023 values only). Or blank `prev` for a package whose season two
  years before is all zero, where that file exists. Either is decided without a 2025 or 2026 value.

### 3. LEAK (small, one panel that is a whole cluster). Arm K is told the software list was drawn after the outcome

- Where: `lab/arc20/build20.py:252` -> `describe20.py:15` -> the arm K case file, line 1
  (`check_work/readers2024/K1/cases/011.txt`): "an open-source software package (one of the 60 most downloaded
  of one language's package registry, as listed in December 2026)". Arm N has no such line.
- What: the date was added to repair audit finding 11(d). December 2026 lies after the last held-out week of
  all three seasons, so the sentence tells arm K that every subject it sees is still among the 60 most
  downloaded after the weeks it is asked to predict. That is a fact about how the outcome went, not about
  what the quantity is, and it enters V1 on one side only.
- Evidence (`check_work/c10_misc.out`, 2024): 58 of 58 packages are above their last known week in the last
  week (mean ratio 1.115); `persist` scores -0.07, `line` +0.18, the best shape +0.81; 15 of 35 shapes beat
  `persist`. A reader who takes "survivors of a later list" as "rising" is right for a reason arm N cannot
  have.
- Smallest repair: give the reader "a widely used open-source software package of one language's package
  registry" and keep the date of the list in `PREREG.md` sections 4.2 and 9. Or keep the wording, name it in
  section 9, and register that V1 is also printed without this panel (`ARC20_DROP_PANELS`).

### 4. RISK. The two environment variables fail without a word on a mistyped or spaced entry

- Where: `lab/arc20/analyse20.py:20-21` (parsing), `:51`, `:75`, `:79-80` (the "LEFT OUT" line);
  `PREREG.md:385-391`.
- Evidence (`check_work/c06_exercise.out` part E; made-up readers K1, K2, N1 on the 2024 table):
  - `ARC20_DROP_READERS="2024:K9"` (no such reader): prints "LEFT OUT ON REQUEST: ... readers K9", arm K still
    has 2 readers. The line reports the request, not what was removed.
  - `"2024:K1, 2024:K2"` (a blank after the comma): only K1 is removed; the line says "readers K1".
  - `ARC20_DROP_PANELS="2024:fx, 2024:ghcn"`: only fx is removed. `"2024:fxx"` and `"fx"`: nothing removed,
    no line, exit 0. (`ARC20_DROP_READERS="K2"` stops with a ValueError, which is at least loud.)
- Smallest repair: strip each entry; stop if an entry has no year, or names a reader or panel that the season
  does not have; print the names actually removed.

### 5. RISK. The printed one-subject share covers NAIVE's error only

- Where: `lab/arc20/rules20.py:47,53,110`; `PREREG.md:186-187`, `:348`.
- Evidence (`check_work/c07_more.out` part a, 2024): the largest part of SEASONAL's squared error that one
  subject carries is 0.59 in jobs_state (NAIVE's: 0.07), 0.47 in packagist (0.05), 0.33 in rki_flu (0.17),
  0.39 in jobs_country, 0.33 in respicast_cov, 0.31 in fx. The NAIVE column of my recomputation equals the
  printed line in all 20 panels. Section 9's "the share is printed for every season" covers one of the two
  mechanisms the test is about.
- Smallest repair: collect `es` per subject as `per` is collected and print both shares.

### 6. RISK. Any table is accepted as "the season one year earlier"

- Where: `lab/arc20/rules20.py:59-61`; `lab/arc20/season_run.sh:21-27`.
- Evidence (`check_work/c06_exercise.out` part B): `rules20.py` on a copy labelled 9027 with the 2024 table as
  its earlier season: exit 0, no warning. `rules.json` rows carry no season, so nothing can check it. Step 4
  passes the path by hand twice; 2024's table given for 2026 would produce a LASTWIN two seasons back. The
  path is recorded in `rules_log.txt`. By reading, not run: when the path is forgotten for a season after
  2024, `season_run.sh` learns it only after the ceiling and forward steps, and then refuses a second run
  until both folders are deleted by hand.
- Smallest repair: in `season()`, read the `pool.json` beside the given table and stop unless its season is
  this season minus one; test `$LAST` in `season_run.sh` before the first step.

### 7. MISMATCH. The registered software rule is not the rule that does the removing

- Where: `PREREG.md:127-129` ("kept only if it also has values in the same weeks of the year before"),
  `:132-135` (`prev`); `lab/arc20/build20.py:292`, `:297` and the note text "without values in the same weeks
  of the year before".
- Evidence (`check_work/c07_more.out` part b; `audit/verify_audit_out.txt` line 1): the package removed from
  2024 has a value in all 18 season weeks of 2023; every one is 0. By the registered sentence it stays. What
  removes it is the second half of `has_prev`: a positive five-week mean in the year before. `REPAIRS.md:31-32`
  states that condition; the registration and the build report do not, and the `prev` bullet does not say
  that in a ratio panel `prev` needs it.
- Smallest repair: one clause in both bullets of section 4.2, and the same words in the note.

### 8. MISMATCH. A failed fit of the shape `line` stops the script instead of scoring as `persist`

- Where: `lab/arc20/rules20.py:83`; `PREREG.md:181`.
- Evidence (`check_work/c06_exercise.out` part B): with `line` made an error entry on one panel of a labelled
  copy, `rules20.py` exits 1 with `IndexError: list index out of range` (the `line_diff` check). For the other
  shapes the rule holds: FIXED as an error entry and `sat` 0.2 with a NaN error both score as NAIVE, are
  listed, and leave 37 answers; a reader naming them is counted under "a shape the tool could not fit" and
  not under "not in the menu".
- Smallest repair: take `line_diff` only when `line` is among the fitted shapes.

### 9. NIT. "Byte for byte" does not hold for the ceiling and forward files

- Where: `lab/arc20/ceiling20.py:28`, `lab/arc19/pilot/posthoc2/forward19.py:74` (the field `sec`, seconds
  taken).
- Evidence (`check_work/c03_rebuild_cmp.out`): of 107 files, 66 are identical, among them every panel file,
  description, window file, `pool.json`, `build_report.txt`, `rules.json` and `rules_out.txt`. 39 of the 40
  ceiling and forward files differ, in `sec` and in nothing else. The two logs differ in time stamps and in
  the order and seconds of the per-panel lines.
- Smallest repair: none needed for the results. If `FREEZE.sha256` lists `dev2024/ceiling` and `forward`, say
  that those hashes cannot be reproduced, or leave the field out of the hash.

### 10. NIT. The floor at zero also acts inside the window

- Where: `lab/arc20/build20.py:309-310`; `lab/arc20/MENU20.md:17` ("so that its mean over the five known
  weeks equals this year's").
- Evidence: `audit/verify_repairs_out.txt` ("rki_flu ... five-week mean of prev differs in 1"); my rebuild
  floors 13 `prev` values of rki_flu in 2024. For that subject the sentence is not exact, and WINSEAS compares
  the floored course. The menu's next sentence does name the floor.
- Smallest repair: none, or "before the floor" in the menu.

---

## Checked and found right

- **Zero-fill** (`build20.py:91-106`). Only the influenza adapter passes the flag; the RSV file writes its own
  zero rows (81 in season 2024, none absent). In 2023 and 2024 the national count equals the sum of the state
  rows in all 18 season weeks, so an absent state row is a zero: 31 absent state-weeks in 8 states in 2023,
  11 in 2 states in 2024, none with a row in another age group. All years: 16 states in every year, labels
  2020-W01 to 2026-W51 without a gap, no non-numeric cell, no duplicate key. So the fill cannot turn an
  unreadable cell or a missing state into a zero in this file.
- **Logarithm** (`build20.py:279-280`). Applied to both years before `win`, `prev` and the shift. A negative
  value would be dropped without a note, and the subject with it; the four sources hold none in any year, and
  36 non-numeric cells, all in covidhub 2024, which is left out.
- **`panel()`**. Order: complete in every week, positive five-week mean (ratio panels), outcome never changes,
  NEEDPREV, the 60 largest by the known weeks with names breaking ties, then numbering by name. `has_prev`
  is used for the cut, the count and the column alike. The floor acts on the nine respiratory panels only.
  LEFTOUT and NOPREV equal the registration's table. The cut for an unchanging subject looks at every week,
  held-out ones included, and now comes before the 60 largest and the count to 8; section 4.2 says so, and by
  the build notes it cuts no subject in any of the three seasons.
- **Independent rebuild** from the raw files with separate pandas code (`check_work/c04_indep.out`): rki_flu,
  the three respicast panels and ghcn agree with `dev2024/data` in subjects, in who has `prev`, in y (largest
  difference 3.6e-15) and in `prev` (1.2e-14). ghcn has 58 stations with the 3-day floor, 44 northern and 14
  southern by the station list, as the description says.
- **Reader folders for 2024** (`check_work/readers2024`): the two readers of an arm get identical folders.
  Arm N's 20 case files are eight line templates of numbers, with no date, name or description. Arm K adds
  one line a case. The hemisphere count is a count of members and says nothing of values. The other changed
  wordings (European country, seasonally adjusted, District of Columbia, one or two samples, the floor in the
  menu, Sunday dates) say what the quantity is. Both US files date every row on a Saturday in every year.
- **`rules20.py` and `analyse20.py`** on made-up readers (`check_work/c06_exercise.out`): FIXED is `logis`
  0.1/0.1; the script stops for a season after 2024 without the earlier table, and so does the analysis when
  LASTWIN is missing; LASTWIN equals the best of three in the table given, on all 20 panels; folders `K2_old`,
  `Kx`, `N1.bak`, `k3` are ignored; a file with a byte-order mark, blanks and capitals in the header and CRLF
  reads correctly; a correctly written variable removes the reader or panel and says so; the sign line prints.
  Run through `analyse20.py`, the made-up reader of section 6 gives +0.371, +0.178 [+0.066, +0.325] above
  NAIVE and +0.140 [+0.038, +0.282] above WINSEAS.
- **Section 6 and the rest of the registration** against `dev2024/`: all ten table rows; 10 and 8 panels
  beyond 0.10; WINSEAS's three panels; 0.97 and 0.54; +0.038 [-0.031, +0.165]; the four shares; +0.288
  [+0.174, +0.458]; the half-widths 0.10 and 0.21; FIXED ahead of the next two by 0.0072 and 0.0107. The
  panel table, the units, the three exceptions, 20 panels in 8 clusters, 58, 28 and 26 stations, 9 to 14
  subjects, the dates of week 32 and week 49 of 2026, 14 readers. `REPAIRS.md`'s table and its sentences
  against the files in `audit/`.
- **`season_run.sh`** (`check_work/c08_season_run.out`): refuses a folder that holds outputs, at both stages;
  stops at a failed first step and refuses the next run until the remains are deleted.
- **Counts-only runs after the repairs**, re-run for 2025 and 2026: identical to the two files in `audit/`
  (22 panels, `respicast_cov` at 8; 21 panels, `respicast_cov` at 4). No adapter fails on either year.

## Not got to

- The five bike panels: no independent recount after the repairs. The cut before the 60 largest was checked by
  reading and by the identical rebuild only.
- The adapters the repairs did not touch, `windows.py`, `forward19.py` and the frozen ARC-17 and ARC-18
  modules.
- The hemisphere split that arm K will be told for 2025 and 2026.
- `season_run.sh rules` end to end for a season after 2024 (finding 6's second half is by reading).
- Sections 2, 3 and 8 of the registration: the files they cite are not in this folder. `FREEZE.sha256` does
  not exist yet.
- Whether findings 1 to 3 are large or small on the test seasons: that needs 2025 and 2026 values.

## Files in `check_work/`

Scripts `c01` to `c11` with their `.out` files; `s2024/` (the rebuild) with `rebuild_panels.out` and
`rebuild_rules.out`; `readers2024/` (both arms, 2 readers each); `ex/` and `tie/` (made-up readers, and copies
of the 2024 season relabelled 9025 and 9026); `counts_2025_recheck.txt` and `counts_2026_recheck.txt` (subject
counts only).
