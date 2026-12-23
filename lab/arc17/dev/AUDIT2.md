# ARC-17: the second audit before the freeze (of the repairs)

The report of a second fresh assistant instance. It was given the staged files after the repairs of the first audit,
the first audit's report and scripts, and `AUDIT_RESPONSE.md` as it then stood (its first part), and was asked to break
each repair and to check the registration text against the code. It is reproduced as returned. Its scripts and outputs
(`AUDIT/work/...`) stayed in the folder it worked in and are not in this repository; the output lines it quotes are the
witnesses. What was done about each finding is in the second part of `AUDIT_RESPONSE.md`. The files it audited are in
`preaudit2/`.

One thing in it is my error and not the code's: the pool-file header it calls "the header in my brief" was a wrong
header in my instructions to it. The code read the header its own first lines describe.

---

# ARC-17 second audit (of the repairs made after AUDIT.md)

Scope: `real17.py`, `pool17.py`, `analyse17.py`, `run17.sh`, `PREREG.md` as they stand, against `dev/preaudit/` and `dev/AUDIT_RESPONSE.md`.
All scripts and outputs are in this folder (`AUDIT/work/`). Nothing outside AUDIT was read; no network was used; every pool run
had `subprocess.run` replaced by a function that raises, so no fetch was possible.

Severity scale: wrong result / unfair comparison / crash or hang / text does not match code / cosmetic.

## Summary

Nine findings: 1 unfair comparison (S1), 1 wrong result (S2; S6b is a second, conditional on a malformed pool file), 1 crash (S6a), 3 text does not match code (S3, S4, S5), 3 cosmetic (S7, S8, S9).
No repair was found to leak: F1, F3, F4, F7, F8, F9, F13, F14, F15, F18 do what AUDIT_RESPONSE claims, within the limits named in S2 (F12), S3 (F4), S4 (F3), S7 (F9), S8 (F11).
The development record reproduces line for line.

Most important:
1. S1: the outside chooser scores the adjacent observation. On a made-up fleet seen at 24 and 60 observations per subject it took ALONE or LINE in 5 of 6 cells, at 1.3 to 6.8 times the best classical error
   (on a second made-up shape it kept to pooled forms), so "against CV" (E4, E4b, E17, E17b, E18) can flatter the tool on long series: +1.50 against CV where it is +0.20 against the best classical form.
2. S2: `sd > 0` is not a test for a constant window; with the constant 0.1 or 0.3 the shared cell runs on errors of 1e16 and is counted as a level dataset and as control cells.
3. S3: SCALE reaches the 20,000-sweep cap with its criterion still falling (and still falling after a million sweeps); nothing in the result file records it.

## Findings

### S1. The outside chooser scores one step beyond a window; on series longer than the development ones it takes the per-subject forms, and the comparison "against CV" (E4, E4b, E17, E17b, E18, FALLBACK) then flatters the tool
Severity: **unfair comparison** (a property of the registered design that the F1 repair leaves in place; not a coding error).

The repaired chooser refits each form on N - 1 points and scores it on the held-back end, which is the *adjacent* observation. The cell
scores everything outside the window. With 11 to 16 observations per subject (the development datasets) the two tasks are close. With
more observations per subject the end is a small step away, per-subject extrapolation wins that step, and the chooser takes ALONE or LINE
although the pooled forms are far better outside the window. Nothing in PREREG (4.4, 6, 7) says so, and E4/E4b are read as "behind / level
with / ahead of classical partial pooling".

