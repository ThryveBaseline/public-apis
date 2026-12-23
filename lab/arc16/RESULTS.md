# ARC-16 results: learning a law's shape from the fleet

Registered in `PREREG.md` and frozen, together with the seven blind authors' files, at commit 03d56142: before
the registered seeds were used and before any blind quantity was given to the tool. Run once with `run16.sh`
from that commit, with no overrides: 2 hours 53 minutes on four processes on 23 December 2026 (started at
10:38:38 UTC by the lab's session record; the run log's first line, the first step's exit, is at 10:39:37 and
its last at 13:31:28). The script verified both hash lists. Every step returned 0 (`results/run16_log.txt`),
the class table the run recomputed is the frozen one, the check log shows 10 of 10 checks passed, and nothing
was rerun.

**Twenty-four of the twenty-five expectations held and one failed. None was void.** That count needs ten
qualifications, and the first two change how the headline should be read.

- **One of the frozen statements about the order of events is wrong** (section 5, and `CORRECTIONS.md`). The
  outside author's four quantities were public in the shared channel three hours before the tool's snapshot was
  committed. The lab's account is that it had not read them; that rests on a record an outside reader cannot
  check. The blind results are therefore given three ways: every cohort (the registered verdict), the lab
  cohort alone, and the outside cohort alone.
- **E12b, one of the expectations that carry the experiment, holds only through that one author's one cell.**
  Registered: on blind laws the menu does not hold, of a kind one curve can hold, where the fleet covers the
  argument, the learner beats the menu by at least +0.10. Result: +0.110 on 10 cells. Nine of the cells are
  the lab cohort's and give +0.042 (a rough interval from the stored cell intervals is +0.005 to +0.080). The
  tenth is the outside author's and gives +0.608 [+0.513, +0.695]. On the lab cohort alone E12b would have
  failed.
- **E12a failed.** Running both ways of growing together was registered to beat the menu alone by +0.03 over
  the blind streams. It beat it by +0.014. Against the better of the two single ways in each stream and mode,
  both together are behind by 0.004 (section 6).
- **E8 held as registered, and its registered comparison leaves out one of the single arms.** It compared
  both ways together with the best of the two menu searches and NAME, and found them 0.011 ahead on the lab's
  streams. With the plain learner counted as a single arm too, both together are 0.004 behind (section 6).
- E1 to E10 and E13 are about laws this lab wrote, of forms chosen with the tool in view, and each had been
  seen to hold in a rehearsal on other seeds. They show that the instrument works and that the rehearsal
  repeats. Two held near an edge: E5c at +0.221 against +0.20, and E6a at 2 cells of 4 with 2 required.
- The blind test is E11 and E12. The class table, computed from the authors' formulas and frozen before the
  run, predicted where the learner would gain: +0.220 on the cells it marked as within one curve's reach and
  covered, +0.008 on the cells it marked beyond (+0.176 and +0.009 on the lab cohort alone). That prediction
  held in every reading. But only 8 of the 28 quantities are within one curve's reach, and 17 are beyond. On
  most of what the authors wrote, the learner adds nothing. And the same split predicts the menu's gain: on
  the cells within reach and covered the menu gained +0.173, and it gained +0.10 or more in 9 of the 12 where
  NAME did in 5. The class marks laws both ways find easy, not laws on which the learner is the better way.
- Within reach is not the same as reached. Of the 12 blind cells within reach and covered, the learner ended
  with the right curve, adopted by the middle of the stream, in 5 (gain +0.495); with the right curve adopted
  later in 2 (+0.120); and with no right curve in 5 (+0.026) (section 4).
- Cell by cell the learner is behind the menu more often than ahead: NAME is below SYM in 35 of the 56 blind
  cells and above it in 20 (the stored intervals exclude zero in 15 and 12). The pooled figures that put the
  two level come from a minority of cells with large gains (section 6).
- E12c, the menu keeping its lead on blind laws it holds, rests on 2 cells of one quantity, and that quantity
  repeats a form from the previous experiment's blind set.
- A cost the lab did not register an expectation for: where a law is in the menu and the fleet covers its
  argument, naming cost 0.059 on average over the lab's 22 such cells. That average is three cells of one
  stream and mode, which lost between 0.37 and 0.41 each; the other 19 average -0.003. Smaller losses with
  intervals below zero appear in a second stream and on one blind law (sections 3 and 5).

Six of the seven authors are fresh instances of the kind that wrote the tool.

All figures are on the second half of each stream (systems 301 to 600). A hit is a test point predicted within
0.25 of the clean response. "Outside" means test points outside the system's training window. A cell is one
kind of system with a missing term, in one stream, read in one window mode. "Mean over systems" weights each
cell by its number of systems. The classes are the frozen table's: a law is **in the menu** if a menu formula
agrees with it at 0.99 or more, and of class **curve** if one learned curve of one of the tool's arguments
holds 0.98 or more of it with the library taken out (**near** at 0.90, otherwise **beyond**). A cell is
**covered** if at least 0.6 of its outside test points have the argument inside the range the fleet's training
points span, and **not covered** at 0.2 or less. Every number below is from `results/score16.txt`,
`results/summary16.txt`, `results/recur16.txt`, `results/check16_log.txt`, `results/after16.txt`,
`results/audit16.txt` or `posthoc1/menu_out.txt` unless it is marked. An interval in square brackets is a
bootstrap interval over systems (2,000 draws, 2.5% to 97.5%) that the registered analysis computed for a
difference between two arms in one cell or group and stored; a "rough interval" combines such cell intervals
as if the cells were independent, and is not a bootstrap of the pooled mean.

