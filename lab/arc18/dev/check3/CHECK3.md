# Third check of ARC-18 before the freeze

Scope: the code changed since the second audit, `arc18/PREREG.md` and `arc18/dev/README.md` against the code and
the outputs, and the claims. Every witness is a script in `work/`, run from this folder (`$B`) as
`OPENBLAS_NUM_THREADS=1 python3 -s -B work/<script> $B [arguments]`; what each printed is in `work/out/`. The
scripts load copies of the registered files (`work/arc18`, `work/arc17`; same SHA-256 as `arc18/*.py`).
Nothing outside `work/` and this file was written. About 20 CPU-minutes were used.

One finding is graded A, one B, ten C. The code changes are what the answers say they are and I found no
fault in them that moves a figure. The A finding is a statement of the text that is false as written; the
decision it supports (6 knots) stands when the missing panel is added.

## Findings

**1. [A] `PREREG.md` sections 2 and 8, `dev/README.md` (checks table): "the three panels with three inputs" are
four, and the one left out of the 7-knot check is the panel that carries the learner's lead.**

The passages: section 2, "With 6 knots an input in place of 5 on the three panels with three inputs" and "I
then tried 7 knots on the same three panels (`dev/checks/knots7_out.txt`) ... The grid stays at 6, which is
the best of the three for the rival on these panels"; section 8, "On the three real development panels with
three inputs ... So 6 is the rival's best grid of the three on the data I have".