Witness 1, `t2_dense.py` -> `out_dense.txt` (40 subjects, a level and a size per subject on one curve, noise 0.1; the same fleet seen at
12, 24, 60 inputs per subject; classical forms only):
```
sine m 12 spread 1: N 5, CV took SCALEF (error 0.577); best classical MEAN 0.457; log(CV / best) +0.23
sine m 24 spread 1: N 5, CV took ALONE (error 1.413); best classical MEANF 0.520; log(CV / best) +1.00 | errors: ALONE 1.413 LINE 3.764 MEAN 0.527 MEANF 0.520 SCALE 0.587 SCALEF 0.583 SMOOTH 1.321 | chooser's scores at the held-back ends: ALONE 0.207 LINE 0.208 MEAN 0.331 MEANF 0.332 SCALE 0.304 SCALEF 0.304 SMOOTH 0.246
sine m 24 spread 2: N 5, CV took ALONE (error 1.712); best classical SCALEF 0.649; log(CV / best) +0.97
sine m 24 spread 3: N 5, CV took LINE (error 3.670); best classical MEANF 0.538; log(CV / best) +1.92
sine m 60 spread 1: N 5, CV took ALONE (error 1.276); best classical MEANF 0.712; log(CV / best) +0.58
sine m 60 spread 2: N 5, CV took ALONE (error 1.255); best classical MEAN 0.965; log(CV / best) +0.26
growth m 24 spread 1: N 5, CV took SMOOTH (error 0.623); best classical SCALEF 0.319; log(CV / best) +0.67
```
Counts over the 9 cells of each shape: on the sine fleet CV took ALONE or LINE in 0 of 3 cells at m = 12 and in 5 of 6 at m = 24 and 60 (log(CV / best) +0.26 to +1.92); on the "growth" fleet
(a tanh curve) it took a pooled form in 9 of 9 cells, within +0.02 of the best classical form in 7 and at +0.26 and +0.67 in the other two. So the effect is shown on one made-up shape of two,
not on real data: the development datasets have 11 to 16 observations per subject and cannot show it.

Witness 2, `t2_big.py big` -> `out_big.txt` (320 subjects of 75 observations, 300 x 60 after the rule, every form, one spread cell):
```
errors: {'ALONE': 1.147, 'LINE': 4.243, 'MEAN': 0.632, 'MEANF': 0.632, 'SCALE': 0.595, 'SCALEF': 0.595, 'SMOOTH': 0.772, 'OLD': 0.584, 'TOOLC': 0.354, 'TOOL': 0.354, 'NULLT': 1.147, 'CV': 1.147, 'CVALL': 0.354} | failed: [] | CV took ALONE
```
Advantage of the tool there: against CV log(1.147 / 0.354) = +1.18; against the best classical form log(0.595 / 0.354) = +0.52. More than half of
the figure E4 would record for this cell is the chooser's own loss, not the tool's gain. One such dataset among eight moves the mean against CV
by about +0.08 for that reason alone; E18 (more subjects, more advantage against CV) and E17/E17b inherit it.

Witness 3, `t2_dense_tool.py` -> `out_dense_tool24.txt`, `out_dense_tool12.txt` (the 40-subject "sine" fleet of witness 1, every form):
```
== sine m 24 spread 1: TOOL 0.407, CV took ALONE 1.413, best classical 0.520, CVALL took TOOLC | advantage of the tool against CV +1.24, against BESTC +0.24
== sine m 24 spread 2: TOOL 0.394, CV took ALONE 1.712, best classical 0.649, CVALL took TOOLC | advantage of the tool against CV +1.47, against BESTC +0.50
== sine m 24 spread 3: TOOL 0.622, CV took LINE 3.670, best classical 0.538, CVALL took TOOLC | advantage of the tool against CV +1.78, against BESTC -0.14
== sine m 12 spread 1: TOOL 0.235, CV took SCALEF 0.577, best classical 0.457, CVALL took TOOLC | advantage of the tool against CV +0.90, against BESTC +0.66
```
At 24 observations per subject the dataset's advantage against CV is +1.50 and against the best classical form +0.20; in the third cell the tool is behind
the best classical form and "ahead of CV" by +1.78. (These fleets are made up and the tool happens to do well on them; the point is the gap between the two columns.)

Smallest fix I can see: none in code without changing the registered chooser. In text: say in 4.4 and 7 that the chooser predicts the adjacent
observation and that on long series it tends to the per-subject forms; register the reading of E4/E4b together with BESTC and SMOOTH (E6, E7
already exist) and report log(CV's error / BESTC's error) per dataset beside the advantage against CV, so that a positive E4 figure made by a
weak chooser can be told from one made by the tool. A code alternative (changes the chooser): hold back the outer point *and* thin each
window, or score the refits on both ends at a distance.