Arms. BASE is the previous experiment's tool with no way to grow. INV is that tool as it was registered then:
every 100 systems it searches a menu of 698 families of formulas (2,701 members) and adopts a term whose
evidence, pooled over the fleet, passes 14.7. INV24 is the same with a wider first screen. **SYM** is the
better of INV and INV24 in each stream and mode, chosen after the fact, as registered; it stands for "the
menu". LEARN has no menu: it chooses an argument (one of 23 directions in the inputs and their logarithms)
and a multiplier (1 or one input), 89 hypotheses in all, and learns the function of that argument as a curve
through 24 knots, from the fleet. NAME is LEARN, and each held curve is compared with the menu; a formula
whose evidence passes the threshold, and is no more than 14.7 below the curve's own cross-fitted evidence,
stands in for the curve beyond the range the fleet has seen. The rule does not ask how closely the formula
agrees with the curve. ALL is NAME
with INV24's menu search beside it. LNULL is LEARN with every system's rows shuffled against its responses.
GIVEN has the right terms from the first system (the lab's streams only). ORC is told each system's exact form.

Three analyses were written after the outcome. `after16.py` and `audit16.py` do arithmetic on the stored
analysis and run nothing; the second prints the figures an audit of this file's draft asked for (section 9).
Post-hoc 1 (section 8) scores the menu a second way from the formulas; its expectations were committed before
it ran. None of the three changes a registered verdict.

## 1. Verdicts

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| E1 | The shuffled control adopts no curve in any stream and mode | 0 adoptions in 24; best evidence 8.5 against 14.7 | 0.85 | held |
| E2 | Nothing to learn (NONE): no curve adopted; LEARN, NAME and ALL within 0.03 of BASE | none adopted; largest difference 0.000 | 0.80 | held |
| E3 | The lab's cells of class curve: LEARN holds a curve that agrees with the true term (0.9) in 75% | 20 of 24 (18 required) | 0.80 | held |
| E4 | The same cells: LEARN - BASE inside the window at least +0.10 in 75% | 22 of 24 | 0.80 | held |
| E5a | Shared window, covered: LEARN - BASE at least +0.15 in 70% of cells | 6 of 7 (5 required) | 0.80 | held |
| E5b | Shared window, not covered: LEARN - BASE at most +0.15 | +0.110 on 5 cells | 0.70 | held |
| E5c | Shared window: the gain where covered exceeds the gain where not by +0.20 | +0.221 (+0.331 against +0.110) | 0.80 | held, near its bound |
| E5d | Windows spread: LEARN - BASE at least +0.08 in 70% of cells | 12 of 12 | 0.80 | held |
| E6a | Shared, not covered, law in the menu: the curve is named at the end, in half the cells | 2 of 4 (2 required) | 0.60 | held, at its bound |
| E6b | The same cells: NAME - LEARN at least +0.05 on average and +0.15 in the best cell | +0.219; +0.477 | 0.60 | held |
| E6c | Law not in the menu: naming does no harm (mean at least -0.02, no cell below -0.10) | -0.002; worst -0.026, on 18 cells | 0.75 | held |
| E7a | Law not in the menu, covered: LEARN - SYM at least +0.05 in 60% of cells | 8 of 9 (5 required) | 0.80 | held |
| E7b | The same cells: LEARN - SYM at least +0.15 | +0.352 | 0.80 | held |
| E7c | Law in the menu, not covered (shared): SYM - LEARN at least +0.10 | +0.273 on 4 cells | 0.75 | held |
| E7d | The same cells: naming does not close the gap (NAME - SYM at most 0) | -0.054 | 0.75 | held |
| E8 | ALL within 0.03 of the best of INV, INV24 and NAME in the 12 lab streams and modes, at most 3 exceptions | 2 exceptions; mean +0.011 | 0.65 | held |
| E9 | Laws no curve holds (BEYOND): LEARN - BASE at most +0.12 | -0.017 | 0.70 | held |
| E10 | Noise: LEARN - BASE at least +0.40 at noise 0.03 and +0.03 at noise 0.3 | +0.647; +0.104 (+0.329 at 0.1) | 0.75 | held |
| E13 | Kinds with no missing term: LEARN - BASE at least -0.04 on average, none below -0.12 | +0.013; worst -0.013 | 0.65 | held |
| E11a | Blind cells of class curve, covered: NAME - BASE at least +0.10 | +0.220 on 12 cells | 0.75 | held |
| E11b | Blind cells of class beyond: NAME - BASE at most +0.10 | +0.008 on 34 cells | 0.70 | held |
| E11c | The first exceeds the second by +0.05 | +0.212 | 0.80 | held |
| E12a | Blind streams, every system: ALL - SYM at least +0.03 | +0.014 | 0.70 | **failed** |
| E12b | Blind cells not in the menu, class curve, covered: NAME - SYM at least +0.10 | +0.110 on 10 cells; +0.042 on the lab cohort's 9 | 0.75 | held, through one cell |
| E12c | Blind cells in the menu: SYM - NAME at least +0.05 | +0.256 on 2 cells of one quantity | 0.70 | held |

The lab's priors add up to 18.55 of 25, and twenty-four held: 14.15 of 19 expected on the lab's own laws,
where all 19 held, and 4.40 of 6 expected on the blind laws, where 5 held. The priors were too low for
expectations that repeat a rehearsal. The lab reads that as the rehearsal having already told it most of what
its own streams could tell; the 19 share streams and seeds and are not 19 independent tests. The registration
said as much: "An expectation that holds here has passed a test of repetition, which is
weaker than a test of a prediction made blind."

## 2. The instrument

**Checks** (`results/check16_log.txt`), 10 of 10: the menu and the hypothesis list are the registered ones
(C1); the learner's evidence for a column equals the tool's own to 2.7e-13 (C2); a curve is linear between its
knots and constant beyond them (C3); with learning off the tool reproduces the stored BASE to 2.6e-07 on the
first 140 systems of COVER with windows spread (C4); where the control adopted nothing its predictions are
BASE's exactly (C5); a stream regenerated from its seed is identical (C6); the same 140 systems read alone by
NAME, across a search that adopted two curves, give the stored predictions to 2.7e-07 (C7); all 204 parts are
present (C8); a planted Gaussian bump of a difference of two inputs is learned as a function of that
difference, at 0.999 (C9); and on NONE nothing is adopted, with the tool's random generator distinct from the
stream's (C10, the defect of the previous experiment's post-hoc 4).