Against them: `pool_multi.csv` names three inputs for Cigar, Guns, Produc and Gasoline (the rehearsal's
records say `inputs: 3` for the four; AUDIT2 finding 2 says "Four of the five rehearsal datasets have three
inputs"). `dev/checks/knots7.py` holds `guns`, `gasoline`, `cigar` only. Produc is the panel with +0.29.

Witness, the rival on Produc with the registered code and `GK[3]` set to 5, 6, 7
(`work/k_produc.py $B spread:1,spread:2` and `... spread:3,shared:1`; the 6-knot figures equal the
rehearsal's record to four decimals):

| cell | 5 knots | 6 knots (registered) | 7 knots | T18 |
|---|---|---|---|---|
| spread 1 | 0.0678 | 0.0671 | 0.0673 | 0.0575 |
| spread 2 | 0.1106 | 0.1203 | 0.1228 | 0.0614 |
| spread 3 | 0.0864 | 0.0889 | 0.0842 | 0.0845 |
| shared 1 | 0.0917 | 0.0907 | 0.0912 | 0.0794 |
| T18 against GAMM, spread | +0.259 | +0.293 | +0.282 | |

On Produc 6 knots is the worst of the three for the rival (by 0.034 in mean log error against 5, by 0.010
against 7), so "the best of the three on the data I have" is false for that panel. The decision is not
overturned: over all twelve spread cells of the four panels, 7 knots is worse than 6 in 9 and by 0.036 in mean
log error; and with the registered code (`work/k5.py $B guns,cigar,gasoline`) 5 knots is worse than 6 by
+0.308, +0.004, +0.605 on Guns, +0.029, +0.002, +0.009 on Cigar, -0.064, +0.373, -0.001 on Gasoline, +0.097 in
the mean of the twelve cells. That run also confirms the text's 0.562 (0.5622) and 0.928 (0.9256) as the
grid's doing and not the third start's.

Fix: write four panels; say the 7-knot check covered three and give the Produc figures (or run `knots7.py`
with Produc added); replace "the rival's best grid of the three on the data I have" by what holds: best in
the mean and on three panels of four, the worst of the three on the panel that carries the lead, by 0.03.

**2. [B] `analyse18.py` (B8, B16, B10) with `fleet18.both`: a control whose evidence takes a curve, and whose
whole-fleet fit of that curve then fails, is counted as having kept the line.**

`both` on such a failure sets `pick = "line"` and writes `"kind": pick`; the choice stays only in
`kind_by_evidence` / `kind_by_level_free`. `analyse18.py` counts `info["kind"]`. Section 5 speaks of the
control "leav[ing] the straight line", which is the choice.

Witness 1, `work/fallback.py $B` (the registered control on Grunfeld, first windows, seed 6, where it takes
f(x1); then the same with the whole-fleet fit of a curve made to fail):

    as registered: kind f(x1), kind_by_evidence f(x1), best evidence +9.57, margin 6.55, failed []
    whole-fleet fit of a curve forced to fail: kind line, kind_by_evidence f(x1), failed ['f(x1) (on the whole fleet)'] -> analyse18 counts this cell as: kept the line

Witness 2, `work/fab_analyse.py $B`, case 4 (the rehearsal's five panels taken twice; two control cells take
a curve and a third carries that record):

    B8   p 0.75  HOLDS      the control keeps the line in at least 95% of the cells where it ran, shared and spread: 38 of 40

By the choice it is 37 of 40 and fails. Why B and not A: it needs a failed whole-fleet fit after an adoption,
and no kind failed in any of the rehearsal's 152 cells. Fix: count `kind_by_evidence` for T18n and
`kind_by_level_free` for T18fn, or say in section 5 that the count is of the kind used.

**3. [C] Two figures are given as the second audit's and are not in its report.**
- `real18.gamm` docstring: "a second audit found the rival 0.34 behind ... at 5 knots, 0.21 at 6 and 0.13 at
  7"; section 2 puts "0.13 at 7" in the same sentence as the audit's figures. AUDIT2, "Not checked": "GAMM with
  7 knots". The figure is the author's (`dev/checks/knots_planted_out.txt`: +0.129).
- Section 2: "It also measured ... the control leaves the line at +9.57, from every start and with tight
  stopping". AUDIT2 has "+9.52; best of six starts +9.54; tight +9.80"; +9.57 is `dev/checks/cells_out.txt`,
  the registered code, for which starts and tight stopping were not tried again.
Fix: "my own check" for the first; +9.52 for the second, with +9.57 as the registered code's figure.

**4. [C] Section 8: "31 on one development panel's first-window cell".** The last rehearsal reads 33.351
(`rehearsal_out/multi_log.txt`: "plm/Cigar shared 1 ... GAMM 33.351 ... CV took GAMM"). Fix: 33.

**5. [C] Section 2: "no final fit of the learner reached its cap".** True of T18, T18s, T18a, T18d0, T18f. The
analysis also prints "T18l ran in 20 of 20 cells, 1 at the cap" (`work/recompute.py $B`: Produc spread 3,
start corner 4; T18 took f(x2) there, so that capped line is the start of T18's own final fit). In the same
passage, "with a cap of 1,600 the same four cells gave the same kind and the same error": `cap_out.txt` also
shows kept cross-fits still at that cap (2, 0, 1, 0). Fix: one clause for each.

**6. [C] Sections 5 and 7 read B16 as a comparison; it is a threshold.** Section 5: "B16 and B17 say whether
weighing with the level left free guards better than the evidence does"; section 7: "B16 holds and B17
fails: ... guards at least as well". B16 holds at 38 of 40 whatever B8 reads (`work/fab_analyse.py`, cases 1
and 2: B8 "40 of 40" and "39 of 39" beside B16 "37 of 40", "37 of 39"; the reverse is as possible). Fix:
"B16 against B8's count", or word it as a threshold.

**7. [C] Section 2: "Between the last two columns the learner hardly moved; GAMM did."** On Cigar the learner
moved by as much as the comparison did. `rehearsal_two_starts/analysis18.txt` against
`rehearsal/analysis18.txt`, Cigar row: against OWN +1.46 to +1.38 and against ADD +0.00 to -0.07 (neither form
changed), against GAMM -0.01 to -0.10; GAMM's own change there from 5 to 6 knots is 0.013 (`work/k5.py`). Of
the fall from +0.128 to +0.035, about 0.017 is the learner (the mean against ADD, +0.138 to +0.121) and the
rest the rival. "Most of the lead was the rival's grid" stands; "hardly moved" needs "except on one panel".

**8. [C] Section 8: "(on one development cell the additive kind alone went from 0.697 to 0.805)" stands where
the third start and the five starts are discussed, and neither made that move.** `work/misc.py $B 2`:

    (2) Grunfeld spread 1, T18a, code of the second audit: error 0.8052, start kept given, ...
    (2) Grunfeld spread 1, T18a, registered code: error 0.8052, start kept the line's variances, ...

The move came before the second audit (T18 against T18a on that panel is +0.01 in the first two rehearsals
and +0.05 in the last two, T18 itself unchanged against OWN). 0.697 is in no file here. Fix: say which change
it was (the new stopping rule or the second start).

**9. [C] `build_pool18.py` against the text and the answers.** `work/pool_test.py $B` on thirteen lines:
- `| plm | Wages | id | year | exp+wks | lwage |` is passed over and not printed (no commas). ANSWERS (audit
  2, row 7) says a table row "now shows in the record".
- `"plm","Hedonic","townid","t","a+b","mv"` becomes the candidate `plm","Hedonic",...,"mv` and takes one of
  the twelve places; `1.plm,Males,...` becomes a candidate of package `1.plm` (AUDIT2 finding 7 named this
  one).
- `AER,EmplUK,...` after `plm,EmplUK,...` is kept: the code drops a second line for the same package and
  item (its docstring says so), section 4.1 says "for an item already in the answer".
None is repaired by hand under the text, so each only costs a place. Fix: print every passed-over line that
holds a `|` or a `+`; word 4.1 as the docstring.

**10. [C] Section 2, first table: "the ARC-17 learner as frozen (curves only) | -0.283".** -0.283 is TOOL (one
curve or a family); the form `arc17/real17.py` calls "TOOL restricted to one curve", which is what part B's
OLD "(curves only)" runs, reads -0.287 (`work/recompute.py`: "TOOL vs SMOOTH: mean -0.283, behind on 26 of
33", "TOOLC vs SMOOTH: mean -0.287"). Fix: drop "(curves only)" in that row.

**11. [C] Section 9, step 3: "the run is deterministic, so this changes no figure" holds on one machine and one
set of libraries.** The rival's step amplifies rounding: `np.linalg.pinv(Sl)` leaves entries of 1e12 in the
penalty's null directions (`work/misc.py $B 1`: "largest entry of pinv(Sl) 1.4e+12, of V 2.0e+01"), and the
two orders of the same arithmetic give, from the same state, the same criterion to 1e-14 and stepped
smoothing parameters 2e-4 to 2e-3 apart in log (`work/gamm_eq.py $B`). Whole fits then differ in the fourth
decimal, and in one cell of `gammeq_out.txt` in the third, with another start kept ("start plain / the line's
fit", 0.279437 / 0.278561). It is not a wrong step: the traces are right to 1e-4 and the criterion has no
slope in any smoothing parameter where the fit stops (`work/gamm_pinv.py`, three cells). But check h must
pass for the run to go on and passes by 0.0055 (`work/misc.py $B 3`: "GAMM - T18 0.0245 (check h asks for at
most 0.03)"). Fix: say "on the same machine and libraries", and say what is done if the planted check fails
on the machine of the run.

**12. [C] Smaller.** (a) Section 2, "What is left ... is one panel (+0.29)": it is one cell. `work/recompute.py`:
Produc spread cells +0.154, +0.673, +0.051; "leaving out the cell(s) where GAMM's fit reached its cap -0.003".
That cell is the one capped GAMM fit of the rehearsal; the cap is not the cause (see below). (b) Section 4.4,
GAMM's third start "with the surface starting flat": a large smoothing parameter leaves the penalty's null
space, which for a tensor product holds the products of the inputs as well as the plane. (c) `dev/README.md`:
the heading "Three faults found through the control" is followed by "Both were found".

## Checked and found sound

- **The diff.** `diff -u` of `arc18/dev/audit2/arc18/*` against `arc18/*` is the given file line for line;
  `one18.py` and `run18.sh` are unchanged.
- **`fleet18.both`, the starts** (`work/check_fleet.py $B`, part b; every call of `fit` counted on Grunfeld
  spread 1 and 3). Per fold: the line once plain and four times from the corners; each of the 7 other
  candidates once plain, once from the line's variances, once from the line's fit (28, 28, 28 over four
  folds). One extra line fit in spread 1 is the try from a candidate's variances, which did not move it.
  Whole fleet: 5 line fits, and 3 fits of the kind taken. When both choices agree the second result is the
  same array; when they differ (additive / f(z1+z2)) each kind gets its own five and three. The record
  holds both evidences, both picks, which one decided, the caps and the starts kept. The move of the line:
  by reading, and the rehearsal's counts add up (1,040 candidates' cross-fits + 80 lines = 1,120; 20 "moved"
  entries in the two cells with one moved fold each).
- **`evaluate(free=True)`** (part a). Equal to the log density of the window's N - 1 orthonormal contrasts
  under the same scale mixture, less 0.5 log N, to 5e-14 over 8 kinds and 10 subjects. The constant is the
  same for every kind, so differences of evidence are exact. Adding 1e6 to the level's variance moves it by
  4e-8, adding 7 to the window by 1e-12. It is the density with the level flat and the slopes at their
  marginal spread. Predictions do not use it.
- **`real18.gamm`.** Before and after the matrix products: same criterion to 1e-14 at six states on two
  cells; the two whole fits I ran reproduce `gammeq_out.txt` to the digit (`work/gamm_eq.py`). Its three
  starts, seen with their criteria on Produc spread 2: plain 1212.18, the line's variances 1212.51, the line's fit 1214.03
  (kept). The one fit at the cap (that cell): with caps of 1,600 and 6,400 the error is 0.1208 against 0.1203
  and the fit converges at 4,705 evaluations (`work/k_cap_gamm.py $B produc spread:2 6 400,1600,6400`).
- **`real18.run` and `cell`, the memo** (part c, Grunfeld spread 3). 14 scored calls share one store; the 10
  refits of the chooser are for the five classical forms and get none; `fleet18.both` runs 6 times; T18f
  with the store, without it and through `fleet18.tool(level_free=True)` agree to 0.0, T18fn likewise; the
  store is made anew in each cell. The cell reproduces the rehearsal's record: largest difference of an
  error 0.0, all kinds and the chooser's pick equal.
- **`real18.rc` through `straight`**: by reading (with no drift the corners carry no drift variance), and RC
  is in the cell reproduced above.
- **`planted18.py`, `additive3` and check h** (`work/misc.py $B 3`): ADD 0.1055, GAMM 0.1311, T18a 0.1066,
  T18 0.1066, additive taken, +0.207. The world is the second audit's first one.
- **`analyse18.py`.** `PROB` equals the table of section 6 (27 rows; sums 7.35 and 8.47; `work/text_check.py`).
  On fabricated sets (`work/fab_analyse.py`) a failed control leaves count and base, B16 fails at 37 of 39
  and 37 of 40, B17 fails at exactly 0. `0.95 * n` is exact in floating point for n = 20 to 160 by 20.
- **Every figure of the last rehearsal in section 2**, recomputed from `rehearsal_out/` by code written apart
  (`work/recompute.py`): 9 one-input and 15 several-input comparisons with intervals and counts; the
  shares 0.566 and 0.529; by panel against GAMM and T18s; Guns spread 2 at 1.051 against 0.380; T18f's 3 of
  20 and 4 of 132, +0.008 (1, 1, 3); both controls 20 of 20; 20 of 1,120 cross-fits at the cap, all on
  Produc, evidence 86.9 to 112.0, margin 7.38; one GAMM fit at the cap; 2 moved lines; 39 minutes
  (`run_log.txt`). The table of four rehearsals matches the four analysis files in all 24 cells.
  `dev/rehearsal/analysis18.txt` differs from the run's own in the probability on twelve lines only.
- **Audit figures**: seven of nine; +6.60, 6.55, +0.05; 0.17; 0.34 and 0.21; 2 of 120, 0 of 80, 0 of 24; 3.5%
  and 5.6%; three of four, three kept, one kind, one halved; 0 of 112 and 2 of 112; 0.016 and 0.048 in 216;
  33 of 300; first audit: 1 A + 16, +0.216 to -0.045, 2 of 40, -0.084 and -0.092. All in the reports.
- **Sections 4 and 5 against the code**, by reading: 4.2 to 4.5 and the verdict rules are what `pool18.py`,
  `real18.py` and `analyse18.py` do. `excluded.json` has 44 names and 41 signatures; both briefs list the
  same 44. Section 4.6's figures are in `planted_log.txt`. `dev/checks/*_out.txt` carry what
  `dev/README.md` says of them.

## Not checked

- `FREEZE.sha256` is not here. The rehearsal's `freeze_check.txt` names `CHOOSER_BRIEF.md` and has no line
  for `build_pool18.py`, the two briefs or `dev/`: see that the real list holds them.
- The index (3,648 datasets, 104 packages, its hash, the three ranges) and the real fetch: no network.
- Figures of earlier versions that are in no file here: +0.033, -0.188, -0.149, -0.028 (section 2), 0.697.
- The moved-line path was not run (it needs a Produc cell of two minutes). The one-input harness was not
  re-run, nor any whole cell but Grunfeld spread 3. I ran no fleet above 51 subjects.
- Of the second audit's cells I ran two again with the registered code (Grunfeld spread 3 whole; the control
  on Grunfeld first windows, seed 6: +9.57). The rest of `cells_out.txt` is taken as printed.