### S2. F12 repair is incomplete: a window that is the same non-representable constant for every subject does not "fail with a stated reason"; the cell runs on errors of 1e16 and is counted
Severity: **wrong result** (shared cells: the shared table and the denominators of E9; silent).

`fleet()` guards with `if not sd > 0`. The spread of a constant array is exactly zero only if the computed mean rounds back to the constant.
For 0, or an integer, it does (the first auditor's file used 0). For 0.1 with 12 x 4 or 11 x 5 window values, or 0.3 with 49 x 5, the mean is one
unit in the last place off, `sd` is about 1e-17, the guard passes, and every held-out outcome is divided by 1e-17.
Witness `t2_const.py` -> `out_const.txt` (every subject's first N outcomes are the constant, the rest vary):
```
== zero: constant 0, 12 subjects, N 4: cells_failed [['shared', 1, "ValueError('the outcome does not vary in the windows')"]]; shared cell LOST (as the repair says)
== tenth_12x4: constant 0.1, 12 subjects, N 4: cells_failed None; shared cell RAN: ALONE 4.042461399066751e+16, MEAN 4.042461399066751e+16, SMOOTH 4.042461399066751e+16, TOOL 4.042461399066751e+16, CV None; CV picked None; noise floor 0.03; ends' floors []
== tenth_11x5: constant 0.1, 11 subjects, N 5: cells_failed None; shared cell RAN: ALONE 1.5870546500163926e+16, ...
== p3_49x5: constant 0.3, 49 subjects, N 5: cells_failed None; shared cell RAN: ALONE 7620170938982143.0, MEAN 7620170938982142.0, SMOOTH 7620170938982143.0, TOOL 7620170938982143.0, CV None
```
`analyse17.py` on the four results (`t2_const_an.py`): the three garbage cells are three datasets "level" with every rival, and three cells in which
the control "ran":
```
shared cells, over datasets: mean advantage [interval from resampling datasets], datasets with the tool ahead : behind : level
   TOOL against ALONE    +0.000 [+0.000, +0.000]   0 : 0 : 3   of 3
   TOOL against MEAN     -0.000 [-0.000, +0.000]   0 : 0 : 3   of 3
cells: 12 spread, 3 shared. The shuffled control adopted a term in 2 of the 15 where it ran (by subjects kept: under 100 2 of 15, ...
```
(The chooser's guard `sj > 0` happened to be exactly zero in these three, so CV failed by rule; it has the same weakness.)
Smallest fix: test the range, which is exact: `if not np.ptp(ytr) > 0` in `fleet()`, and `np.ptp(ya) > 0` for the held-back ends in `cell()`.

### S3. SCALE is not always "run to its fit": the cap of 20,000 sweeps is reached with the criterion still falling, the stop rule can fire while held-out predictions still move, and nothing records either
Severity: **text does not match code** (AUDIT_RESPONSE F4: "They now run to it"; PREREG 2 item 3). Effect on the development figures: none at three decimals.

`t2_scale.py` -> `out_scale.txt`: on the twelve development cells the full fits stop after 146 to 1,011 sweeps, the criterion
sum (y - a_i - b_i m)^2 + c'(Om + 1e-6 I)c + sum [1e-6 a_i^2 + 0.3 (b_i - 1)^2] never rises in a sweep (so the loop is a descent on that
criterion; the text names no criterion), and MEAN equals a dense joint solve to 4.5e-11. But:
```
Theoph shared 1: ... SCALE: ... sweeps to 1e-9: 157; ... rmse at 1e-9 13.145862, at 1e-13 (200000 sweeps, last move 2e-11) 13.146254; max |prediction difference| held-out 1.2e-03
DNase shared 1: ... sweeps to 1e-9: 164; ... rmse at 1e-9 8.621806, at 1e-13 (200000 sweeps, last move 1e-12) 8.621775; max |prediction difference| held-out 5.5e-05
```
(the rule looks at fitted values inside the windows; outside them the curve is still drifting when it fires), and on the first auditor's
made-up files (`t2_big.py odd` -> `out_odd_scale.txt`, `t2_cap.py` -> `out_cap.txt`):
```
ties8.csv subjects 10 N 5 SCALE sweeps (full fit, two refits) per cell: [2, 2, 2, 2306, 7712, 1927, 4369, 17833, 3848, 1776, 1566, 1703]
zeros.csv subjects 12 N 5 SCALE sweeps (full fit, two refits) per cell: [30, 18, 20000, 37, 55, 45, 71, 153, 61, 38, 63, 44]
cap 20000: sweeps used 20000, last move 1.1e-08, criterion 3.664865451, ... this end's part of the chooser's score for SCALE 0.986489
cap 200000: sweeps used 200000, last move 1.0e-08, criterion 3.615016246, max |prediction - prediction at cap 20000| 6.29e-03 (own units), this end's part of the chooser's score for SCALE 0.991371
cap 1000000: sweeps used 1000000, last move 7.1e-09, criterion 3.456801451, max |prediction - prediction at cap 20000| 2.84e-02 (own units), this end's part of the chooser's score for SCALE 1.008299
```
At the cap the criterion is still falling (3.6649, then 3.6150 at 200,000 sweeps, 3.4568 at a million, each sweep still moving the fit by 1e-8): in this refit
SCALE has no fit that the loop reaches, and the chooser's score of SCALE (0.986, 0.991, 1.008) is set by the cap.
The result file does not say how many sweeps a fit used. Smallest fix: return the sweep count and the last move from `pooled_curve` and store them
in the form's record (as SMOOTH stores its spreads), so the results can name every fit that stopped at the cap; in the text, name the criterion.

### S4. SMOOTH's criterion is not "maximum likelihood" of the model whose best linear unbiased predictions it returns
Severity: **text does not match code** (PREREG 4.4 "profile likelihood (maximum likelihood, not restricted)", section 7). The code is internally correct.

`t2_smooth.py` (own basis, own penalty, the fleet as one dense nN x nN system; predictions as conditional means with the fleet curve integrated out,
a different route from the code's) -> `out_smooth_made.txt`, `out_smooth_dev.txt`. The code's predictions equal the dense conditional means
of the model "fleet curve ~ N(0, v (Om + 1e-6 I)^-1)" at the picked spreads to 5.5e-10 or better in 11 of 11 fleets, and the code's pick is the
dense argmax of the code's own criterion in 11 of 11. That criterion is the Gaussian log-likelihood with the fleet curve plugged in at its
penalised estimate and the penalty left out. It is neither the likelihood of that model (curve integrated out) nor of the model with a free curve:
```
Theoph spread 2: code picks (s, r1, r2) = (0.1, 0.1, 0.01); ... | dense argmax: code-criterion (0.1, 0.1, 0.01), marginal ML (0.1, 0.0, 0.1), fixed-curve ML (1.0, 0.0, 0.0) | rmse outside: at code's pick 0.7164, at marginal-ML pick 0.8149
Theoph spread 3: code picks (1.0, 0.0, 0.0); ... marginal ML (1.0, 0.0, 0.01), fixed-curve ML (1.0, 0.0, 0.0) | rmse outside: at code's pick 1.2438, at marginal-ML pick 1.2407
DNase spread 3: code picks (1.0, 1.0, 0.01); ... marginal ML (0.1, 10.0, 0.1), fixed-curve ML (0.1, 10.0, 0.1) | rmse outside: at code's pick 0.0950, at marginal-ML pick 0.1462
made-up fleet 1 (n 12, N 4, true spreads (100.0, 0.0, 1.0), noise 0.05): code picks (100.0, 0.0, 0.0); ... marginal ML (100.0, 0.0, 10.0) ... | rmse outside: at code's pick 0.1079, at marginal-ML pick 0.4824
made-up fleet 3 (n 60, N 4, true spreads (10000.0, 100.0, 10.0), noise 0.02): code picks (10000.0, 100.0, 1.0); ... marginal ML (10000.0, 0.0, 10.0), fixed-curve ML (10000.0, 10.0, 10.0) | rmse outside: at code's pick 0.2953, at marginal-ML pick 0.2620
```
Marginal maximum likelihood picks other spreads in 3 of 7 development cells and 3 of 4 made-up fleets (SMOOTH then worse in 2 of 3 and 2 of 3),
so the coded reading does not handicap SMOOTH on what I ran; the sentence is what is wrong. Smallest fix: in 4.4, "chosen by the Gaussian
likelihood of the windows with the fleet curve held at its penalised estimate (a plug-in criterion; not the marginal likelihood of the mixed model)".

### S5. E17b is the difference of two means, which is the registered quantity only when CV and CVALL have values in the same cells
Severity: **text does not match code** (reachable only when every classical form fails its refit in a cell and a tool form does not; I did not see that happen).

`analyse17.py` line 149 takes `mean("CV") - mean("CVALL")`. PREREG E17b is the mean of log(CV's error / CVALL's error). Witness `t2_analyse.py`, cases c2 and c2b
(`out_analyse.txt`; CV made to fail in one, then in every, spread cell of one dataset of eight, CVALL keeping TOOLC there):
```
E17b as analyse17 computes it (mean advantage against CV minus mean advantage against CVALL): -0.050145; as the text defines it (...cells where both ran): -0.030120
E17b as analyse17 computes it: -0.116897 over 7 and 8 datasets; as the text defines it: -0.103221
```
Smallest fix: `summary([adv(by_spread, "CV", "CVALL")[0] ...])`, exactly as FALLBACK against CV is already computed.

### S6. `pool17.py` does not check the pool file: the header given in my brief stops the run, and a repeated order number silently removes a candidate that was run
Severity: **crash** (a) and **wrong result** (b), both only with a pool file that differs from what the code expects.

`t2_pool.py` -> `out_pool.txt` (made-up files, all present, fetch replaced by an exception):
```
== brief_header: pool17.main raised KeyError('order') ...          (header chooser,package,item,subject,input,outcome, as my instructions describe a pool file)
== duplicate_order: 3 candidates in the pool file, 3 rows in pool.json
    order '1', item 'B', id 'id', status 'in', detail None
    order '1', item 'B', id 'id', status 'in', detail None
    order '2', item 'C', id 'id', status 'in', detail None           (candidate A was run, its result file exists, and it is in no row; B is analysed twice)
== order_blank: pool17.main raised ValueError("invalid literal for int() with base 10: ''") ...
```
`pool17.py` reads `order,chooser,package,item,id,x,y` (its docstring). PREREG 4.1 and 8 do not give the header. If `pool.csv` is built with the header
of my brief, `run17.sh` ends at POOL-FAIL before any fetch. Smallest fix: at the top of `pool17.main`, require exactly the seven columns and distinct
integer orders, and stop with a message otherwise; write the header into PREREG 8, step 2.

### S7. A candidate found not eligible inside the harness still takes its item name and its content
Severity: **cosmetic** (the code does what 4.1 says, "the first that reaches the harness"; the consequence is not stated). The F9 repair is otherwise as claimed.
```
== blocked_by_ineligible: 2 candidates in the pool file, 2 rows in pool.json
    order '1', item 'A', id 'grp', status 'not eligible', detail '3 subjects with at least 7 observations at 7 distinct x; 8 are needed'
    order '2', item 'A', id 'id', status 'dropped', detail 'an earlier candidate with this item name reached the harness'
```
A dataset first named with a subject column that leaves too few subjects is lost to every later chooser who names it correctly (by name, and by content
whenever the same input and outcome columns are named). Fix: one sentence in 4.2, or take the name and the content only when the candidate is "in".

### S8. `run17.sh` checks that the data folder is empty, not the output folder: one stale synthetic file there and E13 to E15 are "not scored"
Severity: **cosmetic**. `runtest/` (a copy of `run17.sh` beside stub scripts, no fetch possible), case T3, and `t2_const_an.py stale` with the real `analyse17.py`:
```
STUB analyse17 .../rel/out3 synthetic files seen: ['BEYOND_spread.json', 'BLINDa_spread.json', 'BLINDe_spread.json', 'COVER_spread.json', 'COVER_spread_n80.json', 'COVERlo_spread.json', 'SINGLE_shared.json']
   E13  not scored p = 0.45  synthetic: TOOL - OLD at least -0.03 in every stream and mode: not scored: 7 of 6 synthetic results
```
Fix: refuse an output folder that is not empty, or let `analyse17.py` read the six registered names.

### S9. Small points of text against code
Severity: **cosmetic**.
- 4.2 "plain numbers": `float()` also reads digits of other scripts. `out_pool.txt`: the cells `'１２'` and `'٣'` are read as 12.0 and 3.0 (with `' 12 '`, `'+3'`, `'1.'`, `'.5'`,
  `'1e2'`, `'-0'`); `'1_000'`, `'nan'`, `'inf'`, `'0x10'`, `'1,5'` are skipped. Subject cells `' NA'`, `'na'`, `'NaN'`, `'N/A'`, `'<NA>'` are subjects; `'1'`, `'01'`, `'1.0'` are three subjects.
- 4.2 "Content is the set of (input, outcome) pairs": the code hashes the sorted list with repeats, to nine significant digits.
- 4.5: BESTC is the best of the classical forms *that ran*; when one of the seven fails in a cell the BESTC figure is not marked (the rule "the table marks it" covers the failed form's own column only).
- E18's message when it cannot be scored for a reason other than the count (all datasets the same size) still reads "fewer than 6 datasets".
- Section 7 says "predictions equal to twelve decimals", AUDIT_RESPONSE says 1e-13, for the same check.

- 4.2 says "A candidate that loses spread cells to errors is a harness failure (4.5)". The code, like 4.5, makes it one only when fewer than two spread cells are left
  (`t2_misc.py` -> `out_misc.txt`: `one spread cell lost by an error: {'status': 'in', ..., 'spread_cells': 2, ...}`; two lost: `'harness failed'`). A dataset "in" on two cells has its mean
  over two cells and its lost cell outside the denominators of E10 and E11.

## Checked by computation and found correct

- **Development record.** `dev_regen.py cur` (pool17.fit on the four files, fetch disabled) + `analyse17.py`: 12 of 12 per-cell lines of `dev/real_dev.txt` identical apart from timings, 63 of 63
  non-empty analysis lines identical (`cmp_dev.py`). The table "after the repairs" of AUDIT_RESPONSE: 9 of 9 figures follow; by dataset against CV -0.19, -0.16, -0.24.
- **"As audited" column.** Preaudit `real17.py` rerun (`dev_regen.py pre`) + analysis: 9 of 9 figures (+0.797, -0.055, -0.153, -0.001, -0.013, -0.225, -0.096, +0.382, +0.177); by dataset +0.10, +0.28, -0.42.
- **Section 2 counts** (`cmp_pre.py`, `t2_f1_alone.py`): SMOOTH's error fell in 11 of 12 cells; MEAN's rose in 9 of 12 and SCALE's in 9 of 12; TOOL, TOOLC, OLD, NULLT, LINE unchanged in 12 of 12
  (ALONE by at most 3.8e-05, the extra step); F1 alone on the preaudit harness changes CV's pick in 2 of 12 cells, both to a lower error (2.4116 -> 1.7392, 2.6653 -> 0.9178).
  With all repairs CV's pick differs from the preaudit pick in 7 of 12 cells.
- **F1, no path from a held-back end to its refit.** `t2_f1_leak.py` (Theoph spread 2; the first end of every window moved by up to 9 fleet spreads; 10 forms): the refit's training outcomes
  move by 4.4e-16, its noise floor and adopted terms not at all, its predictions by at most 3.9e-14; positive control (the refit that keeps that end) 1.35. All forms are scored on the same two
  points per subject in fleet units (read; `cell()` lines 175 to 199).
- **No held-out outcome reaches a fit, a chooser score, a pick or a noise floor** (current code, `t2_misc.py` 2: Theoph spread 2, all held-out outcomes moved by 5 spreads; bitwise equal).
- **F3, SMOOTH as coded.** Pick = dense argmax of the same criterion over all 729 grid points in 11 of 11 fleets (7 development cells, 4 made-up fleets drawn from the model with known spreads;
  on the 40- and 60-subject fleets two of three spreads recovered exactly and the third one grid step off); predictions = dense conditional means to 5.5e-10. Grid ends (`t2_corner.py`):
  e'V^-1 e and log det V at 20 grid points with a spread of 1e6, in 4 cells, against exact rational arithmetic: relative error at most 4.8e-10, log-likelihood within 1.2e-08; cond(V) up to 4.8e+07;
  the 1e-12 clamp never active. The likelihood is compared across grid points with the same data and constants (read).
- **F4, MEAN** equals a dense joint least-squares solve over curve and levels to 4.5e-11 (12 cells). **SCALE**: the copied loop equals the code (0e+00); its criterion never rises (12 cells).
- **F7, F8, F14, F15, and E1 to E18 as coded** (`t2_analyse.py`, 8 crafted folders from the regenerated development results: plain; TOOL failed in a cell; rival failed in one cell and in every cell;
  control failed; two harness failures; TOOL failed everywhere; only a harness failure; nothing in; exact 5% and 10% bounds; differences of 5e-7): every count (n, ahead, behind, level, of), every mean
  (26 rows per folder) and 19 verdicts per folder agree with an independent recomputation written from 4.5 and 6; exit 0 in all. The only disagreement in value is S5.
- **Inclusive percentage bounds** of E1, E9, E9b, E10, E11 in binary floating point against exact fractions: no wrong verdict for any count and any total up to 400 (`t2_bounds.py`).
- **Probabilities**: the 22 in `analyse17.PROB` equal the table of section 6; sum 11.82. Threshold log(1200) = 7.09.
- **A tool form that adopts nothing equals ALONE exactly**: 65 of 65 such form-cells bitwise equal, error and per-subject errors (`t2_misc.py` 1).
- **F9/F13/F12 as far as claimed**: an item name is taken only at the harness; `1_000`, `nan`, `inf` are skipped; a zero first window loses the shared cell and the spread cells run; a chooser with
  nothing to choose fails without an error. The four development signatures are in `excluded.json` (4 of 4).
- **`run17.sh`** (copy beside stubs, `runtest/`): relative paths from another directory and paths with spaces reach the pool runner absolute, six synthetic jobs and the analysis run, DONE;
  a data folder that is not empty and a missing pool file are refused with exit 2.
- **The changed classical code on the first auditor's 26 made-up files** (`t2_odd.py`, classical forms and CV only): 23 eligible, 91 cells ran, one lost by rule (zero first window);
  no failed form, no figure that is not finite, CV picked in every cell that ran (huge and tiny outcome scales, negative and log-scaled inputs, ties, 300 subjects, 8 subjects, thinned series).
- **Run time**: 300 subjects x 60 observations, one spread cell, every form and both choosers: 40 s, no failed form (SMOOTH 2.0 s + 3.5 s for its two refits, SCALE 0.2 + 0.5).

## Not checked

- `FREEZE.sha256` is absent from `arc17/` and `arc16/` in this copy, so the first two checks of `run17.sh` could not be run on the real lists. The fetch path of `pool17.py` (no network).
- The synthetic world, `fleet17.py`, `syn17.py` (out of scope). SMOOTH against the package it follows.
- Seen and not followed (the first audit's F17): on my 12-subject made-up fleets the shuffled control adopted a term in 2 of 15 cells (`made/zero spread 2: ... ALONE 2.145 ... NULLT 4.892 ... NULLT adopted f(x1)`;
  the second is the same fleet shifted by 0.1). PREREG 2 reports 0 of 72 on fleets of 12 to 100 subjects; E9 allows 5%.