**The threshold.** The shuffled control adopted nothing in 144 searches; its best evidence in a stream and
mode was 8.5 at the largest and -0.7 at the median (`results/summary16.txt` prints -0.0, the upper of the two
middle values), against a threshold of 14.7. LEARN adopted 92 curves, NAME 94 and ALL 41, over 144 searches
each. The weakest adoptions had evidence 15.3, 15.0 and 15.1; the strongest candidates not adopted had 14.4,
14.5 and 14.1. So the control stays 6.2 below the line, and the line itself cuts through real candidates: some
curves were taken and some left within about half a unit of it. One seed per stream and mode; this is not an
estimate of how often an empty curve would be adopted.

**NONE.** With nothing to find, no arm adopted anything in either mode and every arm's predictions are BASE's.

## 3. The lab's laws

Hit rate outside the window on the systems that miss a term (systems; then each arm):

| stream, mode | n | BASE | SYM | LEARN | NAME | ALL | GIVEN | ORC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| COVER, shared | 156 | 0.239 | 0.485 | 0.514 | 0.550 | 0.556 | 0.574 | 0.772 |
| COVER, spread | 180 | 0.195 | 0.432 | 0.578 | 0.527 | 0.538 | 0.669 | 0.868 |
| SINGLE, shared | 167 | 0.077 | 0.395 | 0.165 | 0.401 | 0.410 | 0.598 | 0.743 |
| SINGLE, spread | 171 | 0.115 | 0.359 | 0.496 | 0.508 | 0.525 | 0.581 | 0.820 |
| COMPOSITE, shared | 176 | 0.139 | 0.293 | 0.481 | 0.481 | 0.499 | 0.558 | 0.756 |
| COMPOSITE, spread | 170 | 0.174 | 0.268 | 0.436 | 0.437 | 0.514 | 0.593 | 0.824 |
| BEYOND, shared | 165 | 0.098 | 0.124 | 0.065 | 0.065 | 0.073 | 0.495 | 0.773 |
| BEYOND, spread | 181 | 0.131 | 0.181 | 0.187 | 0.183 | 0.231 | 0.551 | 0.784 |
| COVERlo (noise 0.03), shared | 171 | 0.227 | 0.677 | 0.886 | 0.885 | 0.826 | 0.905 | 0.989 |
| COVERlo, spread | 182 | 0.225 | 0.629 | 0.859 | 0.560 | 0.792 | 0.905 | 0.984 |
| COVERhi (noise 0.3), shared | 162 | 0.146 | 0.232 | 0.260 | 0.263 | 0.262 | 0.278 | 0.473 |
| COVERhi, spread | 177 | 0.160 | 0.244 | 0.254 | 0.245 | 0.259 | 0.298 | 0.547 |

COVER holds laws that are functions of a ratio or a difference of two inputs, which a shared window covers.
SINGLE holds functions of one input, which a shared window does not cover. COMPOSITE holds arguments of three
inputs and a curve times an input. BEYOND holds four laws written to lie outside one curve's reach; the frozen
class table calls two of them beyond and two near (one curve holds 0.95 and 0.96 of those).

**Learning (E3, E4).** LEARN held a curve agreeing with the true term at 0.9 or more in 20 of 24 cells. The
four it did not: `exp_ratio` in COVER with a shared window (0.76), `ringdown_x3` in SINGLE with a shared window
(0.86), and `sat_sum` in COMPOSITE in both modes (0.07 and 0.08). Those figures are with the library taken
out, which is how E3 measures. With the library left in, the curve of `x1+x3` that LEARN held agrees with
`sat_sum`'s term at 0.95 and 0.99, and the cell gained +0.187 [+0.070, +0.321] and +0.120 [+0.047, +0.202]
over BASE: the curve mostly repeats what the library already says. The menu arm adopted a formula of the same
argument in both modes.

**Coverage (E5).** With a shared window the gain over BASE was +0.331 where the fleet covers the argument and
+0.110 where it does not. The difference, +0.221, is the expectation's point and it held, near its bound of
+0.20 (rough interval +0.16 to +0.28). In rehearsal on other seeds it was +0.360 (+0.434 against +0.074,
`rehearsal/score_lab.txt`). About three quarters of the shortfall is on the covered side, where `hill4_ratio`
in COVER gained only +0.047 [-0.082, +0.176]. The five uncovered cells gained +0.01, -0.04, +0.08, +0.32
(`ringdown_x3`) and +0.19 (`sat_sum`). In rehearsal the same five kinds gained +0.13, +0.05, +0.04, +0.26
and -0.06: a single uncovered cell moved by as much as 0.25 between seeds, which matters for an expectation
this near its bound on one seed. With windows spread every one of the 12 cells gained at least +0.08.

**Naming (E6).** In the four cells where the law is in the menu and the shared window does not cover its
argument, NAME held a formula at the end in two: `cos(3.28*x1)` and `x3*x3^-1.888`, where the class table's
best menu formulas for those laws are `cos(3.277*x1)` and `x3*x3^-1.981`. In those two, naming lifted the hit
rate by +0.48 and +0.36; in the other two it changed nothing (-0.02 and 0.00). Where the law is not in the
menu, naming did no harm on the lab's laws (-0.002 on 18 cells).

**What naming cost, and no expectation covered.** The registration had expectations for naming where the
law is in the menu and not covered, and where the law is not in the menu. It had none for laws in the menu
whose argument the fleet covers, where a name has nothing to add. Over the lab's 22 such cells NAME is 0.059
behind LEARN. That mean is three cells: in COVERlo with windows spread, `exp_ratio`, `sin_diff` and
`hill4_ratio` lose 0.404, 0.414 and 0.372. The other 19 lie between -0.082 and +0.145 and average -0.003.
Over every system that stream and mode fell from 0.853 to 0.662, -0.191 [-0.224, -0.159], the largest loss
between two arms at the level of a stream. Smaller losses of the same sign appear in COVER with windows
spread, -0.051 [-0.077, -0.027] on the kinds with a term (`sin_diff` -0.082 and `hill4_ratio` -0.079, both
intervals below zero), and on one blind law (section 5).

What the stored record shows about the three cells (`results/audit16.txt`, sections C and D; no intervention
tested any of it):

