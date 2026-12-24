# ARC-20: what was done about each finding of the code audit and of the second check

Written 2026-12-24 12:22 UTC, before the freeze. The audit (`AUDIT_REPORT.md`, by a fresh assistant instance
working from `NOTES_FOR_AUDITOR.md` on a copy of the code and of the registration draft,
`PREREG_DRAFT_AS_AUDITED.md`) found 3 faults, 2 mismatches, 6 risks and 6 small points. I checked the main
findings myself on 2024 and 2023 values and on file structure (`verify_audit.py`, `verify_audit_out.txt`)
before changing anything, and checked the repaired builder afterwards (`verify_repairs.py`,
`verify_repairs_out.txt`). Neither the audit nor these checks built or printed a value of 2025 or 2026; the
counts files hold subject counts only.

## The 2024 table before and after

| rule | as audited (22 panels) | the audit's own repair of four panels | frozen (20 panels) |
|---|---|---|---|
| NAIVE | +0.300 | +0.270 | +0.193 |
| SEASONAL | +0.150 | +0.142 | +0.220 |
| FIXED | +0.308 (`sat` 0.2) | +0.276 | +0.216 (`logis` 0.1/0.1) |
| WINSEAS | +0.356 | +0.326 | +0.231 |
| FORWARDslow | +0.202 | +0.135 | +0.162 |
| BEST | +0.500 | +0.442 | +0.411 |
| BESTALL | +0.615 | +0.559 | +0.519 |

The first column is `dev2024_rules_out_as_audited.txt`; the last is `../dev2024/rules_out.txt`, where the
rules added later (ROLL) also stand. The frozen table differs from the audit's repair because I went further
than its smallest repairs on findings 4, 5 and 6 (below).

## Finding by finding

1. **Software panel drawn from a December 2026 list (fault).** Confirmed: two packages have no download in any
season week of 2023, and one of them is in the 2024 panel with 713 to 5,696 daily downloads in the known weeks
and 14,541 in the last. Repaired as proposed: a package is kept only if it has values in the same weeks of the
year before with a positive five-week mean. The panel's largest one-subject share falls from 0.95 to 0.05. The
survivorship of the list itself is not repaired and is a stated limit. The description given to arm K was
changed to say the list is of December 2026; the second check found both this repair and that sentence wanting
(findings 2 and 3 of the second part).
2. **Influenza panel reads a week without cases as missing (fault).** Confirmed: none of the file's all-age
state rows has a count of 0, and in 2024 two states have season weeks without a row (8 states in 2023).
Repaired as proposed: inside the span of the file, no row is a zero. 16 states with 16 `prev` in 2024, 11
subject-weeks at zero.
3. **Bike panels keep only stations with a ride in every week (fault, and a false sentence).** The sentence
"uses no held-out value" was false and is gone. I did not take the first proposed repair (count an empty week
as zero): a station name that stops having rides may have closed, moved or been renamed, and a renamed station
would be scored as a fall to zero that did not happen. The panels stay "stations in use in every week of the
season", the registration now says so and names the conditioning as a limit.
4. **US hospital panels of 2024 hold a reporting break (risk).** Confirmed in the national rows (COVID-19:
4,197, 1,989, 2,159, 3,002, 4,609, 7,952 in weeks 40 to 45). I went further than "say it": both panels are
left out of 2024, and in 2025 their `prev` is not used. For the RSV panel `prev` is not used in 2024, since
the file begins in week 31 of 2023. These exceptions are a table in the builder and in the registration.
5. **One subject carries a panel (risk).** Confirmed (`share_out_as_audited.txt`). For the four panels whose
subjects have no common scale (a count by state, and the three European panels) the outcome is now log10(1 +
value): the largest share falls from 0.55, 0.57, 0.90 and 0.76 to 0.10, 0.24, 0.18 and 0.32 by the same
measure. This is a design change made on 2024 values. The exchange-rate panel (0.65, one currency) and the
country job index (0.41) are left as they are and named in the registration. The share is printed for every
panel and season.
6. **Weather panel loses stations to one short week (risk).** Confirmed: in week 47 of 2024, 47 stations have
fewer than 5 days. The floor is now 3 days, as for the other daily sources: 58 stations in 2024 instead of 19.
The description no longer says "both hemispheres"; it gives the count in each, from the station list.
7. **LASTWIN could vanish silently (risk).** Repaired: `rules20.py` and `analyse20.py` stop for a season after
2024 without the earlier table.
8. **A shape whose fit fails (risk).** Now a registered rule: it scores as `persist`, is listed, and is
counted apart from answers not in the menu; the script asserts 37 finite answers a panel.
9. **`seasonal` could forecast negative counts (risk).** Repaired: where the outcome cannot be negative, the
shifted course is floored at zero; the menu says so.
10. **Three promises without code (mismatch).** Repaired: the sign count of X17 is printed;
`ARC20_DROP_READERS` and `ARC20_DROP_PANELS` give the "with and without" runs.
11. **Descriptions that did not fit (mismatch).** Repaired: "a European country"; the two US panels' dates
follow their Sunday-to-Saturday week; the state and sector job indices are described as seasonally adjusted
(checked in the source's readme, which was fetched for this and holds no value); the District of Columbia is
named; the software list is dated (undone after the second check, below).
12. **Reader folders read loosely.** Repaired: folder names must be K or N and a number; files are read with a
byte-order mark allowed and header names trimmed.
13. **The season script ran on after a failure.** Repaired: it stops at the first failed step and refuses to
write over existing outputs.
14. **Wastewater flags.** Not repaired; a stated limit, and the description says a weekly mean is often of one
or two samples.
15. **Interval widths in section 6.** The sentence was rewritten with the new figures (`sec6_out.txt`).
16. **Small gaps in the checks.** The fallback of LASTWIN is now in section 5. No cross-check line was added
for SEASONAL; the audit's recomputation on four panels agreed.
17. **`respicast_cov` on the threshold.** The builder now applies the harness's rule (a subject whose outcome
never changes is left out) before it counts to 8, so the count that decides is the count the harness uses.

