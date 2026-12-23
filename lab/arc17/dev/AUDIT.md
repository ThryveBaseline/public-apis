# ARC-17: the audit before the freeze

The report of a fresh assistant instance that was given a copy of the staged files (the five in `preaudit/`, and
`fleet17.py`, `syn17.py`, the brief and the development record as they then stood) and asked to find defects and prove
each with a computed witness. It is reproduced as returned, with one change: the folder it worked in is written
`<SCRATCH>`. Its scripts and outputs (`work/...`) stayed in that folder and are not in this repository; the output lines
it quotes are the witnesses. Line numbers refer to the files in `preaudit/`. What was done about each finding is in
`AUDIT_RESPONSE.md`.

---

# ARC-17 audit before the freeze: findings

Everything below was run inside
`<SCRATCH>/audit17/`
(written `AUDIT/` in the commands below to keep them readable; every script and output named is in `AUDIT/work/`).
All runs: `OPENBLAS_NUM_THREADS=1 python3 -s -B <script>`. No file under `arc17/`, `arc16/`, `arc15/` was changed
(`sha256sum` of the five `arc17/*.py` re-checked at the end; no file in those three folders is newer than my first script),
no `__pycache__` exists anywhere under `AUDIT/`, `arc16/blind/` still holds its 10 files.

**One departure from my instructions, to be known:** my first pool test
(`AUDIT/work/pool_excl/pool.csv`, candidate 7 `x/Nope`) named a file I had not placed in the data folder, so the frozen
`pool17.py` called `curl` for it once: one request to the public index for `csv/x/Nope.csv`, answered 404, nothing
written. No other network use. Every later pool test had all its files in place.

Severity words: wrong result / unfair comparison / text-code mismatch / crash / cosmetic.
Eighteen findings (F1 to F18), then what was checked and found correct, then what could not be checked.

---

## 1. Leakage

### F1. The CV and CVALL choosers refit "without the held-back ends" with a noise floor and an outcome scaling that were computed with those ends
Severity: **unfair comparison** (a leak inside the chooser; it changes picks).

`real17.cell` chooses `sig = noise_floor(Xtr, ytr)` and `fleet()` scales by `ytr.mean(), ytr.std()` on the full windows, then
passes both into every refit `run(f, xa, ya, xb, sig, seed)`. LINE, MEAN and SMOOTH do not care (they are invariant to the
scaling and do not use `sig`); ALONE, OLD, TOOLC, TOOL do, and SCALE slightly (its pull 0.3 is in scaled units).

Witness 1, `AUDIT/work/t_leak_cv.py` (output `AUDIT/work/out_leak_cv.txt`): only the held-back end values are changed, the
N-1 fitted points are untouched, predictions of the held-back end compared in raw units:
```
Theoph  spread 1, end 4: noise floor 0.1 -> 0.3 | max change ..., in fleet spreads: LINE 2.37e-15  MEAN 6.70e-06  SCALE 3.49e-01  SMOOTH 6.64e-06  ALONE 1.57e+00  OLD 1.57e+00  TOOLC 1.57e+00  TOOL 1.57e+00
DNase   spread 2, end 0: noise floor 0.03 -> 0.3 | ... LINE 1.06e-15  MEAN 2.56e-08  SCALE 7.43e-03  SMOOTH 1.29e-07  ALONE 4.01e-01  OLD 4.01e-01  TOOLC 4.78e-01  TOOL 4.78e-01
```
On the data as they stand the noise floor chosen with the end differs from the one chosen without it in 3 of 24 refits
(Theoph shared 0.3 vs 0.03; Theoph spread 2 0.3 vs 0.1; Theoph spread 3 0.1 vs 0.3).