- In all three, NAME ends with a worse curve than LEARN: agreement with the true term 0.41, 0.97 and 0.93,
  where LEARN's curves are at 0.99, 1.00 and 1.00. The fourth law of that stream, `lorentz_diff`, has the same
  curve in both arms and the same score (0.893).
- All three lost inside the window as well, where no name is read: -0.069, -0.140 and -0.083, each interval
  below zero. So the loss is in the curves, not in what the names say beyond the fleet's range. One of the
  three names is the law's own formula (`sin(1.79*(x2-x3))`, taken at every search from system 200), and that
  cell lost as much as the others.
- The two arms part at the first search. NAME took names for two of its three curves at system 100, one of
  them for a curve whose own cross-fitted evidence was 2.1, under the threshold. At system 200 LEARN dropped
  that curve and adopted three more (of `x2-x3`, `x1/x2` and `x2/x3`, cross-fitted evidence 134.5, 109.5 and
  21.2), and at 300 it dropped its first curve of `x2/x3`. NAME adopted one curve at 200 (of `x2-x3`, 102.4),
  dropped nothing in the whole stream, and adopted a second curve of `x1/x2` only at system 600.
- Names came and went: one curve's formula was taken at searches 100, 300 and 600 and not at 200, 400 and
  500; another's at 200, 300 and 400 and not at 100, 500 and 600.
- The rule that takes a name has no floor on agreement. Over the run NAME took 120 names; 12 agreed with
  their curve below 0.8 and 40 below 0.9, and 8 were taken while the curve's own cross-fitted evidence was
  under the threshold.

The lab's reading is that a name can keep a weakly supported curve in the tool where the plain learner would
have replaced it, and that the damage is done by the curve that stays. It is a reading, not a finding.

**Two ways to grow (E7).** This is the experiment's two-by-two table on the lab's laws, and both halves held.
Where the law is not in the menu and the fleet covers its argument, LEARN is ahead of the menu by +0.352 (8 of
9 cells by +0.05 or more). Where the law is in the menu and the fleet does not cover its argument, the menu is
ahead of LEARN by +0.273, and naming narrows that gap to 0.054 without closing it (NAME - SYM by cell: -0.00,
-0.16, +0.14, -0.20; rough interval for the mean -0.10 to -0.01). By cell that second half is uneven: the menu
leads LEARN by 0.48 and 0.52 on two laws, by 0.20 on a third, and trails it by 0.16 on `ringdown_x3`.

**Limits (E9, E10, E13).** On BEYOND's two laws of class beyond (4 cells) LEARN changed nothing (-0.017, E9's
measure). Over all four of its laws LEARN lost with a shared window (-0.033 [-0.059, -0.008]) and gained with
windows spread (+0.056 [+0.030, +0.082]); the gain is on its two laws of class near (`tanh_mixed` +0.187
[+0.118, +0.256], `exp_x1x2sq` +0.054 [+0.010, +0.105]). Noise: the gain is +0.647 at noise 0.03, +0.329 at
0.1 and +0.104 at 0.3. On systems that need no new term LEARN cost nothing on average in the 8 streams and
modes E13 covers (+0.013; worst -0.013). Over all 22 streams and modes that have laws the mean is +0.011 and
the worst is COVERhi with windows spread, -0.028 [-0.063, +0.006]; inside the window COVERhi shows a small
cost in both modes (-0.034 [-0.058, -0.010] and -0.025 [-0.050, -0.001]).

## 4. Other people's laws

Seven authors wrote 28 quantities; the build script's vetting kept all 28. By the frozen class table 8 are of
class curve, 3 near and 17 beyond; 1 is in the menu. Eight have a parameter that differs from system to
system, and all eight are beyond: the tool gives such a law one curve for the whole fleet.

**By class** (cells; quantities; hit rate outside, mean over systems):

| menu | curve class | coverage | cells | quantities | BASE | SYM | LEARN | NAME | ALL | ORC |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| in | curve | covered | 2 | 1 | 0.274 | 0.553 | 0.296 | 0.297 | 0.571 | 0.841 |
| no | curve | covered | 10 | 7 | 0.143 | 0.294 | 0.421 | 0.404 | 0.378 | 0.833 |
| no | curve | not covered | 4 | 4 | 0.055 | 0.163 | 0.058 | 0.178 | 0.147 | 0.631 |
| no | near | covered | 4 | 3 | 0.136 | 0.188 | 0.226 | 0.218 | 0.248 | 0.831 |
| no | near | not covered | 2 | 2 | 0.151 | 0.145 | 0.055 | 0.055 | 0.134 | 0.742 |
| no | beyond | covered | 28 | 17 | 0.129 | 0.151 | 0.151 | 0.150 | 0.164 | 0.790 |
| no | beyond | not covered | 6 | 6 | 0.099 | 0.090 | 0.045 | 0.054 | 0.064 | 0.778 |

Three things in this table were registered and held: the gain on the covered cells of class curve (E11a,
+0.220), the absence of gain on class beyond (E11b, +0.008), and the menu's lead on the one law it holds
(E12c). Two were not registered. Where a law is near or beyond one curve and the fleet does not cover the
argument, the learner did harm: 0.151 to 0.055 on 2 cells and 0.099 to 0.045 on 6. All eight are with a shared
window, the only mode in which an argument goes uncovered. By cell the interval for LEARN - BASE is below zero
in 5 of the 8, and for NAME - BASE in 3 (`direct_gap_absorptance` -0.134 [-0.212, -0.061],
`quantum_oscillation` -0.133 [-0.191, -0.084], `weibull_failure_probability` -0.086 [-0.146, -0.031]). In
these cells a curve adopted for systems it only partly explains, and read outside the range it was learned on,
was worse than no curve. And ORC, which is told each system's form, sits between 0.63 and 0.84 in every row:
most of what could be gained on these laws was not gained by any arm.

**The twelve covered cells of class curve, one by one** (`results/after16.txt`, section C). "Right curve"
means LEARN's curve at the end agrees with the true term at 0.9 or more where the data are. The table says
what LEARN held at the end and when that curve was adopted; a right curve held earlier and dropped would not
show in it.