## The second check

A second fresh instance checked the repairs themselves (`check2/NOTES_FOR_CHECKER.md`,
`check2/CHECK_REPORT.md`, its scripts and their outputs in `check2/check_work/`). It saw the code as it stood
after the first part above and before the rule ROLL was added; `check2/REPAIRS_AS_CHECKED.diff` is the change
it was given. It found the repairs right and ten more things: 1 fault, 1 leak, 2 mismatches, 4 risks, 2 small
points. What was done, with a dry run of each repair on labelled copies of the 2024 season (`dry_run.sh`,
`dry_run_out.txt`):

1. **A tie between NAIVE and SEASONAL decided by rounding (fault).** Where no subject of a panel has last
year's values, SEASONAL was computed by a second route and differed from NAIVE in the sixteenth digit, so
LASTWIN's "NAIVE on a tie" and the sign count of X17 were decided by rounding. Repaired as proposed: with no
such subject SEASONAL is NAIVE exactly; the sign count leaves out a panel whose difference is zero in either
season and says how many; X17 says how a zero counts, and my probability for it went from 0.55 to 0.35,
because the two US panels of 2025 can no longer count as the same. Dry run, lines 6 and 8.
2. **A package new in one season enters the next with its first year as `prev` (risk).** Confirmed with the
figures of my first check: the package left out of 2024 has a five-week mean of 2,295 daily downloads in 2024
and 14,541 in the last week, 6.34 times that mean, which would have been its "last year's course" in 2025.
Repaired as proposed: one membership for all seasons, the packages already downloaded in the season of 2023.
The counts-only runs give 58 packages in each of 2024, 2025 and 2026 (`counts_2025_final.txt`,
`counts_2026_final.txt`); the 2024 panel file is unchanged, byte for byte.
3. **A sentence told arm K that the list was drawn after the outcome (leak, small).** My repair of the first
audit's finding 11 had put "as listed in December 2026" into the description. Repaired as proposed: the reader
is told "a widely used open-source software package of one language's package registry"; the date and the
survivorship are in the registration (sections 4.2 and 9).
4. **The two variables failed without a word on a mistyped entry (risk).** Repaired: entries are trimmed; a
malformed entry, or one naming a reader or panel the seasons do not have, stops the analysis; the line printed
names what was removed. Dry run, lines 9 to 13.
5. **The one-subject share covered NAIVE's error only (risk).** Repaired: SEASONAL's is printed too. In 2024
it is above 0.3 in seven panels (jobs_state 0.59, packagist 0.47, jobs_country 0.39, rki_rsv 0.39,
respicast_cov 0.33, rki_flu 0.33, fx 0.31); the registration names them.
6. **Any table was accepted as the earlier season (risk).** Repaired: every row of a rules table carries its
season; the rules script stops unless the table given is of the season one year earlier, and the season script
tests for the table before its first step. Dry run, lines 2 and 3.
7. **The registered software rule was not the rule in the code (mismatch).** The sentence is rewritten with
the rule of finding 2, and the `prev` rule now names the positive five-week mean.
8. **A failed fit of the line stopped the script (mismatch).** Repaired: the check of the line is taken only
where the line was fitted. Dry run, line 14.
9. **"Byte for byte" does not hold for the ceiling and forward files (small).** They carry the seconds a fit
took. Said in the registration's list of files; no change to the code, which is frozen work of the pilot.
10. **The floor at zero also acts inside the window (small).** The menu now says the course is "then" not let
below zero, after the levelling. One subject of one panel in 2024.

After these repairs the 2024 season was built and scored once more by the final code. Against the build the
second check saw, no panel file differs, the one description of finding 3 differs, and no rule differs on any
panel by any amount.

## The rule ROLL

Added after the second check began and so not seen by it: the outside review of the proposal required a
chooser over the reader's whole menu. `verify_roll.py` (`verify_roll_out.txt`) recomputes, from the harness's
own arrays, the error of `persist` inside the window, by a second route the error of `seasonal`, and checks on
all 20 panels that the choice is the first lowest error in the menu's order and that its score is that
answer's score: largest differences 2e-16 and 4e-15, no panel off the rule. The dry run's line 7 checks
LASTWIN and LASTALL against the earlier copy's table.

## At the freeze

The first attempt to freeze was undone before anything was committed. The builder wrote the panel files with
carriage returns at the line ends, which this repository's settings remove on commit, so the hashes of the 20
panel files in the freeze list would not have matched a checkout of the commit. The builder now writes plain
line ends, and the 2024 season was built and scored again: apart from line ends no panel file differs, and the
window files, the descriptions, the pool, the build report, `rules.json` and `rules_out.txt` are the same
bytes as before. The freeze list is checked against the files as the repository stores them.

## Not committed

The auditing instance's re-run folders (its byte-identical rebuild of the audited 2024 season, its repaired
panels, its trial reader folders: about 2 MB) and its probe outputs are not in the repository; its scripts
are, in `audit_work/`. Of the second check, the scripts and their outputs are in `check2/check_work/`; its
rebuild folder, its trial reader folders and its labelled copies (about 6 MB) are not.