Witness 2, `AUDIT/work/t_cv_fix.py` (outputs `AUDIT/work/out_cv_fix.txt`, `AUDIT/work/out_cv_fix_chick.txt`): the CV scores are
replayed exactly (asserted against the stored `ends`), then redone with each refit rescaling its N-1 points and choosing
its own noise floor. Picks change in 2 of the 12 development cells:
```
Theoph  spread 2: CV registered takes ALONE (2.665), clean takes MEAN (0.918) <-- differs | ... CV score moved: ... ALONE +35.2% OLD +1.7% TOOLC -8.7% TOOL -8.7%
ChickWeightshared 1: CV registered takes SMOOTH (2.412), clean takes SCALE (1.739) <-- differs
```
Effect on the development record (`AUDIT/work/t_cv_fix_effect.py`, output `AUDIT/work/out_cv_fix_effect.txt`): Theoph "TOOL against CV"
+0.284 -> -0.071, so the three-dataset mean (E4's figure) -0.013 -> -0.132; ChickWeight shared +0.251 -> -0.076, so the shared mean
(E12's figure) +0.177 -> +0.068. In both changed cells the leak makes the outside chooser worse, i.e. it favours the tool.
CVALL's picks do not change in these 12 cells.

Smallest fix: in the `for j in (0, N - 1)` loop of `cell`, rescale and re-choose per refit:
`m, s = ya.mean(), ya.std(); sj = noise_floor(xa, (ya - m) / s); p = m + s * run(f, xa, (ya - m) / s, xb, sj, seed)[0]`.

### F2. Held-out *input* values enter the scaling of the input and the log rule; PREREG 4.3 says "No held-out value enters any scaling or fit"
Severity: **text-code mismatch** (outcomes do not leak, see "checked" below; the sentence is wider than the code).

`fleet()` takes `lo, hi` and the factor-of-50 test from all observations of the kept subjects. Witness
`AUDIT/work/t_xscale.py` (output `AUDIT/work/out_xscale.txt`): one held-out time of one Theoph subject moved from 24.37 to 73.11:
```
training outcomes identical True; training inputs (box) of all 12 subjects changed by up to 0.143 (box width 2.5); log rule False -> False
   ALONE: predictions for the OTHER subjects' held-out points (same raw inputs, same raw outcomes) change by up to 4.554 fleet spreads
   TOOL:  ... change by up to 28.531 fleet spreads
```
Smallest fix: write "no held-out outcome" in 4.3 and say that the box and the log rule use every input of the kept subjects.

---

## 2. Whether each form is what PREREG says

### F3. SMOOTH does not pool the level, and its grid stops where one development dataset wants more; with the level's spread chosen by the same likelihood SMOOTH is much stronger
Severity: **unfair comparison** (E6, and through SMOOTH also CV, BESTC, CVALL).

The code is a correct implementation of what PREREG 4.4 literally says (see "checked"): only the spreads of slope and deviation
are chosen; the level's spread is fixed at `s = 1e4` noise variances. But `real17.py`'s own module text says "the three drawn
from distributions whose spreads are chosen by the fleet's likelihood", and the rival asked for is *partially pooled* smooths.
Witness `AUDIT/work/t_smooth_level.py` (output `AUDIT/work/out_smooth_level.txt`; confirmed with my brute-force implementation in
`AUDIT/work/t_smooth_level_brute.py`, output `AUDIT/work/out_smooth_level_brute.txt`): same formulas, `s` looped over 1..1e6 and
chosen with `r1, r2` by the criterion the code already maximises (training windows only, no hindsight):
```
Theoph      spread 2: registered (s=1e4; r1, r2 = (0.0, 0.0)) rmse 0.9182 | level by likelihood, registered grid: (s, r1, r2) = (1.0, 0.0, 0.0) rmse 0.7697
DNase       spread 2: registered (s=1e4; r1, r2 = (10.0, 0.1)) rmse 0.1721 | level by likelihood ...: (1.0, 10.0, 0.1) rmse 0.0981
ChickWeight spread 1: registered (s=1e4; r1, r2 = (1000.0, 1000.0)) rmse 0.6680 | level by likelihood ...: (100.0, 100.0, 1.0) rmse 0.4204
ChickWeight spread 2: ... rmse 0.6527 | ... rmse 0.4037        ChickWeight spread 3: ... rmse 0.6303 | ... rmse 0.3905
advantage of the tool against SMOOTH, spread cells; registered | level by likelihood | level by likelihood and grid to 1e6 | grid to 1e6 only
   Theoph      -0.117  -0.184  -0.184  -0.117
   DNase       -0.173  -0.436  -0.436  -0.173
   ChickWeight +0.286  -0.188  -0.188  +0.037
   mean        -0.001  -0.270  -0.270  -0.084
```
Error falls in 11 of 12 development cells (rises by 0.0015 in ChickWeight shared). The likelihood gain is large (brute force:
+49.8, +38.8, +77.7 log units in Theoph, DNase, ChickWeight spread 2). In Theoph and DNase the chosen s = 1 is the lowest value I tried.
Second symptom of the same cause (spreads are in units of the noise, which is tiny on clean data): with `s = 1e4` the registered grid's top value 1000 is chosen in all four ChickWeight cells
(`AUDIT/work/t_smooth_grid.py`, output `AUDIT/work/out_smooth_grid.txt`); extending only the grid to 1e6 moves ChickWeight spread 2 and 3
from 0.6527 to 0.4571 and from 0.6303 to 0.4262.

Smallest fix: in `smooths`, loop `s` over a grid (for instance 1, 10, ..., 1e6) inside the same likelihood search; or keep the code
and correct the texts (module docstring, PREREG 4.4 and section 7) to say that the level is not pooled and that the grid ends at 1000.

### F4. MEAN and SCALE are 30 alternating sweeps from a fixed start, not the fit they are described as; in some cells that is far from the minimiser
Severity: **wrong result** (the reported MEAN/SCALE errors depend on an unstated iteration count; CV and BESTC inherit it).

`pooled_curve(..., sweeps=30)` starts at levels 0, sizes 1. For MEAN the criterion is a convex quadratic with a closed-form
minimiser. Witness `AUDIT/work/t_pooled.py` (output `AUDIT/work/out_pooled.txt`): exact joint least squares for MEAN (own basis, one
dense solve; in the nine spread cells it equals 3000 sweeps of the code to four decimals; in the shared cells exact and 3000 sweeps
still differ by up to 0.0095, Theoph 12.8189 against 12.8094, which I did not resolve), 3000 sweeps for SCALE:
```
DNase       spread 2: | MEAN 30 sweeps 0.0927, exact 0.1633 (3000 sweeps 0.1633; max |pred 30 - exact| 0.138) | ... | SCALE 30 sweeps 0.0766, 3000 sweeps 0.1594 (max |dpred| 0.170)
Theoph      spread 2: | MEAN 30 sweeps 0.9178, exact 0.9182 ... | SCALE 30 sweeps 1.1833, 3000 sweeps 1.2779 (max |dpred| 0.705)
ChickWeight spread 2: | ... | SCALE 30 sweeps 0.4374, 3000 sweeps 0.4521 (max |dpred| 0.142)
```
Development advantages of the tool (spread cells), frozen code against converged fit:
MEAN -0.055 -> +0.008 (DNase -0.360 -> -0.171); SCALE (E5's figure) -0.153 -> -0.058 (DNase -0.390 -> -0.144). Here the early stop
helps the rivals (levels stay near zero, which acts as pooling: the same effect as F3); elsewhere it could go either way.

Smallest fix: for MEAN solve once on the per-subject-centred basis (what `fleet17.mean_start` already does); for SCALE iterate to a
tolerance. Or state "30 alternating sweeps from level 0 and size 1" in PREREG 4.4 as part of the definition.

### F5. A tool form may adopt up to four terms; PREREG speaks of "nothing, one curve, or a family" and of TOOLC/OLD as "one curve"
Severity: **text-code mismatch**.

`real17.run` calls `fl.grow(shapes)` with the default `rounds=4` (`fleet17.py` line 358; recorded in `AUDIT/work/out_forms.txt`:
"rounds 4" for OLD, TOOLC, TOOL, NULLT). Witness: the frozen `real17.py` on the made-up 300-subject file
(`AUDIT/work/odd_out/many.json`, made by `AUDIT/work/mk_odd.py`, run by `AUDIT/work/run_odd.sh many`):
```
spread 2 OLD adopted ['f(x1)', 'f(x1)'] rmse OLD 0.767 ALONE 0.539
spread 3 OLD adopted ['f(x1)', 'f(x1)', 'f(x1)'] rmse OLD 0.609 ALONE 0.514
```
The same loop serves TOOLC and TOOL (neither adopted more than one term in my 104 real-harness cells). The table of 4.4 says
"one curve" for OLD and TOOLC; section 5 says "curves" for the synthetic arms, where several terms are adopted and expected.
Also not in PREREG: the rule "a smaller shape within 3.0 of the best is taken" (`margin=3.0`, line 386; it is in `fleet17.py`'s docstring only).
Smallest fix: pass `rounds=1` if one term is meant; otherwise say "up to four terms, one per round" in PREREG 3 and 4.4.

---

## 3. Text against code (PREREG 4.2 to 4.5, 5, 6)

### F6. The synthetic runner does not use the threshold or the noise floor that PREREG section 3 states for the tool
Severity: **text-code mismatch**, and it moves the registered figure.

Section 3: threshold log((1 + 2 x arguments) x 4 / 0.01), noise floor chosen among 0.03/0.1/0.3. `syn17.py` line 31 builds
`FL.Fleet(st["Xtr"], st["ytr"], sig, Xte, seed=..., null=null)`: no `T`, so the default 14.7 (ARC-16's) holds for every arm, and
`sig` is the stream's true noise. For three inputs there are 23 arguments and the formula gives 9.842
(`AUDIT/work/out_forms.txt`: "arguments for d=3: 23 -> formula gives 9.842 | Fleet default T = 14.7").
Witness, COVER spread, n = 80, seeds 1771 1772 1773: frozen `syn17.py` against the same file with only the threshold set by the
formula (`AUDIT/work/syn_T.py`; logs `AUDIT/work/syn_out/COVER_spread_frozen.log`, `AUDIT/work/syn_out/COVER_spread_T984.log`):
```
frozen (14.7):   OLD 0.422 (f(x1-x3))                      TOOL 0.455   TOOL - OLD +0.033 [-0.016, +0.082]
formula (9.842): OLD 0.470 (f(x1-x3); f(x2-x3); f(x1/x2))  TOOL 0.455   TOOL - OLD -0.015 [-0.044, +0.009]
```
The sign of the E13/E14 figure for this stream depends on which threshold is meant; with this one file in place of the six,
the frozen `analyse17.py` prints "E14 FAILS ... +0.033" for the first and "E14 HOLDS ... -0.015" for the second
(`AUDIT/work/an/synrun_frozen/`, `AUDIT/work/an/synrun_T984/`). Shown for one stream at n = 80 only; n = 400 not run. The control adopted nothing in both.
Smallest fix: either pass `T=math.log((1 + 2 * len(FL.Space(3).ARGS)) * 4 / 0.01)` in `syn17.py`, or add to PREREG 5: "the synthetic
world keeps ARC-16's threshold 14.7 and the stream's known noise for every arm".

### F7. Harness failures are listed but not "counted against the tool in the same way" (PREREG 4.5)
Severity: **text-code mismatch** (can flip E1).

`analyse17.py` builds `D`, `failed` and the ahead:behind counts from candidates with status `in` only. Witness
`AUDIT/work/t_analyse.py`, case `harness_failed` (output `AUDIT/work/out_analyse.txt`): the three development results plus two harness
failures give
```
REAL WORLD. 6 candidates: 3 in, 1 not eligible, 0 dropped, 2 harness failed
TOOL against ALONE   +0.797 [+0.105, +1.543]   3 : 0   of 3
E1   HOLDS  ... ahead in 3 of 3
```
By 4.5 this should read 3 : 2 of 5, and E1's count clause (3 of 5 = 60%) fails. Same on real harness output:
`AUDIT/work/pool_odd/analysis.txt` has "1 harness failed" and counts "of 7".
Smallest fix: `nh = out["pool"]["harness failed"]`; add `nh` to the printed behind/of, and use `D + nh` in E1.

### F8. What happens when a *rival* fails is not in PREREG, and the code does three different things
Severity: **text-code mismatch** (gap).

Witness `AUDIT/work/t_analyse.py`, case `rival_failed` (`AUDIT/work/out_analyse.txt`): (a) SCALE failing in one of Theoph's three spread
cells silently turns Theoph's advantage from +0.02 into -0.11 (mean of the two remaining cells), nothing marks it in the table;
(b) ALONE failing in all three ChickWeight cells removes the dataset from the mean ("2 : 0 of 2") but leaves it in E1's
denominator: "E1 FAILS ... +1.144, ahead in 2 of 3", so a rival's failure counts against the tool; (c) a failed TOOL cell
has `terms: []` and counts as "adopted nothing" in E10 (case `tool_failed_one`: "7 of 9"); by reading, the same holds for a failed NULLT cell in E9.
Smallest fix: one sentence in 4.5 (for instance: a rival that fails in a cell is left out of that dataset's mean for that rival and the
table marks it; E1's denominator is the datasets where both ran), and the matching denominator in E1.

### F9. "The order decides only which of two duplicates is kept" (4.1): the code can keep neither; and "same content" ignores the subject column
Severity: **text-code mismatch** (small).

`pool17.py` adds the item name to `seen_item` before the candidate is fetched or read. Witness: work copy of the pool runner
(byte-identical code, emptied `excluded.json`) on `AUDIT/work/pool_odd/pool.csv`, result `AUDIT/work/pool_odd/res/pool.json`:
```
13 uneven id x nope | dropped | no row has numbers in the named columns
14 uneven id x y    | dropped | an earlier candidate has this item name
 9 composite   a+b x y | in
10 composite_a a   x y | dropped | same content as candidate 9
```
Candidate 14 is a good dataset lost to an earlier chooser's wrong column name. Candidate 10 is the same rows under another
subject definition: the signature is of the sorted (x, y) pairs only (by reading: it is taken from what `load` returns, after
thinning, so with subjects above 60 observations it does depend on the subject column).
Smallest fix: add to `seen_item` only when the candidate is not dropped; or reword 4.1/4.2 ("an earlier candidate, kept or not").

### F10. The cell rule "at least two held-out observations per subject on average outside the windows" can never drop a cell
Severity: **cosmetic** (a registered drop rule, and the candidate rule built on it, that cannot fire).

A window holds N neighbours, so it spans at most N distinct inputs; a qualifying subject has N + 2, so at least two observations
lie strictly outside. Witness `AUDIT/work/t_rule_dead.py` (output `AUDIT/work/out_rule_dead.txt`): 1,996,246 windows over random tie
patterns, "smallest count of held-out observations outside the window, for N = 4 and 5: {4: 2, 5: 2}". Fix: none needed, or drop the sentence.

### F11. Smaller points of text against code
Severity: **cosmetic / text-code mismatch**; the first two shown, the third by reading.

- A file already in the data folder is used unfetched and unverified (`pool17.py` line 58; all my pool runs relied on it);
  4.2 says every candidate "is fetched from the public index at commit ... and hashed". The hash is recorded, not compared with anything.
  Fix: start the registered run with an empty data folder and say so in `run17.sh`, or re-fetch always.
- E13 to E15 are computed over however many `syn/*.json` exist. `AUDIT/work/t_analyse.py` case `syn5`: five files, "E13 HOLDS ... E15 HOLDS ...
  0 of 5 adopted". (`run17.sh` stops earlier if a synthetic job fails, so this is reached only by hand.) Fix: `assert len(syn) == 6`.
- OLD is "the ARC-16 learner in one batch" only up to two rules that differ for more than one input (by reading, effect not measured):
  `arc16/tool16.py` line 291 requires the best curve to clear the largest twin among the three best short-listed hypotheses,
  `fleet17.py` lines 386 to 388 the twin of the picked candidate only; `tool16.clean` (line 85) scales every curve by its standard
  deviation, `fleet17.clean` (lines 147 to 151) scales an uncentred curve (one with a multiplier) by its root mean square.
  Neither matters with one input, where the only argument is the input itself.

---

## 4. Odd but legal datasets

26 made-up csv files (`AUDIT/work/mk_odd.py`), each run through the frozen `real17.py` (`AUDIT/work/run_odd.sh`, results
`AUDIT/work/odd_out/`, summary with an independent count of the 4.2 rules `AUDIT/work/out_odd_summary.txt`).

### F12. A dataset whose first N observations are the same constant for every subject crashes the harness in the shared cell, and the three spread cells are lost with it
Severity: **crash** (outside the per-form guards; becomes "harness failed").

`AUDIT/work/odd/const_baseline.csv` (12 subjects, outcome 0 for the first five observations, then a curve):
`ytr.std()` is 0 in the shared cell, every form returns not-a-number, no form can be chosen, and
```
real17.py:85: RuntimeWarning: invalid value encountered in divide
  File ".../arc17/real17.py", line 181, in cell
    pool = [f for f in pool if f in cv]; pick = min(pool, key=lambda f: cv[f]); ...
ValueError: min() iterable argument is empty
```
(`AUDIT/work/odd_out/const_baseline.log`; in the pool: "4 const_baseline | harness failed | ValueError('min() iterable argument is empty')").
The shared cell is run first, so the primary cells never run. The same line fails whenever every form fails its refit in a cell.
Smallest fix: in `cell`, `if not pool: res[name] = {"error": "no form could be chosen", "rmse": None, "terms": [], "picked": None, "ends": {}}`
(and `analyse17` must then accept `picked: None`); and in `main`, a `try/except` per cell so that one cell cannot remove the others.

### F13. Rows whose subject cell is empty or the text "NA" are dropped silently; "1_000" is read as 1000
Severity: **cosmetic** (silent drop not stated in PREREG; it can move N).

`real17.load` line 58. Witness `AUDIT/work/odd/missing.csv`: a subject named `NA` (9 usable rows) and 5 rows with an empty subject
vanish; "file rows 168, rows with numbers 139 -> harness read 125 obs of 13 subjects". With the `NA` subject counted the median
is 9.5 and N = 4; without it 10.0 and N = 5 (computed directly; the harness used N = 5). Python's `float` also accepts
`"1_000"` (1000.0) and padded cells. Fix: state the rule in 4.2, or drop only empty cells.

Every other file ran with exit 0, no failed form and no non-finite number in the result: exactly 8 subjects; 7 subjects
(not eligible, as it should be); N = 4 (medians 6, 7 and 9.5) and N = 5 (median exactly 10); every subject at the minimum of 6
observations for N = 4; 3 and 8 replicates per input (with 8, a whole window sits on one input value); 6 distinct inputs only
(not eligible); 7 to 46 observations per subject; 61 to 221 observations (thinned to 60: 1269 rows -> 540); 350 subjects of 8
observations (300 kept, 27 to 37 s per cell); input over a factor of 900, of exactly 50 (log) and of 49.9 (not log), with zeros,
all negative; outcomes of size 1e7 and 1e-6; outcome constant in some shared windows; composite id `a+b`; unfit subjects mixed in
(flat outcome, 6 observations, 3 distinct inputs: 10 of 13 kept); rows shuffled (result identical to the sorted file apart from the
timings). N, subjects read and subjects kept agree with my independent count in every file but `missing` (F13).
One thing to know, not a defect of the code: an input with a zero (a dose series with a control) gets the linear scale (4.3 as
written), and in my file the shared cell then has errors of 155 to 173 fleet spreads for LINE, MEAN, SCALE, SMOOTH, OLD, TOOLC, TOOL
against 0.2 to 0.6 for MEANF, SCALEF, ALONE (`AUDIT/work/odd_out/zeros.json`).

---

## 5. Statistics in `analyse17.py`

### F14. "Ahead" and "behind" are counted on differences of rounding size (at most 7e-05): where TOOL adopts nothing it is not numerically equal to ALONE
Severity: **wrong result** (the count clause of E1; the printed ahead : behind against ALONE and against CV where CV took ALONE).

`grow()` refits the shares once more before it stops, so TOOL/OLD/TOOLC/NULLT with no term differ from ALONE by small amounts of
either sign. `AUDIT/work/t_ties.py` (output `AUDIT/work/out_ties.txt`): in the 42 of my 104 cells where TOOL adopted nothing, TOOL - ALONE
runs from -7.2e-05 to +1.8e-05: positive in 21, negative in 18, exactly zero in 3 (and TOOL - TOOLC, TOOL - OLD are exactly zero
wherever neither adopted). `summary` counts `v > 0` and `v < 0`.
Witness on real harness output, `AUDIT/work/pool_odd/analysis.txt` (frozen `analyse17.py`): five of seven datasets show
"nothing | nothing | nothing" and an advantage printed as +0.00 or -0.00, yet
```
TOOL against ALONE   +0.217 [+0.000, +0.552]   6 : 1   of 7
E1 ... ahead in 6 of 7
```
The true count is 2 ahead, 0 behind, 5 level. (TOOL against OLD and TOOLC is exact: those go through the same code path and tie at 0.)
Smallest fix: in `summary`, `"ahead": int((v > 1e-6).sum()), "behind": int((v < -1e-6).sum())`; or make ALONE call `fl.grow(())`.

### F15. With no dataset in, or with TOOL failed in a spread cell of every dataset, the analysis stops with an error before any verdict
Severity: **crash** (PREREG: "There is no cap and no minimum").

Witness `AUDIT/work/t_analyse.py`, cases `zero_in` and `tool_failed_everywhere` (`AUDIT/work/out_analyse.txt`): exit 1 at the E1 line,
`S["spread"]["ALONE"]["ahead"]` on `None` (TypeError); `analysis17.json` is not written and E13 to E15 are never printed although
the synthetic files are there. By reading, not run: if only another rival's summary is missing (a rival failed in every dataset),
`m()` returns not-a-number and that expectation prints FAILS, not "not scored".
Smallest fix: `a = S["spread"]["ALONE"]`; score E1 to E8 and E12 as `None` ("not scored") when the summary is `None`.

Checked and sound here: the bootstrap (percentile, 2,000 draws, one generator seeded 17 used in a fixed order; with three datasets
the interval is the range of the three values, as the development record shows: +0.105 and +1.543 are ChickWeight's and DNase's
own advantages); the per-dataset advantage (recomputed for ChickWeight against ALONE: 0.078, 0.207, 0.031, mean 0.105, the table's +0.10);
`None` from a failed TOOL (dataset left out of the means, added to behind and to the denominator: case `tool_failed_one` prints
"2 : 1 of 3" and E1 "ahead in 2 of 3"); family detection (172 adopted terms in all my result files: the name contains "curves"
exactly when the kind is a family, 0 disagreements); E11b's "at least 3 cells"; the synthetic interval (paired by system, seeded by file index).

---

## 6. Anything else that would make a registered result wrong or unreproducible

### F16. The registered seeds 1771 1772 1773 give COVER and BLINDa one stream seed, and COVERlo and BLINDe another: two pairs of the six synthetic cells share inputs, windows, test points and the tool's shuffles
Severity: **wrong result** (E13 to E15 treat six cells as six draws; two of them are not separate draws).

`build16.streams`: lab streams get seed LAB+1+i, blind streams BLIND+b. With LAB = 1772 and BLIND = 1773: COVER 1773 = BLINDa 1773,
COVERlo 1777 = BLINDe 1777 (also SINGLE = BLINDb, BEYOND = BLINDd, not both registered). Witness `AUDIT/work/w_seeds.py`
(output `AUDIT/work/out_seeds.txt`), n = 60:
```
COVER vs BLINDa:   stream seeds 1773 1773 | Xtr identical True | Xin identical True | Xout identical True | ... kind draw identical False
     the control's shuffles (own) identical True, the twin's shuffles (perm) identical True
COVERlo vs BLINDe: stream seeds 1777 1777 | Xtr identical True | Xin identical True | Xout identical True | ... kind draw identical True
     the control's shuffles (own) identical True, the twin's shuffles (perm) identical True
COVER vs BEYOND:   stream seeds 1773 1776 | Xtr identical False ...
```
The laws and the noise differ (1 or 2 of 60 systems have the same clean law), the design does not. Smallest fix: seeds with gaps,
for instance `1771 1780 1800` (the script prints the resulting stream seeds: 1781..1786 and 1800..1804, no collision).

### F17. The shuffled control is not silent on large fleets: on made-up fleets of 300 subjects it adopts a term in about one run in three
Severity: **wrong result** in waiting for E9 ("at most 5% of all cells") and for the sentence "it should adopt nothing"; a design
matter, not a coding slip. Shown on made-up data only.

Witness `AUDIT/work/t_null_rate.py` (output `AUDIT/work/out_null_rate.txt`) and `AUDIT/work/t_null_rate2.py` (output
`AUDIT/work/out_null_rate2.txt`): NULLT rerun with only the tool's own seed changed:
```
many (300 subjects, N 4) spread 1: the control adopted a term in 6 of 16 tool seeds     many spread 2: 3 of 16
300 subjects, 8 observations (N 4): adopted in 4 of 12 | best candidate's cross-fitted evidence and its twin's, by seed: 9/4 18/8* 18/16 6/- 1/- 14/6* 2/- 24/8* 17/5* 2/- 10/10 17/10
300 subjects, 12 observations (N 5): adopted in 4 of 12 | 5/- 8/-1* 18/9* 4/- 12/13 4/- 13/6* 3/- 15/16 27/0* 7/16 3/-
100 subjects (N 4): 0 of 12 | -2 2 -1 -3 1 0 3 -0 1 1 1 -0      40 subjects: 0 of 12      ChickWeight (49): 0 of 16      Theoph (12): 0 of 16      factor49 (12): 0 of 16
```
(Each pair is the best shuffled candidate's cross-fitted evidence / its twin's; `*` = adopted; `-` = under the threshold, no twin weighed.)
17 of 56 runs at 300 subjects, 0 of 72 at 12 to 100. At 300 subjects the best shuffled candidate cleared the threshold of 7.09 in
15 of 24 runs (evidence 8 to 27; at 40 and 100 subjects it stayed between -3 and +3), and in 8 of those 15 it also beat its twin,
a second shuffle of the same rows, by the threshold. (In the single registered runs of my odd files the control adopted in 2 of 104
cells: `many` spread 1 and `factor49` spread 2.) Suspected, not shown: shuffled rows keep fleet-wide structure that a term with
learned usage can describe, its evidence and the scatter between two shuffles grow with the number of subjects while the threshold
is fixed; and the same scatter touches the tool's own adoptions on fleets of that size.
No small fix. At least: report E9 by fleet size, and say in PREREG 7 that the control was only seen silent up to about 100 subjects.

### F18. `run17.sh` reports FREEZE-FAIL when the output folder is given as a relative path from another directory
Severity: **crash** (fails closed, before anything runs).

Line 8 redirects to `"$O/freeze_check.txt"` after `cd "$HERE"`. Witness in a mock tree `AUDIT/work/lab/` (output `AUDIT/work/out_run17.txt`):
`cd lab/t && bash ../arc17/run17.sh nopool.csv data out` -> "out/freeze_check.txt: No such file or directory / FREEZE-FAIL"; with
the absolute path the two checks pass ("run17.sh: OK", "x: OK"). Fix: `O="$(mkdir -p "$3" && cd "$3" && pwd)"` (same for DATA and POOL).

---

## Checked and found correct (one line each, with the check)

- **No held-out outcome reaches anything.** `AUDIT/work/t_leak_yte.py` (`AUDIT/work/out_leak_yte.txt`): raw held-out outcomes of every subject
  changed (by up to 283 fleet spreads) in 10 development cells; `Xtr, ytr, Xte`, the scoring mask, the noise floor, all 310 calls of `run()`
  (main fits and CV refits: predictions and adopted terms, bitwise), the CV scores and the picks are identical; only the errors move
  (TOOL 1.201 -> 9.695 ...). Positive control: one training value moved by 0.05 moves predictions by 0.010 to 0.024.
- **Cross-fitting keeps the weighed systems out of the shape, the usage and the classical start.** `AUDIT/work/t_crossfit.py`
  (`AUDIT/work/out_crossfit.txt`): with the weighed systems' rows of `pre, den, om, Bx` replaced by noise, `fit()`, `usage()` and
  `mean_start()` on the training fold move by 0 (<= 9e-16) for k = 1, 2, 3, switches off and on, three datasets. The one thing learned
  from all systems is the mixture's shares (`cls`, `size`): changing one weighed system's outcomes in the fleet itself moves
  the fold's shape by 8e-06 to 8.5e-02 of its size (a whole fold's: 5e-06 to 4.9e-01), and by 0 (<= 9e-16) once the shares are held
  fixed. The shares are a handful of fleet-wide numbers and PREREG 3 does not say they are cross-fitted; worth one sentence there.
- **SMOOTH is the model its docstring writes, computed correctly.** `AUDIT/work/t_smooth.py` (`AUDIT/work/out_smooth.txt`): own basis and
  penalty, the whole fleet as one dense system, predictions from Henderson's mixed-model equations, likelihood from the dense nN x nN
  covariance; six made-up fleets and twelve development cells: same (r1, r2) picked every time, predictions equal to 9e-12 / 3e-11.
  Two other readings of "the fleet's likelihood" (penalty kept in the criterion; fleet curve integrated out) pick differently in
  3 and 5 of the 12 cells and are then worse for SMOOTH in 2 of 3 and 4 of 5 (for instance Theoph spread 2: 1.6011 against 0.9182),
  so the reading coded is not the one that handicaps SMOOTH.
- **`weigh()` scalar path = matrix path = definition.** `AUDIT/work/t_weigh.py` (`AUDIT/work/out_weigh.txt`): 4 fleets (1, 2, 3 inputs), k = 1, 2, 3,
  default and learned usage: fast path against the matrix path <= 5e-14; against a per-system, per-model marginal likelihood built
  from the covariance itself <= 1e-10 (evidence), <= 2e-12 (coefficient mean and variance).
- **Forms set what PREREG states.** `AUDIT/work/t_forms.py` (`AUDIT/work/out_forms.txt`): ALONE no grow, switches off; OLD curve only, off;
  TOOLC curve only, both on; TOOL and NULLT curve + families of 2 and 3, both on, NULLT with `null=True`; the classical start enters only
  the k = 1 fit; T = 7.0901 = log(1200); folds 4; 24 knots; seed [cell seed, 17], distinct from the window generator [seed, 0 or 1].
  LINE equals `numpy.polyfit` to 2e-14; ALONE equals the bare per-system model exactly.
- **Development record reproduces.** Work copy of `pool17.py` (emptied exclusion list) + frozen `analyse17.py` on the four development
  files: output identical, line for line, to `arc17/dev/real_dev.txt` (`AUDIT/work/pool_dev/analysis.txt`).
- **Exclusion works.** Frozen `pool17.py` with the frozen `excluded.json` on renamed copies of the four files: all "a development dataset,
  by content"; `theoph` and ` CO2 ` "by name" (`AUDIT/work/pool_excl/res/pool.json`).
- **Mechanical rules of 4.2 and 4.3** as coded match the text on: 8-subject minimum, N + 2 observations at N + 2 distinct inputs, outcome
  that varies, the N rule at medians 7, 9.5, 10, thinning to 60, draw-down to 300, first-N shared windows, three spread draws,
  log rule at exactly 50, scaling by window mean and spread, scoring strictly outside the window (`AUDIT/work/out_odd_summary.txt`).
- **Expectations E1 to E15**: signs, thresholds, cells and all sixteen probabilities in `analyse17.py` match section 6 (read line by line;
  sum 9.65; the dev record's 7.15 for twelve). Mismatches are only the edge cases in F7, F8, F11, F14, F15.
- **Synthetic runner**: streams, modes, n = 400, seeds, arms and switches in `run17.sh` / `syn17.py` match section 5 (apart from F6, F16);
  hit = within 0.25 of the clean value, outside points only.
- **Reproducibility**: results of a file run alone and inside the pool with 2 or 3 forked workers are identical apart from the `sec`
  timings (11 files compared); shuffling the rows of a file changes nothing; no unseeded generator in `arc17/`; no bytecode written.

## Could not check

- `FREEZE.sha256`: absent from `arc17/` (expected before the freeze) and from `arc16/` in this copy, so `run17.sh` as given stops at its
  first line of checks; whether `arc16`'s list covers `arc16/blind/` and the `arc15` files that `syn17.py` imports (`tool15.py`,
  `build15.py`) could not be seen. `run17.sh` itself checks no list in `arc15/`.
- The fetch path of `pool17.py` (no network by instruction; see the one accidental request at the top).
- The synthetic world at n = 400, and five of its six streams at any size: only COVER spread at n = 80 was run (twice, about 4 minutes each).
- SMOOTH against mgcv itself (no R here): F3 rests on the model's own likelihood, not on a comparison with the package.
- Behaviour on another BLAS build or machine (discrete decisions near a threshold could differ; not testable here).
- F17 on real data: all three development datasets have at most 49 subjects.