| | cells | LEARN - BASE | SYM - BASE | ORC - BASE |
|---|---:|---:|---:|---:|
| right curve, adopted by system 300 | 5 | +0.495 | +0.165 | +0.712 |
| right curve, adopted after system 300 | 2 | +0.120 | +0.148 | +0.682 |
| no right curve at the end | 5 | +0.026 | +0.191 | +0.622 |

The five early ones are `frenkel_lattice_shear` with windows spread (+0.540), `fresnel_reflectance`,
`herd_immunity_threshold` and `ricker_two_generations` with a shared window (+0.508, +0.378, +0.370) and
`rectified_carrier` with windows spread (+0.618). The two late ones are `herd_immunity_threshold` with windows
spread (adopted at system 400, +0.214) and `ricker_two_generations` with windows spread: a curve that agrees
with the truth at 0.99, adopted at the last search, after every scored prediction had been made (-0.004). The
five without a right curve are `malus_polariser`, `fresnel_reflectance` and `photo_threshold` with windows
spread and `arrhenius_rate` in both modes.

The same split on the lab's own 19 cells of that kind is 15, 2 and 2, with gains of +0.396, +0.083 and
+0.180: a right curve at the end in 17 of 19 of the lab's cells against 7 of 12 blind ones, and by the middle
of the stream in 15 of 19 against 5 of 12. (Counting every curve, right or not, 40 of LEARN's 49 on the lab's
streams were adopted by system 300 and 27 of 43 on the blind streams.)

**A blind law named with a finer dial.** `frenkel_lattice_shear` is `x2*sin(2*pi*x3/1.1)`: a dial of 5.712.
The menu has this family. The nearest dial on its grid is 5.66, which agrees with the law at 0.989, just under
the 0.99 line, so the class table calls the law "not in the menu"; the menu arm adopted `x2*sin(5.66*x3)` at
the first search in both modes. With a shared window the fleet does not cover `x3`, so LEARN's curve, right
where the data are (1.00), is useless outside (0.041 against BASE's 0.076). NAME named it `x2*sin(5.70*x3)` at
the first search and held a name at every search after, the dial between 5.70 and 5.72 (read from
`results/analysis16.json`), and scored 0.572 where the menu arm scored 0.359: +0.214 [+0.066, +0.359], on 29
systems. This is what naming was built to do, seen on a law the lab did not write. That the finer dial is what
made the difference is the lab's reading: no run separated the dial from everything else that differs between
the two arms.

**Gains and losses by quantity.** NAME - BASE reached +0.10 in 9 of the 56 cells: 6 of class curve, 1 near
(`lyman_edge_depth`, spread, +0.203) and 2 beyond (`etalon_airy_transmission`, +0.274 and +0.122, a law with a
parameter per system of which one curve of `x1*x2/x3` holds 0.83). It fell by 0.10 or more in 2, both
with a shared window that does not cover the argument (`direct_gap_absorptance` -0.134,
`quantum_oscillation` -0.133).

## 5. Cohorts, the correction, and returning forms

**Correction 1.** `PREREG.md` (section 10, items 3 and 4), `blind/AUTHORS.md` and the message of the snapshot
commit say the tool's snapshot was committed before any author was asked and before any blind quantity
existed. For the lab cohort (authors 1 to 6, 24 quantities) that is right. For the outside cohort (author 7, 4
quantities) it is wrong: the request went out at 06:27:06 UTC, the four quantities were posted in the shared
channel at 06:49:10, and the snapshot was committed at 09:51:33. In those three hours the tool was repaired
and every bound was set. The outside author raised it from public timestamps after the freeze. The lab's
statement is that it did not read the channel between 06:26:53 and 09:54:50; the evidence is the lab's own
session record, which is not public. In the shared channel, which is not part of this repository, the outside
author accepted the corrected record and noted that the reading chronology remains the lab's account, not
independently verified; `CORRECTIONS.md` records the same author's earlier statement that the timeline does
not show that the lab read the quantities before the snapshot, nor that the tool was fitted to them. The
frozen files are not edited; `CORRECTIONS.md` has the full timeline. The correction was written while the run
was in progress and before any outcome was read (the lab had by then read that the class table came out equal
to the frozen one, and the timing lines of the first parts), and so was the block of `summary16.py` that
prints the table below.

**The blind expectations, three ways** (cells, then value):

| | E11a | E11b | E11c | E12a | E12b | E12c |
|---|---|---|---|---|---|---|
| every cohort (registered) | 12: +0.220 | 34: +0.008 | +0.212 | 10: +0.014 | 10: +0.110 | 2: +0.256 |
| lab cohort alone | 11: +0.176 | 28: +0.009 | +0.167 | 8: +0.008 | 9: **+0.042** | 2: +0.256 |
| outside cohort alone | 1: +0.621 | 6: +0.005 | +0.615 | 2: +0.040 | 1: +0.608 | none |

E11 holds in every row. E12a fails in the first two rows and holds in the third. E12b holds in the first and
third and fails in the second. A reader who does not accept the lab's account of what it had read should take
the second row, and by it the experiment has two failures among its blind expectations, one of them an
expectation the lab said carries the experiment.

**E12b cell by cell** (NAME - SYM): `malus_polariser` spread -0.224, `ricker_two_generations` spread -0.132,
`herd_immunity_threshold` spread -0.086, `fresnel_reflectance` spread -0.071, `photo_threshold` spread
+0.013, `frenkel_lattice_shear` spread +0.173, `ricker_two_generations` shared +0.207,
`herd_immunity_threshold` shared +0.270, `fresnel_reflectance` shared +0.335, and the outside author's
`rectified_carrier` spread +0.608. NAME is ahead in 6 of 10, in 5 of the lab cohort's 9, and in 2 of its 6
with windows spread. The stored intervals put NAME above the menu in 5 cells and below it in 3
(`malus_polariser` -0.224 [-0.327, -0.119], `ricker_two_generations` spread -0.132 [-0.207, -0.057],
`herd_immunity_threshold` spread -0.086 [-0.159, -0.016]). The three shared-window cells average +0.267. The
lab cohort's six cells with windows spread average -0.050. In five of the six the right curve was missing or
late (section 4). The worst cell of the ten is in the list by an error of the class table (section 8).

**A naming loss on a blind law.** In one of those five, `herd_immunity_threshold` with windows spread, LEARN's
late curve was still ahead of the menu (0.351 against 0.300) and NAME fell behind both (0.214). NAME held a
different and worse curve of the same argument (agreement with the true term 0.32 against LEARN's 0.94). At
systems 300 and 400 it had taken names for an early curve whose own cross-fitted evidence was under the
threshold (2.3 and 9.4); the second of those names agreed with its curve at 0.001. LEARN adopted its good
curve at system 400, and NAME adopted nothing at that search. The cell lost inside the window too (-0.105
[-0.168, -0.051]). Against LEARN it is -0.138 [-0.219, -0.062]: a naming loss on a blind law that is not in
the menu, past the -0.10 a cell that E6c allowed on the lab's laws. E6c was registered for the lab's cells
only, so no verdict changes, and the lab's statement that naming does no harm off the menu is true of its own
laws and not of this one.

**The outside author's stream.** Over every system, outside: BASE 0.261, SYM 0.265, LEARN 0.305, NAME 0.305,
ALL 0.305 (the lab cohort's eight streams and modes: 0.227, 0.268, 0.263, 0.267, 0.276). The menu did next to
nothing for these four quantities. The learner gained +0.62 on one of them in one mode (`rectified_carrier`,
windows spread), +0.08 on a second in the same mode (`switched_gain`, +0.078 [+0.044, +0.111]) and nothing
elsewhere.

**The side forecast** (`side/EXPECT.md`, written after the freeze and before the run; not registered). The lab
forecast from the class table that NAME would gain +0.10 over BASE on `rectified_carrier` with windows spread
and on none of the outside author's other seven cells. It was right on 8 of 8: +0.621 there; elsewhere
-0.034, +0.012, -0.008, -0.022, -0.019, +0.004 and, the nearest miss, +0.078 on `switched_gain`. The outside
author gave the same forecast for windows spread, said it had seen the lab's first ("an exposed forecast, not
an independent blind prediction"), and was right on 4 of 4. A forecast of "no" everywhere would have scored 7
of 8.

**Returning forms.** Two of the 28 quantities repeat a form of the previous experiment's blind set, both by
the author given no field. On the one that is in the menu (`arrhenius_rate`) the menu leads the learner by
0.256 and the learner ended without a right curve for it. Among the covered cells of class curve, the 10 cells
of the 7 new quantities gained +0.261 with NAME and +0.151 with the menu; the 2 cells of the returning one
gained +0.024 and +0.279. The learner's blind gain does not come from forms the lab had seen.

## 6. Both ways together

On the lab's streams E8 held as registered: ALL was within 0.03 of the best of INV, INV24 and NAME in 10 of 12
streams and modes, and 0.011 ahead on average. The registered comparison left LEARN out of the single arms.
With LEARN in, ALL is short by more than 0.03 in 3 of 12 and 0.004 behind on average (`results/audit16.txt`,
section B). The registered mean is also carried by one margin: +0.104, in the stream and mode where NAME
collapsed (section 3), which measures NAME's loss more than ALL's merit; without it the mean is +0.002. And in
BEYOND with a shared window ALL is below BASE over every system (-0.041 [-0.069, -0.013]).

On the blind streams E12a failed. Every system, outside (`results/after16.txt`, section B):

| stream, mode | BASE | SYM | LEARN | NAME | ALL | ALL - SYM | ALL - better of SYM, NAME |
|---|---:|---:|---:|---:|---:|---:|---:|
| BLINDa, shared | 0.182 | 0.206 | 0.196 | 0.196 | 0.196 | -0.010 | -0.010 |
| BLINDa, spread | 0.249 | 0.302 | 0.282 | 0.279 | 0.327 | +0.025 | +0.025 |
| BLINDb, shared | 0.204 | 0.257 | 0.205 | 0.254 | 0.263 | +0.006 | +0.006 |
| BLINDb, spread | 0.234 | 0.295 | 0.309 | 0.307 | 0.299 | +0.004 | -0.008 |
| BLINDc, shared | 0.221 | 0.246 | 0.323 | 0.323 | 0.269 | +0.022 | -0.054 |
| BLINDc, spread | 0.243 | 0.275 | 0.288 | 0.265 | 0.298 | +0.023 | +0.023 |
| BLINDd, shared | 0.204 | 0.245 | 0.224 | 0.228 | 0.237 | -0.008 | -0.008 |
| BLINDd, spread | 0.277 | 0.319 | 0.281 | 0.281 | 0.318 | -0.000 | -0.000 |
| BLINDe (outside author), shared | 0.208 | 0.215 | 0.204 | 0.204 | 0.204 | -0.011 | -0.011 |
| BLINDe, spread | 0.313 | 0.315 | 0.406 | 0.406 | 0.406 | +0.091 | -0.000 |
| mean of 10 | | | | | | +0.014 | -0.004 |

Over the blind streams the four ways of growing are close: SYM +0.034 over BASE, LEARN +0.038, NAME +0.041,
ALL +0.048. The menu is ahead of NAME in 7 of the 10 streams and modes, by 0.003 to 0.038, and NAME in 3, by
0.01, 0.08 and 0.09; the stored intervals exclude zero for the menu in 1 of its 7 and for NAME in 2 of its 3.
Cell by cell NAME is behind the menu in 35 of the 56 blind cells and ahead in 20 (intervals below zero in 15,
above in 12): the learner's pooled figure comes from a minority of cells with large gains. On the lab
cohort's eight streams and modes the plain learner is slightly behind the menu (+0.037 over BASE against
+0.041). The two ways are complementary cell by cell (section 3's two-by-two table, and the class table
above), and a tool that holds both does not get the better of both.

The record suggests why (read from `results/analysis16.json`; not tested). With the menu beside it the tool
adopted 41 curves over the run where LEARN adopted 92. In BLINDc with a shared window LEARN had adopted
eight curves by system 300 (it dropped two of them there) and scored 0.323. ALL adopted five menu formulas
between systems 200 and 400, adopted two curves by system 200, dropped one of them at 300, adopted two more
only at system 600, and scored 0.269. The lab's reading is that a stand-in from the menu that explains part
of a law may take the evidence a curve would have needed. The code allows other explanations that no run
separated: in ALL the menu search runs before the curve search at every search, and formulas and curves share
one cap of eight terms.

## 7. Cost

Seconds summed over the 24 streams and modes, four parts at a time: BASE 29, GIVEN 33, ORC 1, LNULL 1,867,
LEARN 4,210, NAME 5,333, INV 6,644, INV24 9,527, ALL 13,103; 40,749 in all before rounding. LEARN costs 0.63
of INV, NAME 0.80, and ALL 1.97. By stream and mode LEARN's ratio to INV runs from 0.36 to 1.94 and is above
1 in 2 of 24; on the blind streams it is 0.72. SYM is chosen from two menu searches, and LEARN costs 0.26 of
the two together. The learner screens 89 hypotheses, each a free curve of 24 knots, where the menu search
screens 698 families.

## 8. Post-hoc 1: the class table's menu test

Not registered; `posthoc1/EXPECT.md` was committed before the script ran.

The frozen class table asks whether one curve can hold a law with the library taken out of both, and asks
whether the menu holds it with the library left in. The tool always has the library. Author 1's polariser law,
`x1*cos(x2)^2`, is half of `x1` (a library term) plus half of `x1*cos(2*x2)` (a menu formula). The table
scored the menu at 0.000 for it and called it "not in the menu". In the run the menu arm adopted
`x1*cos(1.99*x2)` in both modes, at an agreement of 1.000 with the true term, library out. Its covered cell
is the worst cell of E12b.

`posthoc1/menu_out.py` scores the menu both ways for all 44 quantities, from the formulas alone. The first way
reproduces the frozen table for 44 of 44. With the library taken out, 2 classes of 44 change:
`malus_polariser` joins the menu (0.000 to 1.000) and one of the lab's own laws, `hill4_ratio`, leaves it
(0.994 to 0.949). All six expectations of the post-hoc held. Two of them were not predictions: the polariser
law's change of class had been read from the record, and the size of the change in E12b had been worked out
by hand, before the script ran, as `posthoc1/EXPECT.md` says.

| | E12b: every cohort | E12b: lab cohort alone | E12c |
|---|---|---|---|
| frozen classes (registered) | 10 cells: +0.110 | 9 cells: +0.042 | 2 cells: +0.256 |
| library taken out | 9 cells: +0.153 | 8 cells: +0.082 | 4 cells: +0.212 |

The repair favours the lab's claim and was made after the outcome, so it is given as a sensitivity and
nothing more. It does not change the statement that matters: on the lab cohort alone the learner's lead over
the menu is under the registered +0.10 by either table. It does show that the class table's menu column was
built carelessly, and the next registration should test both classes the same way. With the library taken out
the menu also comes near three more blind laws: `fresnel_reflectance` 0.980, `ricker_two_generations` 0.921
and `anelastic_relaxation_peak` 0.920. On the lab's laws E7b moves from +0.352 on 9 cells to +0.300 on 11.

One law sits on the line the other way round. The lattice-shear law's menu formula agrees at 0.989 by the
frozen table and 0.990 with the library out, against a line of 0.99, and post-hoc 1 leaves it out of the menu.
If it is moved in as well, E12b is +0.149 on 8 cells and +0.064 on the lab cohort's 7 (`results/audit16.txt`,
section A). The conclusion does not change.

## 9. Deviations and disclosures

- No deviation from the registered run. No step crashed, nothing was rerun, no override was set.
- Correction 1 (section 5) corrects the frozen account of the order of events for the outside cohort.
- `summary16.py` was committed after the freeze and before the run was started (freeze 10:15:29, script
  10:16:59, run 10:38:38; its own first lines say only "before the registered run had finished"). Its last
  block, the blind expectations by cohort, was added with correction 1 while the run was in progress, before
  any outcome was read. `recur16.py` is in the freeze.
- The start time of the run, 10:38:38, is the lab's session record of the launch. `CORRECTIONS.md` gives its
  source as "run log"; the run log's first line is the first step's exit at 10:39:37. A note is appended there.
- `after16.py` was written after the registered score had been read. It was tried on the two rehearsal
  analyses (the lab's account; no output of that trial is kept), committed, and then run on the registered
  analysis. It computes nothing from predictions.
- `audit16.py` was written after the audit described below. A scratch run of it was read before it was
  committed; the committed output is `results/audit16.txt`. It reads the stored analysis only. Its "rough"
  intervals treat cells as independent and are not bootstrap intervals of the pooled means.
- Post-hoc 1 was prompted by the outcome. Its script and expectations were committed before it ran.
- These statements were read directly from `results/analysis16.json`, without a committed script: the dial of
  the lattice-shear law's name at each search; the curves and formulas LEARN and ALL adopted and dropped in
  BLINDc with a shared window; and the agreement of the menu arm's member with the polariser law.
- Five of LEARN's 92 curves were adopted at the last search (one on the lab's streams, four on the blind
  ones), after the last scored prediction. "Held at the end" includes them; section 4 counts one such curve
  as "late".
- In the committed copy of the build log the directory of the predictions file is replaced by `<SCRATCH>`.
  Nothing else in any log was changed. The predictions file (55 MB) is not committed; its hash is in
  `results/test16.sha256`.
- The forecast exchange of section 5 took place in the shared channel after the freeze and before any outcome
  was published.
- Before this file was first committed, a fresh assistant instance was given the draft and a copy of the
  outputs, and asked where the wording outran them. It checked about 520 figures (232 by script) and found
  every table equal to its output. It listed 48 places where a sentence said more than the outputs, misread
  them, or left something out. The largest: the draft blamed the naming loss on wrong names where the record
  shows worse curves and losses inside the window; it called E8's comparison "the best single arm" where LEARN
  was not among the arms; it said no intervals had been computed where the analysis had stored one for every
  cell; and section 10 stated as fact what other sections called untested, and credited a forecast about gain
  over BASE as a forecast of which way is better. Each finding was checked against the outputs and the
  passage rewritten. Two of the audit's tallies count a level cell as behind; this file uses the counts in
  `results/audit16.txt`. The audit ran nothing and could not check commit order or the shared channel.
- Every disclosure of the registration (section 10 there) stands, with correction 1. In particular: the bounds
  were set from a rehearsal; the lab's laws were written with the tool's hypotheses in view; SYM takes the
  better of two menu searches after the fact, which favours the menu; six of the seven authors are instances
  of the kind that wrote the tool, and the seventh is not naive.

## 10. What this says about the owner's questions

The three questions are quoted as the registration has them (section 1 there).

*Could an AI modify its own cognitive architecture depending on the problem?* This tool has two ways to extend
its hypothesis language: take a formula from a menu, or learn the shape of a function from the fleet, given
only a list of arguments. The second way learned laws the lab had kept out of the menu, and five of other
people's laws, each in one window mode, in time to score on them. One blind law of a family the menu has was
then named with a finer dial than the menu's grid holds. The tool adopted nothing when there was nothing to
find and nothing when the data were shuffled. What it cannot yet do is choose between its two ways. Holding
both was no better than holding the better one, and naming, the step that chooses a representation for a
term, lost heavily in one stream. Why is not established: the lab's readings (a stand-in from the menu taking
evidence a curve needed; a name keeping a weak curve in place) were not tested, and the code allows others
(section 6). The system grows; it does not yet manage its own growth.

*Could different configurations of the same system be complementary?* On the lab's laws, yes, and both halves
were registered and held: the learner led by +0.352 where the menu does not hold the law and the fleet covers
the argument, and the menu led by +0.273 where it holds the law and the fleet does not cover the argument. On
other people's laws only the first half could be tested. It held with a shared window (+0.267 for NAME over
the menu on three cells) and failed with windows spread on the lab cohort (-0.050 on six cells, NAME ahead in
2). The second half could not be tested: no blind cell is both in the menu and uncovered. The menu's lead of
0.256 on the one blind law it holds is on a law whose argument is covered and whose form repeats one from the
previous blind set. What the class table and coverage predicted before the run is where the learner gains
over doing nothing (E11; and the side forecast, right on 8 of 8 of the outside author's cells where "no"
everywhere scores 7). They did not predict which of learner and menu is ahead: on the ten cells where they
said "the learner", NAME was ahead in 6.

*Could a smaller model with a better architecture beat a larger one?* The registration said: "Not tested
here. There is no network." That stands. The nearest thing in this run is a comparison of two search spaces,
and it is not a clean one. The learner screens 89 hypotheses where the menu holds 2,701 formulas, but each
hypothesis is a free curve of 24 knots. It took 0.63 of the time of one menu search and 0.26 of the two that
SYM is chosen from. Over the blind streams it did about as well as the menu (+0.038 over BASE against +0.034;
on the lab cohort alone +0.037 against +0.041), by large gains on a few laws and small losses on most cells.
Different was complementary here. It was not shown to be better.

## 11. Limits

- The setting is synthetic: laws, noise and fleets are generated. Three inputs, one missing term per system,
  known noise.
- Reach is the boundary. A learned curve is a function of one argument from a fixed list of 23, times at most
  one input. Eight of 28 blind quantities are within that; 17 are beyond, among them all 8 with a parameter
  that differs between systems.
- The blind evidence that the learner beats the menu is one cohort's nine cells at +0.042 and another
  cohort's single cell at +0.608. The second cohort's quantities were public before the tool was frozen
  (correction 1), and its author had reviewed the lab's earlier work.
- The class table predicted where gains would be; it did not predict that 7 of the 12 cells within reach and
  covered would not be learned in time. Its menu column was computed without taking the library out (section
  8).
- Coverage takes two extreme values with a shared window and one middling value with windows spread. Nothing
  between was tested.
- One seed per stream and mode, one fleet size (600), one sample size (8 points), three noise levels. Several
  cells have under 30 systems.
- The registered analysis computed a bootstrap interval for fifteen differences between arms in every cell
  and group and stored them without printing; `results/audit16.txt` prints those this file leans on. None was
  computed for the pooled means the verdicts use. The rough intervals quoted here put the lab cohort's E12b
  between +0.005 and +0.080 and E5c between +0.16 and +0.28, either side of its bound.
- The class "curve, covered" marks cells where the menu gains too (+0.173, against +0.016 on class beyond).
  E11 is evidence that the table finds learnable laws, not that it finds laws on which the learner is the
  better way.
- The explanations of the naming loss (section 3) and of why both ways together do no better (section 6) are
  readings of the stored record. Neither was tested by an intervention.
- SYM is chosen after the fact between two menu searches. ALL uses one of them.
- Curves adopted late predict nothing in a stream of 600. Whether a longer stream would favour the learner
  was not tested; the menu arms also adopted terms at the last search.

## 12. Files

- `PREREG.md`, `FREEZE.sha256`: the registration and its hash list. `CORRECTIONS.md`: correction 1. `blind/`:
  the authors' files, replies and cohorts, with `blind/BLIND.sha256`. `BLIND_BRIEF.md`: what authors were sent.
- `tool16.py`, `build16.py`, `classes16.py`, `check16.py`, `analyse16.py`, `score16.py`, `run16.sh`,
  `recur16.py`: the registered code. `results/classes.json`, `results/recur.json`: the frozen tables.
- `summary16.py` (before outcomes), `after16.py` and `audit16.py` (after): descriptive, not registered.
- `rehearsal/`: the rehearsal on other seeds that set the bounds, the source of the +0.360 in section 3.
- `results/run16_log.txt`, `classes16_log.txt`, `build16_log.txt`, `check16_log.txt`, `analyse16_log.txt`,
  `score16.txt`: the registered run's logs and verdicts. `results/analysis16.json`: every figure behind them.
  `results/test16.sha256`: the hash of the predictions file.
- `results/summary16.txt`, `results/recur16.txt`, `results/after16.txt`, `results/audit16.txt`: the
  descriptive outputs.
- `side/EXPECT.md`: the side forecast and its score.
- `posthoc1/EXPECT.md`, `posthoc1/menu_out.py`, `posthoc1/menu_out.txt`, `posthoc1/menu_out.json`: post-hoc 1.
