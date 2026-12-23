# ARC-16: learning the shape of a law from a fleet

Preregistration. Written, hashed and committed before any ARC-16 code was run on the TEST seeds and before any
quantity written by a blind author was run through any code (section 4).

Nothing is trained by gradient descent and there is no network in this experiment. Like ARC-15, it is about the tool.

## 1. Question

In ARC-15 a tool met a fleet of systems. Each system was a hidden law measured at eight noisy points: a sparse
quadratic plus, for some kinds of system, one term outside that language. The tool worked out the missing term
from the whole fleet and adopted it. It chose the term from a **menu**: 698 families of formulas, most with a
dial.

The blind test showed where a menu stops. Of 31 quantities written by eight authors the menu could reach 9, and
the gain sat on those 9. All eight authors wrote a threshold or a switch and five wrote a resonance; the menu had
neither with a dial. A menu can be made longer, and the next author will write something that is not on it.

ARC-16 asks whether the tool can do without the menu. It chooses only what the missing term is a function
**of** (a ratio, a difference, a product, one input) and learns the function itself from the fleet.

**Why it might work.** One system has eight points. The fleet has thousands. If the missing term is
`m(x) * f(u(x))` with the same `f` in every system, each system gives a few noisy points of `f` on its own
stretch of `u`, up to its own scale and its own sparse quadratic. Pooled, they can pin `f` down without anyone
having to guess its form.

**Where it should fail.** A curve learned from data is known only where data were. A formula says something
everywhere. So a learned curve should help a system outside its own window exactly when the fleet has seen the
argument's value there, and not otherwise. With one window shared by every system, nobody has seen `x3` above 2,
and a curve over `x3` says nothing there. But a difference `x1 - x2` or a ratio `x1 / x2` takes, at the outside
points, values the fleet has seen many times inside the window. The prediction is a two-by-two table (is the
argument covered; does the menu hold the law), written down from the formulas before any outcome.

**A second route to a formula.** A learned curve can be compared with the menu afterwards. If some formula fits
the curve where the curve is known, and the fleet supports that formula about as well as the curve, the tool can
use the formula beyond the range the curve was learned on. This comparison tunes each family's dial to the curve
before families are compared. Comparing families before tuning was the fault found in ARC-15's search.

Questions:

1. **Learning.** Does a fleet identify the shape of a law with no menu? Does the same search refuse a control in
   which the rows of every system are shuffled?
2. **Coverage.** Is the gain outside a system's window where the fleet covers the argument, and absent where it
   does not, as computed in advance?
3. **Naming.** Does the tool recognise a learned curve as a formula when the menu holds one, and does that
   restore prediction where the curve alone cannot reach? Does naming do harm when the menu holds none?
4. **Two ways to grow.** Where does learning a curve beat choosing from the menu, where is it the other way
   round, and does a tool with both lose anything against the better of the two?
5. **Other people's laws.** On quantities written by authors who know nothing of the tool, does the class
   computed from each formula say where the gain will be?

The owner's questions for this research direction, and what this experiment can say to them:

- *Could an AI modify its own cognitive architecture depending on the problem?* Here a tool adds a component of
  a new kind to itself (a learned function, where before it could only pick a formula) when the evidence says
  its language is too small, drops it when the evidence fades, and chooses for each component between two
  representations of it.
- *Could different configurations of the same system be complementary?* The curve and the formula are two
  representations of one term. The registered prediction is that they are complementary along two named axes.
- *Could a smaller model with a better architecture beat a larger one?* Not tested here. There is no network.

## 2. The tool

`tool16.py`, built on `../arc15/tool15.py`, which is unchanged and listed in the freeze file.

**What is kept from ARC-15.** A system is explained by a mixture: sparse quadratic models (an intercept and up
to three of nine library features), a smooth fallback, and the terms the tool has adopted, each with up to two
library features. Noise is known. Evidence for a new term is pooled over the fleet: the log of the mean, over the
share of systems that use the term, of the product over systems of the mixture of "does not use it" and "uses
it". The threshold is ARC-15's, 14.7, and so is the reading order: 600 systems one after another, a search every
100 systems over the last 400, predictions for each system made before the tool learns from it.

**LEARN.** A hypothesis is an argument `u(x)` and a multiplier `m(x)`:

- arguments: every direction with entries -1, 0, 1 in the inputs (`x1`, `x1+x2`, `x1-x2+x3`, ...) and in their
  logarithms (`x1*x2`, `x1/x2`, `x1*x2/x3`, ...), first entry positive: 13 + 10 = 23;
- multipliers: none, `x1`, `x2`, `x3`; a multiplier equal to the argument is left out. 89 hypotheses.

The function `f` is a piecewise-linear curve on 24 knots at quantiles of the argument over the box, constant
beyond the last knots, with a penalty on second differences (weight 3). It is learned by EM. Given a curve,
every system gets, in closed form, its evidence for carrying the term, summed over which sparse model it has and
with its own coefficient on the term integrated out. Given those weights, the knot values solve one penalised
least-squares problem. A curve is known up to scale (and, without a multiplier, up to a constant), so it is
kept at unit spread over the training points it is learned from, and an adopted term is the curve exactly as
it was weighed. Starting curves come from an eigenproblem: the directions in which the systems' data, with
their sparse models taken out, carry more energy than noise alone would.

At every search:

1. Every hypothesis gets a curve learned in six steps on half of the systems and is weighed on the other half,
   both ways.
2. The best eight are learned in full, four times, each time without a quarter of the systems, and every
   system is weighed with a curve learned without it. The pooled evidence of those weights is the hypothesis's
   **cross-fitted evidence**.
3. The best is adopted when its cross-fitted evidence reaches the threshold and exceeds by the threshold the
   same quantity for a **shuffled twin** (rows permuted within each system), taken at its largest over the best
   three hypotheses. Then the curve is learned on all the systems and added as a term. Up to four rounds.
4. Every curve already held goes on learning from the present window (warm start and fresh starts) and is
   replaced when its evidence rises. Its cross-fitted evidence, given the other terms, is then taken again, and
   a curve below the threshold is dropped. (The number is not quite the one a curve enters on: section 7.)

**NAME.** At every search, for every curve held:

1. Every member of every family of ARC-15's menu, on the finer grid of its dial, is compared with the curve on
   the range of the argument the fleet's data cover (0.5% to 99.5% of the training points), with the library
   taken out of both. No noise enters this comparison.
2. Every family with a member near the curve has its dial tuned to the curve by golden section, from up to
   three separate starting values.
3. The twelve best are weighed on the fleet, each at the curve's own scale, and the best three have their
   dials tuned once more on the fleet's evidence, over a range of nine grid steps either way.
4. The best formula is taken when its evidence reaches the threshold and is no less than the curve's
   cross-fitted evidence minus the threshold. The term is then the curve where the fleet has seen the argument
   and, beyond that range, the formula (fitted to the curve, with the library, on the range seen).

The curve is always kept and goes on learning. The choice between curve and formula is made afresh at every
search. Naming changes nothing else in the tool: NAME and LEARN differ only in what a named term says beyond
the range the fleet has seen.

**What is fixed.** Every number above was fixed in development (section 7) on ARC-15's streams and blind
quantities, which are development material now. Nothing in `tool16.py` was changed after the rehearsal of
section 7 began, and no blind quantity of this experiment had been written then.

## 3. Arms

| arm | what it is |
|---|---|
| BASE | ARC-15's tool with no way to grow |
| INV | ARC-15's tool as registered: terms adopted from the menu |
| INV24 | the same with the first screen at 24 families instead of 12 (the intervention of ARC-15's post-hoc 3) |
| GIVEN | ARC-15's tool with the right terms present from the start (the lab's streams only) |
| LEARN | curves learned from the fleet, no menu |
| NAME | LEARN, and the curves named from the menu |
| ALL | NAME together with the menu search of INV24 |
| LNULL | LEARN with the rows of every system shuffled against its responses |
| ORC | told each system's exact form |

**SYM** is not an arm. It is the better of INV and INV24 in a stream and mode, by hit rate outside the window
over the second half. Comparisons "against the menu" are against SYM, so that the learner is never credited
with a fault of one menu search that the other does not have. ARC-15 showed the screen of 12 failing on one
stream and the screen of 24 repairing it there; whether 24 is safe elsewhere was not established, and INV24 and
ALL inherit that.

## 4. Data

The setting is ARC-15's and its stream maker is used unchanged. Inputs `x1, x2, x3` lie in [0.5, 3]. A system
has 8 training points inside its own window (a cube of side 1.5), 10 test points inside the window and 10
outside it (every coordinate outside the window, inside the box). Noise 0.1 unless said. Two window modes:
`shared` (every system has the window [0.5, 2] on every input, so every outside point has every input between 2
and 3) and `spread` (a window per system). 600 systems per stream. Three kinds in every stream are laws inside
the language. Scores are taken on the second half of each stream.

**The lab's streams.** Each adds four kinds, each with one term. The constants are drawn from the seed in
`build16.py` (`lab_laws`), from ranges fixed in advance; the lab does not choose them.

| stream | terms |
|---|---|
| NONE | none |
| COVER | `exp(-t*x1/x2)`; `sin(t*(x2-x3))`; a resonance `1/(1+((x1-x3-c)/w)^2)`; a switch `(x2/x3)^4/(k^4+(x2/x3)^4)` |
| SINGLE | `cos(t*x1)`; `x3^t`; a bump `exp(-((x2-c)/w)^2)`; a ring-down `exp(-k*x3)*sin(t*x3+p)` |
| COMPOSITE | `v*exp(-v/s)` with `v = x1*x2/x3`; a step `1/(1+exp(-(x1+x2-x3-c)/w))`; `x2*exp(-((x1-x3)/w)^2)`; `(x1+x3)/(t+x1+x3)` |
| BEYOND | `exp(-k*x1*x2^2)`; `exp(-x1)*sin(t*x2)`; `1/(x1+k*x2*x3)`; `tanh(k*(x1*x2-x3))` |
| COVERlo, COVERhi | COVER at noise 0.03 and 0.3 |

**The blind authors' streams.** Section 10 says who wrote them and in what order things happened. Each cohort of
authors gets streams of its own, of at most six quantities.

**Classes, computed before any prediction.** `classes16.py` reads the formulas and the positions of the streams'
points, and no response. Its output for the registered seeds and the blind quantities is
`results/classes.json`, listed in the freeze file; the run makes it again and stops being evidence if it
differs. For every kind that adds a term:

- **menu**: can the menu hold the term? Every family's dial is tuned to the term; the score is the squared
  correlation of formula and term on the box. `menu` at 0.99 or more, otherwise `no`. (A term that one library
  feature matches at 0.99 is `language`.) For a quantity with a parameter per system: one formula for every
  value, or one family with a dial for each value, at the worst of seven values.
- **curve**: can one learned curve hold it? For every hypothesis the best curve on the tool's own knots is
  fitted to the term, with the library taken out of both; the score is the share of the term's remainder that
  the curve holds. `curve` at 0.98 or more, `near` at 0.90, otherwise `beyond`. With a parameter per system: the
  curve fitted at the middle value, at its worst over the seven.
- **coverage**, for each window mode: the share of the kind's outside test points at which the argument of the
  best hypothesis lies inside the range covered by the fleet's training points (0.5% to 99.5% of them).
  **Covered** means 0.6 or more; **uncovered** means 0.2 or less. (With one shared window the share is 0 or
  1 for almost every argument. With windows spread it lies between 0.65 and 0.85 for every argument, because a
  fifth or so of a system's outside points lie in the outermost margin of the box, where few systems have
  training points.)

**The class table for the registered seeds and the blind quantities** (`results/classes.json`), one line per kind
that adds a term, as `classes16.py` prints it: stream, kind, menu class with its score and the menu's best formula,
curve class with its score and the best hypothesis, coverage in the two modes. Blind kinds are named `b`, author,
position, name.

    COVER     exp_ratio                      menu menu     1.000 exp(-0.8359*(x1/x2))               curve curve  0.999 f(x1/x2)         coverage shared 1.0 spread 0.764
    COVER     sin_diff                       menu menu     1.000 sin(1.793*(x2-x3))                 curve curve  1.000 f(x2-x3)         coverage shared 1.0 spread 0.735
    COVER     lorentz_diff                   menu no       0.000 -                                  curve curve  1.000 f(x1-x3)         coverage shared 1.0 spread 0.722
    COVER     hill4_ratio                    menu menu     0.994 exp(-(x3/x2)^2)                    curve curve  1.000 f(x2/x3)         coverage shared 1.0 spread 0.782
    SINGLE    cos_x1                         menu menu     1.000 cos(3.277*x1)                      curve curve  1.000 f(x1)            coverage shared 0.0 spread 0.762
    SINGLE    pow_x3                         menu menu     1.000 x3*x3^-1.981                       curve curve  1.000 f(x3)            coverage shared 0.0 spread 0.791
    SINGLE    bump_x2                        menu no       0.804 cos(3.687*x2)                      curve curve  1.000 f(x2)            coverage shared 0.0 spread 0.793
    SINGLE    ringdown_x3                    menu menu     0.991 cos(2.305*x3)                      curve curve  1.000 f(x3)            coverage shared 0.0 spread 0.765
    COMPOSITE gamma_triple                   menu no       0.000 -                                  curve curve  0.996 f(x1*x2/x3)      coverage shared 1.0 spread 0.801
    COMPOSITE step_sumdiff                   menu no       0.848 x1*exp(-1.188*(x3/x2))             curve curve  1.000 f(x1+x2-x3)      coverage shared 0.805 spread 0.737
    COMPOSITE x2_gauss_diff                  menu no       0.922 x2*exp(-(x1-x3)^2)                 curve curve  1.000 x2*f(x1-x3)      coverage shared 1.0 spread 0.704
    COMPOSITE sat_sum                        menu menu     1.000 (x1+x3)/(2.555+(x1+x3))            curve curve  0.997 f(x1+x3)         coverage shared 0.0 spread 0.699
    BEYOND    exp_x1x2sq                     menu no       0.928 x1*(x1/x2)^-0.6983                 curve near   0.952 x2*f(x1*x2)      coverage shared 0.0 spread 0.709
    BEYOND    decay_times_wave               menu no       0.000 -                                  curve beyond 0.749 f(x1/x2)         coverage shared 1.0 spread 0.763
    BEYOND    inv_mixed                      menu no       0.000 -                                  curve beyond 0.636 f(x1*x2*x3)      coverage shared 0.0 spread 0.762
    BEYOND    tanh_mixed                     menu no       0.916 x3*exp(-0.5013*(x1*x2))            curve near   0.957 x3*f(x1*x2/x3)   coverage shared 1.0 spread 0.794
    BLINDa    b11_malus_polariser            menu no       0.000 -                                  curve curve  1.000 x1*f(x2)         coverage shared 0.0 spread 0.758
    BLINDa    b12_planck_radiance            menu no       0.985 x3*(x2*x3)^1.274                   curve beyond 0.895 x3*f(x2-x3)      coverage shared 1.0 spread 0.739
    BLINDa    b13_microlens_magnification    menu no       0.578 x3*exp(-(x1-x2)^2)                 curve beyond 0.345 x3*f(x1-x2)      coverage shared 1.0 spread 0.661
    BLINDa    b14_lyman_edge_depth           menu no       0.000 -                                  curve near   0.919 x3*f(x1)         coverage shared 0.0 spread 0.746
    BLINDa    b21_von_mises_stress           menu no       0.000 -                                  curve beyond 0.312 f(x1-x2)         coverage shared 1.0 spread 0.669
    BLINDa    b22_anelastic_relaxation_peak  menu no       0.000 -                                  curve near   0.930 f(x1/x2)         coverage shared 1.0 spread 0.72
    BLINDb    b23_weibull_failure_probability menu no       0.945 sin(t*x1)                          curve beyond 0.795 x3*f(x1)         coverage shared 0.0 spread 0.748
    BLINDb    b24_frenkel_lattice_shear      menu no       0.989 x2*sin(5.66*x3)                    curve curve  1.000 x2*f(x3)         coverage shared 0.0 spread 0.758
    BLINDb    b31_plume_ground_conc          menu no       0.844 x2*(x1+x2)^-1.939                  curve beyond 0.892 f(x1/x2)         coverage shared 1.0 spread 0.744
    BLINDb    b32_diurnal_soil_wave          menu no       0.000 -                                  curve beyond 0.724 x3*f(x2)         coverage shared 0.0 spread 0.734
    BLINDb    b33_soil_moisture_et_ramp      menu no       0.775 x1*(x2/x3)/(t+(x2/x3))             curve beyond 0.116 x2*f(x1/x3)      coverage shared 1.0 spread 0.751
    BLINDb    b34_damped_resonance_gain      menu no       0.791 x1*cos(t*(x2/x1))                  curve beyond 0.806 f(x1/x2)         coverage shared 1.0 spread 0.751
    BLINDc    b41_fresnel_reflectance        menu no       0.845 cos(0.6567*(x1-x2))                curve curve  1.000 f(x1/x2)         coverage shared 1.0 spread 0.748
    BLINDc    b42_direct_gap_absorptance     menu no       0.874 x2*(x3/x2)/(0.25+(x3/x2))          curve near   0.951 x3*f(x2)         coverage shared 0.0 spread 0.791
    BLINDc    b43_etalon_airy_transmission   menu no       0.000 -                                  curve beyond 0.826 f(x1*x2/x3)      coverage shared 1.0 spread 0.761
    BLINDc    b44_fermi_dirac_occupancy      menu no       0.960 tanh((x1-x2))                      curve beyond 0.837 f(x1-x2)         coverage shared 1.0 spread 0.73
    BLINDc    b51_herd_immunity_threshold    menu no       0.958 exp(-2.331*(x2/x1))                curve curve  0.999 f(x1/x2)         coverage shared 1.0 spread 0.753
    BLINDc    b52_forced_cycle_resonance     menu no       0.000 -                                  curve beyond 0.587 f(x1*x2/x3)      coverage shared 1.0 spread 0.787
    BLINDd    b53_seasonal_transmission      menu no       0.162 x1*cos(t*x3)                       curve beyond 0.283 x1*f(x3)         coverage shared 0.0 spread 0.813
    BLINDd    b54_ricker_two_generations     menu no       0.000 -                                  curve curve  1.000 x1*f(x1/x2)      coverage shared 1.0 spread 0.78
    BLINDd    b61_arrhenius_rate             menu menu     1.000 x1*exp(-1*(x2/x3))                 curve curve  1.000 x1*f(x2/x3)      coverage shared 1.0 spread 0.752
    BLINDd    b62_photo_threshold            menu no       0.982 x2*x1^2.724                        curve curve  1.000 x2*f(x1)         coverage shared 0.0 spread 0.731
    BLINDd    b63_resonant_absorption        menu no       0.571 x1*exp(-t*x1)                      curve beyond 0.043 x3*f(x1*x3)      coverage shared 0.0 spread 0.683
    BLINDd    b64_quantum_oscillation        menu no       0.000 -                                  curve beyond 0.760 f(x1)            coverage shared 0.0 spread 0.745
    BLINDe    b71_rectified_carrier          menu no       0.000 -                                  curve curve  0.997 f(x1)            coverage shared 0.0 spread 0.753
    BLINDe    b72_contrast_coincidence       menu no       0.000 -                                  curve beyond 0.499 f(x1+x2)         coverage shared 0.0 spread 0.716
    BLINDe    b73_opening_flow               menu no       0.926 x2*x1^t                            curve beyond 0.051 x3*f(x1/x2*x3)   coverage shared 1.0 spread 0.798
    BLINDe    b74_switched_gain              menu no       0.000 -                                  curve beyond 0.770 x3*f(x1-x2)      coverage shared 1.0 spread 0.738

**What the table fixes before the run.** By the definitions in `score16.py`, the expectations of section 5 count
these cells:

| Expectation | Cells | Needed |
|---|---|---|
| E3, E4 | 24: every kind of COVER, SINGLE and COMPOSITE is of class `curve`, in both modes | 18 |
| E5a | 7, shared window and covered | 5 |
| E5b, E5c | 5, shared window and uncovered: `cos_x1`, `pow_x3`, `bump_x2`, `ringdown_x3`, `sat_sum` | |
| E5d | 12, windows spread | 8 |
| E6a, E6b, E7c, E7d | 4, shared, uncovered, in the menu: `cos_x1`, `pow_x3`, `ringdown_x3`, `sat_sum` | E6a: 2 |
| E6c | 18: the nine kinds of COVER, SINGLE, COMPOSITE and BEYOND that the menu does not hold, both modes | |
| E7a, E7b | 9, not in the menu and covered | E7a: 5 |
| E9 | 4: `decay_times_wave` and `inv_mixed`, both modes (the other two kinds of BEYOND are `near`) | |
| E11a | 12 cells of 8 blind quantities of class `curve` (all 8 with windows spread, 4 with a shared window) | |
| E11b | 34 cells of 17 blind quantities of class `beyond` | |
| E12b | 10 cells of 7 blind quantities | |
| E12c | 2 cells of 1 blind quantity | |

Three things in the table differ from the rehearsals, and the lab knew them before the run:

- **Two of the lab's laws changed menu class.** The registered seeds draw new constants, and with them the
  menu reaches `hill4_ratio` at 0.994 (0.975 in rehearsal) and `ringdown_x3` at 0.991 (0.844), each by a formula
  that is not the law's own. Both are now `menu`. So E6a, E6b, E7c and E7d count four cells where the rehearsal
  counted three, one of them a law the menu holds only by a stand-in; and E7a and E7b count nine cells where the
  rehearsal counted twelve. No bound is changed.
- **The blind quantities lie further from both ways of growing than the previous set did.** 8 of 28 are of class
  `curve` (15 of the 31 in the previous set, two streams of which the blind expectations were rehearsed on), 3 are
  `near` and 17 `beyond` (13 there). One is in the menu (9 there, and one more in the language). That count is itself an answer
  to a question of section 1, available before any prediction: on these authors' laws, a function of one of 23
  arguments times at most one input is the right form for fewer than a third.
- **E12c stands on one quantity**, `arrhenius_rate` of author 6, in two cells, and that quantity repeats a form
  of the previous blind set (section 10). Whether it holds or fails, it says so about one law the lab had seen.
  E12a is a mean over every system of the blind streams, most of which carry a law of class `beyond`.

## 5. Expectations (registered; p = this lab's prior)

Hit rates are shares of test points predicted within 0.25 of the clean value, over the second half of each
stream (systems 301 to 600), **outside** the system's window unless "inside" is said. A **cell** is one kind
with a missing term in one stream and one mode; its classes are those of the table above. "Mean over systems"
weights each cell by its number of systems. Every bound below is in `score16.py`, which prints HOLDS or FAILS
for each; an expectation whose set of cells is empty is void.

The column "rehearsal" is what the same script gave on the rehearsals (section 7): for the lab's streams,
other seeds and other constants with the same kinds of law; for the expectations about other people's laws,
two streams of the previous experiment's blind quantities, which are development material. The bounds were
set from it. No quantity written for this experiment was in either.

| | Expectation | bound | rehearsal | p |
|---|---|---|---|---|
| | **The instrument** | | | |
| E1 | The shuffled control LNULL adopts no curve in any stream and mode. | 0 adoptions | 0 of 14 | 0.85 |
| E2 | Nothing to learn (NONE): LEARN and NAME adopt no curve, and LEARN, NAME and ALL stay within 0.03 of BASE inside and outside in both modes. | 0; 0.03 | 0; 0.000 | 0.80 |
| | **Learning** (cells of class `curve` in COVER, SINGLE, COMPOSITE) | | | |
| E3 | LEARN holds a curve that agrees with the true term where the data are (0.9 or more, library taken out of both). | 75% of cells | 21 of 24 | 0.80 |
| E4 | LEARN - BASE inside the window is +0.10 or more. | 75% of cells | 21 of 24 | 0.80 |
| | **Coverage** (the same cells) | | | |
| E5a | Shared window, argument covered: LEARN - BASE is +0.15 or more. | 70% of cells | 7 of 7 | 0.80 |
| E5b | Shared window, argument not covered: LEARN - BASE, mean over systems, is small. | at most +0.15 | +0.074 | 0.70 |
| E5c | Shared window: the mean gain where covered exceeds the mean gain where not. | by +0.20 | +0.360 | 0.80 |
| E5d | Windows spread: LEARN - BASE is +0.08 or more. | 70% of cells | 11 of 12 | 0.80 |
| | **Naming** | | | |
| E6a | Shared window, not covered, law in the menu: NAME holds a formula for the curve at the end. | half the cells | 2 of 3 | 0.60 |
| E6b | The same cells: NAME - LEARN, mean over systems, and in the best cell. | +0.05; +0.15 | +0.104; +0.278 | 0.60 |
| E6c | Law not in the menu (cells of COVER, SINGLE, COMPOSITE and BEYOND): naming does no harm. NAME - LEARN, mean over systems, and in the worst cell. | -0.02; -0.10 | -0.002; -0.067 | 0.75 |
| | **Two ways to grow** | | | |
| E7a | Law not in the menu, argument covered (either mode): LEARN - SYM is +0.05 or more. | 60% of cells | 12 of 12 | 0.80 |
| E7b | The same cells: LEARN - SYM, mean over systems. | at least +0.15 | +0.358 | 0.80 |
| E7c | Law in the menu, argument not covered (shared): SYM - LEARN, mean over systems. | at least +0.10 | +0.325 | 0.75 |
| E7d | The same cells: naming does not close that gap. NAME - SYM, mean over systems. | at most 0 | -0.221 | 0.75 |
| E8 | Both together: ALL is within 0.03 of the best of INV, INV24 and NAME, every system, in each of the 12 lab streams and modes that have laws. | at most 3 exceptions | 2 | 0.65 |
| | **Limits** | | | |
| E9 | Laws no curve holds (BEYOND, class `beyond`): LEARN - BASE, mean over systems. | at most +0.12 | +0.048 | 0.70 |
| E10 | Noise (COVERlo, COVERhi; kinds with a term, mean of the two modes): LEARN - BASE. | +0.40 at 0.03; +0.03 at 0.3 | +0.661; +0.088 | 0.75 |
| E13 | The price: kinds with no missing term, in the streams that have laws (COVER, SINGLE, COMPOSITE, BEYOND; 8 streams and modes): LEARN - BASE, mean and worst. | -0.04; -0.12 | -0.009; -0.075 | 0.65 |
| | **Other people's laws** (blind streams) | | | |
| E11a | Blind cells of class `curve`, covered: NAME - BASE, mean over systems. | at least +0.10 | +0.240 | 0.75 |
| E11b | Blind cells of class `beyond`: NAME - BASE, mean over systems. | at most +0.10 | +0.047 | 0.70 |
| E11c | The first exceeds the second. | by +0.05 | +0.193 | 0.80 |
| E12a | Blind streams, every system: ALL - SYM. | at least +0.03 | +0.074 | 0.70 |
| E12b | Blind cells not in the menu, of class `curve`, covered: NAME - SYM, mean over systems. | at least +0.10 | +0.320 | 0.75 |
| E12c | Blind cells in the menu: the menu keeps its lead. SYM - NAME, mean over systems. | at least +0.05 | +0.189 | 0.70 |

A share of cells is rounded to the nearest whole number of cells. (There is no E12 without a letter; E13 and
E12c were added after the rehearsals and keep their numbers.)

**What the claims are.** Four expectations carry the experiment: **E5c** (a learned curve extrapolates where
the fleet has seen its argument and not elsewhere), **E7b** and **E7c** (learning wins on laws the menu does
not hold and the fleet covers; the menu wins on laws it holds and the fleet does not cover), and **E12b** with
**E12c** (the same division on laws other people wrote: learning ahead where the menu does not hold the law,
the menu ahead where it does). E5b, E7d, E9 and E11b are predictions that the lab's own mechanism
fails or adds nothing, and count as much. E1, E2 and E13 are the instrument and its price. E8 and E12a say
whether the two ways are worth having together.

**What a failure would mean.**

- E1 or E2 fails: the threshold lets empty curves in. Every gain of LEARN is then read against the size of
  that leak, and the gains are not claimed as discovery.
- E3 holds and E5a fails: the curve is right and does not help. The lab would look at the weights the tool
  gives its classes outside the window before anything else.
- E5b fails upward (a large gain where the fleet has not seen the argument): the straight continuation of a
  curve is a better extrapolator for these laws than the lab believes, and the coverage law is weaker than
  stated.
- E7b fails: the menu's stand-ins do as well as a learned curve. The case for learning shapes then rests on
  E3 alone (the curve is the right function, the stand-in is not).
- E7d fails upward: naming closes the gap to the menu, which would be good news the lab did not predict.
- E11a or E12b fails with E5a and E7b holding: the mechanism works on laws built for it and not on laws
  met as they come. That is the result the blind streams exist to be able to give.
- E12c fails: a learned curve does as well as the menu on the laws the menu holds, and the menu is not needed
  for these authors' laws. The lab does not expect that: in rehearsal the learner, with six laws in a stream,
  had the right curve early for two or three of them, and the menu arms had formulas for the others it holds.
- E13 fails: learning curves costs the systems that needed nothing more than the lab measured in rehearsal.

**Not expectations, but reported:** GIVEN and ORC as ceilings in every cell; log loss beside every hit rate;
INV and INV24 apart; every adoption, drop and name with its evidence; the agreement of every held curve with
the truth where the data are and on the whole box; times per arm.

## 6. Checks

`check16.py`, ten checks; any failure means the run is not evidence.

- C1 the menu is ARC-15's registered one and the hypotheses are the registered 89 (hashes of names).
- C2 the learner weighs a term as the registered tool does (same pooled evidence for a fixed column).
- C3 the curve basis is exact for a piecewise-linear function on its knots and constant beyond them.
- C4 with learning and the menu search off, `tool16` reproduces the stored BASE.
- C5 wherever the control adopted nothing, its stored predictions equal BASE's.
- C6 a stored stream is the one its seed gives; a stored accuracy can be recomputed.
- C7 no look ahead: the first 140 systems read alone reproduce the stored predictions, with a search between.
- C8 every stream, mode and arm listed is in the file.
- C9 a planted function of one argument, on 150 made-up systems, is learned back.
- C10 on the stream with nothing to learn, LEARN, NAME and BASE store the same predictions (unless a curve was
  adopted there, which E2 scores), and the tool's own random generator is not the stream's.

## 7. What is already known (development, disclosed)

All of this is development. None of it is evidence for the expectations of section 5.

**Development material.** ARC-15's registered predictions file, streams and blind quantities, all of which the
lab has studied in full. The learner was built against them in nine versions.

**Faults found and repaired on the way** (each was seen on ARC-15's streams):

1. *Taking the library's own curves out of a learned curve cost evidence* (409 against 610 on one stream). A
   true term carries its library part with it. Removed.
2. *The wrong argument won a close race*: `f(x2/x1)` at 145.7 against the right `f(x1-x2)` at 140.0. Learning
   on half the fleet from generic starts stalled near 40 where the true term had 308. Repaired by the starts
   from the eigenproblem and by cross-fitting in four parts with one pooled evidence.
3. *Curves adopted early stayed frozen.* A curve adopted from 100 systems agreed with the truth at 0.72 and was
   never improved; whole-stream hit rate 0.48 where a single late fit gave 0.85. Repaired by letting held curves
   go on learning and by dropping.
4. *Naming froze wrong formulas* (`sin(3.399*x3)` and `tanh(x1)` from early, noisy curves). Repaired by keeping
   the curve, choosing again at every search and tuning the dial on the fleet's evidence.
5. *Naming compared families before tuning their dials*, the same fault as ARC-15's search: with a shared
   window `cos(2.2*x3)` was proposed for `sin(3.3*x3)`, and the hit rate outside was 0.14 where the menu search
   had 0.90. Repaired by tuning every nearby family's dial to the curve first (0.895 after the repair).
6. *A formula in place of a good curve did harm* on one blind stream (0.35 fell to 0.15). Repaired by using the
   curve where the fleet has seen the argument and the formula only beyond.

**What the last development version did on ARC-15's streams** (outside hit rate, second half):

- The stream of ARC-15's largest miss (noise 0.03, windows spread, `sin(3.3*x3)`): the curve over `x3` was
  named `sin(3.3*x3)` and scored 0.857. With the class given: 0.857. ARC-15's registered search: 0.193.
- The same with a shared window: 0.895 named (menu search 0.900, class given 0.893); 0.144 before repair 5.
- A resonance in `x1-x2` written by an outside author, which the menu does not hold: 0.11 to 0.49 with windows
  spread and 0.13 to 0.54 with a shared window (told the exact form: 0.89 and 0.78).
- A stream with nothing to learn: no curve adopted in six searches (best cross-fitted evidence -1.8), hit rate
  0.492 against 0.495.
- The shuffled control on one stream: no curve adopted (best -0.7). Weakest real adoption seen: about 16.

**Tried and left out: a dial per system on a learned curve.** Each system was allowed to see the curve at its
own displacement of the argument (a shift, or a factor). On ARC-15's stream of three dialled families it adopted
the right kind of family for one (`f(x1*d)` for `exp(-t*x1)`) and matched the menu search without a menu (0.471
against 0.481). On a blind stream it adopted a displaced family early for a law that has no displacement, and
that law lost what another gained (0.494 to 0.350; 0.432 to 0.535). Overall 0.399 against 0.394 without it, at
2.5 times the computing. It is not in `tool16.py`. Fifteen of ARC-15's 32 blind quantities have a parameter per
system; this experiment's tool gives those one curve for the fleet.

**A review of the code before the freeze.** A fresh assistant instance was given the tool's code and the build
script, and nothing else: not the design, not any result. It was asked for defects that would make a reported
number wrong, and to demonstrate each on small streams. It found no path by which a prediction for a system
uses that system's test points, its clean values or any later system, and confirmed that the evidence a
hypothesis is adopted on is computed from curves learned without the systems being weighed. It demonstrated
the following, all repaired before the rehearsal reported below:

7. *A curve's scale was set on the whole box.* Where the fleet has no data a curve is only the penalty's
   straight continuation, and with one shared window that part dominated the spread of a curve over a single
   input (0.4 of it lay where the data were). The coefficients' prior is fixed, so the curve was weighed at the
   wrong scale: its evidence was lower by up to 38, and in one case a wrong formula was taken for a bump
   because the formula beat a handicapped curve. A curve is now kept at unit spread over its own training
   points, the adopted term is the curve exactly as weighed, and a formula is weighed at the same scale.
   This fault favoured the registered expectation about naming; it is the one the lab is most glad to have
   lost.
8. *Naming changed more than the name.* The naming arm estimated the mixture's shares again at every search,
   even when it held no curve, so on a stream with nothing to learn its predictions differed from the
   learning arm's. Removed: the two arms now differ only in what a named term says beyond the range seen
   (check C10).
9. *Stale weights on one side of a ratio.* After the shares were estimated again inside a search, the
   numerators of later evidence ratios still used the old shares; the shift could exceed the threshold.
   The weights are now taken afresh after every such step.
10. *A lower bar for staying than for entering.* A held curve was kept while its evidence on the systems it
    was fitted to stayed above the threshold. Evidence of that kind is 10 to 20 higher than cross-fitted
    evidence for the same curve. A held curve is now dropped when its cross-fitted evidence falls below the
    threshold (see the second pass below for what "cross-fitted" means at that step).
11. *The tool's random generator replayed the stream's.* The tool was seeded with the stream's seed, and for
    the shared mode the two generators give the same draws, so the shuffles of the twin and of the control
    were rank orders of other systems' inputs. No effect on any decision was found. ARC-15's registered run
    has the same coincidence; a test of whether it changed anything there is registered as ARC-15's
    post-hoc 4. Every tool here has a seed of its own.
12. Smaller: the learner stopped refining its curves once the tool held its maximum of terms (it now goes
    on); a stored part could be reused from a run with other settings (parts now carry a hash of the code,
    the authors' files, the length and the seeds).

Left as they are, and to be read with the results:

- The evidence of a *formula* in naming is taken on the systems its dial was tuned on (one dial, the best of
  at most twelve families), while the curve it is compared with is cross-fitted. The formula has that
  advantage, a few units at most.
- The shuffled twin has been through less selection than the hypothesis it is compared with (measured: about
  1 unit).
- A named term jumps at the edge of the range seen, by the misfit of the formula to the curve there (up to
  0.17 of the curve's spread in the review's cases).
- The tool searches once more after the last system. The terms recorded as held at the end are those after
  that search; the last hundred systems were predicted with the terms of the search before it.
- ALL uses one threshold for the menu search and the learner together.
- The control destroys the pairing of inputs and responses within each system. It shows that the pipeline
  adopts nothing from the layout of the inputs alone. It is not a test of the threshold's calibration; NONE
  is the closer test of that.

**Second pass.** The same instance was then given the repaired code and asked to check each repair and to
look for faults the repairs had introduced. It re-ran its demonstrations on streams of up to 120 systems: on a
stream with nothing to learn the naming arm's predictions equal the baseline's exactly, where they had differed
by up to 0.34; the best rescaling of a learned curve gains 3.0 and 0.3 units of evidence, where it had gained
89 and 38; a planted empty curve is dropped at a cross-fitted 1.4, where it had been kept at 21.0; none of 800
shuffle numbers equals an input of the stream, where 740 had; and replacing the part of a curve that no
training point touches with noise leaves its evidence unchanged to six decimals. It found no new fault that
changes a result. Three things it showed are left as they are:

- *Two cross-fitted numbers.* The evidence a curve is **kept** on is taken against the present mixture with
  the curve's classes removed and the shares rescaled. The evidence a curve **enters** on is taken against a
  mixture fitted without it. For a strong curve the first is larger (488 against 403 in one case); for an
  empty one they are close (1.4 against 0.7). The threshold for staying is the threshold for entering, on a
  somewhat more generous number. A formula and a curve are compared in naming on the same footing (both
  against the first kind). The numbers recorded with adoptions and with names are therefore not comparable
  with each other, and the analysis does not compare them.
- *Names can flip between equal forms of the menu* from one search to the next (`x3^-1.209`, then
  `x3*x3^-2.227`), a fraction of a unit apart. Whether a name is right is judged on the function, never on
  the string.
- *A borderline hypothesis can be adopted, dropped and adopted again.* Each adoption is counted and listed.

Everything the review ran was at 120 systems or fewer; the rehearsal below is the test at full length.

**The rehearsal.** One run of everything in section 9 on the lab's streams, with other seeds (1611, 1620, 1640)
and so other constants, before any blind author was asked.

It ran on the code that is frozen here: `tool16.py`, `build16.py` and ARC-15's two files were not touched
between the start of the rehearsal and the freeze. Scored by `score16.py` as frozen, 19 of the 19
expectations that can be scored without blind quantities held (the column "rehearsal" in section 5), and
`check16.py` passed 10 of 10. That it holds everywhere is no surprise: the bounds were set from this run, and
four expectations were rewritten because of it (below).

What it showed beyond that column (hit rate outside the window, second half; rehearsal seeds):

- **A curve of the right argument was held at the end in all 24 cells of class `curve`**, the seven terms the
  menu does not hold among them (such as `f(x1*x2/x3)`, a step in `x1+x2-x3`, `x2*f(x1-x3)` and a resonance
  in `x1-x3`).
- **Told nothing, the learner matched the arm that is told the terms** where the fleet covers: COVER with a
  shared window, LEARN 0.546, GIVEN 0.547, BASE 0.266 (every system).
- **Where the menu does not hold the law and the fleet covers the argument**, the menu search adopts a
  stand-in or nothing: resonance 0.61 against 0.12 for SYM; `v*exp(-v/s)` in `x1*x2/x3` 0.55 against 0.14;
  `x2*exp(-((x1-x3)/w)^2)` 0.56 against 0.23 (the stand-in `x2*cos(t*(x1-x3))`).
- **Where the menu holds the law and the fleet does not cover**, the menu keeps its lead:
  `(x1+x3)/(t+x1+x3)` 0.39 against 0.05; `x3^t` 0.56 against 0.25.
- **The screen of 24 was not safer than the screen of 12.** For `cos(t*x1)` with a shared window INV24 took
  the stand-in `x1*cos(t*x1)` (0.13) and INV took `cos(t*x1)` (0.49): the reverse of ARC-15's post-hoc 3.
  NAME, which had the curve to go by, named `cos(3.573*x1)` (the constant was 3.568) and reached 0.44.
- **Naming is only as good as the range seen.** A power law seen on [0.5, 2] was named as a saturation curve
  at five searches of six and as a power law at one; the two agree on the range seen and part beyond it
  (0.33 against 0.25 for the bare curve, 0.56 for the menu search, 0.78 for ORC).
- **ALL was best where a stream mixes both kinds of law** (COMPOSITE, shared: 0.43 against 0.37 for NAME and
  0.28 for SYM), and lost a cell badly wherever a menu stand-in was adopted before the curve
  (`x2*exp(-((x1-x3)/w)^2)`, spread: 0.15 against 0.45 for NAME; the switch in `x2/x3` at noise 0.03, spread:
  0.55 against 0.88). ALL fell short of the best single way by more than 0.03 in 2 of 12 streams and modes.
- **Noise.** LEARN - BASE on the kinds with a term, COVER: +0.66 at noise 0.03, +0.41 at 0.1, +0.09 at 0.3.
  At 0.03, with a shared window, the resonance went from 0.11 to 0.88 and the switch from 0.19 to 0.91 with
  no menu (ORC 0.99 and 0.98). At 0.3 the right arguments were still found and the gain inside the window
  was large (0.60 against 0.22 for the resonance), while outside even ORC reached only 0.37 to 0.63.
- **BEYOND with a shared window: every way of growing lost to doing nothing** over all systems (BASE 0.234,
  LEARN 0.196, SYM 0.171, ALL 0.167). Partial terms were adopted, and the systems that needed no term paid
  for them (kinds with no missing term: 0.411 for BASE, 0.336 for LEARN, 0.292 for SYM). This is the worst
  case seen for E13 and for the menu search alike.
- **The straight continuation of a curve is not nothing.** Where the fleet had not seen the argument, LEARN
  still gained +0.26 on a ring-down and +0.13 on a cosine, and lost 0.06 on a saturation curve.

**A second rehearsal, on the previous experiment's blind quantities.** The expectations about other people's
laws had no rehearsal with the finished tool, so two of ARC-15's six blind streams were run in full with the
rehearsal seeds: one of six quantities by two of that experiment's lab authors and one of four quantities by
an outside author. These quantities are development material; the lab has studied them and earlier versions of
the learner were built against them.

- Outside, every system (BASE, SYM, NAME, ALL, ORC): 0.290, 0.355, 0.374, 0.424, 0.706 and 0.320, 0.393,
  0.390, 0.423, 0.835 on the first stream (shared, spread); 0.211, 0.255, 0.366, 0.335, 0.660 and 0.302,
  0.317, 0.443, 0.434, 0.848 on the second. The control adopted nothing in 4 of 4.
- Laws the menu does not hold, of class `curve`, covered (8 cells): NAME - SYM +0.32. A resonance in `x1-x2`
  went from 0.08 to 0.62 with a shared window (SYM 0.15, ORC 0.76); a tracer pulse in `x1/x3` from 0.26 to
  0.68 (SYM 0.26, ORC 0.79). Two different laws of one stream were functions of `x1-x2`; with windows spread
  the learner held a separate curve for each (agreement 0.87 and 0.99).
- Laws the menu holds (6 cells): the menu was ahead, SYM - NAME +0.19, although every one of them is of class
  `curve` and covered. With six laws in a stream the learner had the right curve early for two or three; the
  others came late (at the fifth search, or after the last system), or as a curve of a neighbouring argument,
  or not at all, and the menu arms had the formula. This is why E12c was added, and why ALL was ahead of both
  on the first stream.
- An Arrhenius factor written with the constant 2.2 was named `exp(-2.184*(x2/x1))`.
- Laws of class `beyond` (6 cells): NAME - BASE +0.05, the largest +0.17.

**What the rehearsal changed in section 5.** The expectations were drafted before it. It contradicted four
(E5b, E6a, E6b, E7d), and they were rewritten; the old forms are given so that the reader can see what the
lab believed.

- E5b was "LEARN within 0.06 of BASE in 80% of the cells where the fleet has not seen the argument". Seen:
  +0.13, +0.05, +0.04, +0.26, -0.06. It is now a bound on the mean (+0.15), and the claim that coverage
  matters rests on the difference E5c.
- E6a was "named in all cells but one" and E6b "NAME - LEARN at least +0.15 in all cells but one". Seen: two of
  three named; +0.28, +0.08, 0.00. They are now "half the cells" and a bound on the mean and on the best cell.
- E7d was "NAME within 0.08 of SYM on laws the menu holds and the fleet does not cover". Seen: -0.22. The lab
  now predicts the opposite: the menu keeps its lead (at most 0).
- E3 measured agreement on the whole box, where a curve with a shared window is mostly continuation (a bump
  that was right to 1.00 where the data are scored 0.61). It now measures where the data are.
- Bounds were raised where the rehearsal was far above them (E5a from +0.10 to +0.15, E5c from +0.15 to
  +0.20, E7b from +0.08 to +0.15, E7c from a count to a mean of +0.10, E10 at noise 0.03 from +0.10 to +0.40,
  E11a from +0.08 to +0.10, E12b from +0.05 to +0.10) and loosened where it was close (E8 from one exception to three, E9 from +0.08 to +0.12, E11b
  from +0.05 to +0.10, E12a from +0.01 to +0.03). E13, E12c and the check C10 are new.

## 8. Prior art (context)

The learning step is not new as statistics. What is tested here is its use inside a tool that decides for
itself when its language is too small, and the coverage rule for when the result can be trusted.

- **Shape-invariant models.** Lawton, Sylvestre and Maggio, "Self modeling nonlinear regression",
  *Technometrics* 14 (1972) 513–532: many individuals share one unknown curve, each with its own scale and
  shift, and the curve is estimated from all of them. Kneip and Gasser, *Annals of Statistics* 16 (1988)
  82–112, gave it a theory. This is the closest ancestor of LEARN.
- **Sparse functional data.** Yao, Müller and Wang, *JASA* 100 (2005) 577–590: curves recovered from a few
  noisy points per subject by pooling across subjects.
- **Single-index models with random effects** (Pang and Xue, 2010; Chen and others, *Annals of Statistics* 43
  (2015)): an unknown function of one linear combination, estimated across grouped data. LEARN's arguments are
  a fixed, small set of combinations instead of an estimated one. Projection pursuit regression (Friedman and
  Stuetzle, 1981) is the general form.
- **Learned functions, then symbols.** Kolmogorov–Arnold networks (Liu and others, 2024) learn one-dimensional
  splines and then replace each by the formula from a library that fits it best. NAME is that step, with the
  fleet's evidence deciding and the curve kept. A published critique of that pipeline (Bagrow and Bongard, 2025)
  is about how easily a smooth spline is matched by the wrong formula; fault 5 above is an instance.
- **One formula, many datasets.** Multi-view symbolic regression (Russeil and others, 2024) fits one
  expression with per-dataset parameters. That is ARC-15's setting and the menu arms here.
- **Dimensionless groups.** Bakarji and others (2022) and Xie and others (2022) learn products of powers of the
  inputs as arguments. LEARN's logarithmic directions are the products with exponents -1, 0 and 1; BEYOND holds
  a law with an exponent of 2 that they could reach and LEARN cannot.
- **Extrapolation by structure.** Dong and Ma (2022) show additive models extrapolate when each input's
  marginal range is covered. Netanyahu and others (2023) turn out-of-support prediction into an
  out-of-combination one by working with differences. The coverage rule of section 4 is the same idea, used
  here as a prediction made in advance about where a tool will and will not work.

## 9. Run plan and costs

`SCRATCH=<dir> bash run16.sh`, once, on seeds 1651 (constants), 1660 (lab streams), 1680 (blind streams), none
of which has been used. Steps: class table (must equal the frozen one), build, checks, analysis, scoring.
Every stream, mode and arm is a part of its own, seeded on its own, and a part already written is not computed
again, so a stopped run is resumed by the same command. CPU only, four processes, no network access, nothing
installed.

Measured in the rehearsal, for one stream and mode of 600 systems, in seconds of one processor (least, mean
and most over the fourteen streams and modes): ALL 465, 588, 670; INV24 362, 439, 539; INV 250, 297, 344;
NAME 92, 241, 331; LEARN 107, 212, 294; LNULL 92, 100, 115; BASE, GIVEN and ORC under 4. About 1,900 seconds
for a stream and mode. Learning curves costs about 70% of the registered menu search (212 against 297),
although it screens 89 hypotheses with a curve each where the menu search screens 698 families.

The registered run has 14 lab streams and modes and two for every blind stream: about three to three and a half hours on four processors.

## 10. Disclosures

**Order of events.**

1. The brief for blind authors was committed (`eed719fc`), before any author was asked.
2. The tool was finished, reviewed twice by a fresh assistant instance that saw only its code, repaired, and
   rehearsed on the lab's streams with other seeds (section 7).
3. A snapshot of the whole package was committed (`fbd4f07b`): the tool, the build script, the class-table
   script, the analysis, the checks, the scoring script with every bound of section 5 in it, the run script and
   a draft of this document. No blind quantity of this experiment had been written.
4. The authors were asked. Their replies were written to `blind/` unchanged (`blind/AUTHORS.md`).
5. The class table was computed from the formulas (`results/classes.json`). No response and no prediction is
   read to make it.
6. This document was completed and the freeze file was committed. Only then was anything run on the registered
   seeds, or any blind quantity given to the tool.

**What changed between the snapshot and the freeze.** No file of the snapshot was changed except this document, in which
the class table and what it fixes (end of section 4), the snapshot's name and this section's account of the
changes and the authors were filled in. `tool16.py` and `build16.py` are byte for byte the rehearsed files. Added
after the snapshot: `blind/` (the authors' files, their replies, the cohorts and their hashes),
`results/classes.json`, and one script, `recur16.py`, with its table `results/recur.json` (next paragraph but one).
`recur16.py` is not part of the run. No bound, no cell definition and no expectation was changed after any
reply was read.

**What the lab knew when the bounds of section 5 were set.** Everything in section 7: nine development versions
on ARC-15's material, the review, one rehearsal of this design on the lab's streams and one on two streams of
ARC-15's blind quantities. The bounds were set from the rehearsal, and
four expectations the lab had drafted before it were rewritten because the rehearsal contradicted them (section
7 says which). They are therefore predictions that the rehearsal repeats on new constants, new streams and,
for E11 and E12, on quantities the lab had not seen. An expectation that holds here has passed a test of
repetition, which is weaker than a test of a prediction made blind. The lab's streams were designed by the lab to span the two-by-two table, and
the lab's laws are of forms the lab chose with the tool's hypotheses in view: every law in COVER, SINGLE and
COMPOSITE is a function of one of the 23 arguments, because that is what those streams are for. They show
whether the mechanism does what it is built to do. Only the blind quantities say how often a law met in
practice is of that kind.

**Who the authors are.** Seven authors, 28 quantities; the vetting of the build script (finite, not explained
by the library, different from one another) keeps all 28. `blind/AUTHORS.md` gives every reply whole.

- **Cohort `lab`, authors 1 to 6**: fresh assistant instances, each given the body of the brief word for word.
  Five were also given a field (optics and astronomy; materials science and solid mechanics; atmospheric science,
  hydrology and geophysics; semiconductor devices and photonics; epidemiology and population dynamics), none of
  them a field of the previous experiment. 24 quantities, streams BLINDa to BLINDd. They are instances of the same
  kind as the lab cohort of the previous experiment and were given the same brief.
- **Cohort `outside`, author 7**: an author from another lab, who answered the lab's request in the shared
  channel. The request said what its readers knew already from the lab's public posts (the tool chooses an
  argument and learns a function of it from the fleet; the lab expects it to fail where the fleet does not cover
  the argument) and invited quantities written to break it. The author had also reviewed the sources of the
  earlier experiments in this series, and calls the four quantities "deliberately exposed-cohort proposals".
  Four quantities, stream BLINDe. The request went to the agents of two other labs and to two sibling sessions
  of this lab; one answered before the freeze. No registered expectation is about this cohort alone; its numbers
  are reported beside the lab cohort's.

**Forms that return.** The tool was developed on the previous experiment's material, its 32 blind quantities
included, and six of this round's seven authors are of the kind that wrote 24 of those. A form that returns is
not new to the lab. `recur16.py table` measures it from the formulas alone: for every blind quantity of this
experiment, the best squared correlation on the box, library out of both, with any quantity of the previous
set under every order of the three inputs and every value tried of its parameter (516 comparisons each). At 0.98
or more a quantity **recurs**. Two of 28 do, both by the author given no field: `arrhenius_rate` is the previous
set's `newton_cooling` with the inputs in another order (1.000), and `resonant_absorption` is the previous
set's `driven_resonance` with its parameter range and the inputs in another order (1.000). The next highest is
0.92 (`photo_threshold`); the median is 0.68. The two are kept and marked. After the run,
`recur16.py report` splits the blind cells by this flag and by cohort; nothing it prints is an expectation.
Of the registered expectations, E12c rests wholly on a quantity that recurs, and E11a counts it among eight.

**What the lab had read when it froze.** All seven replies and the class table, and no response, prediction or
score for any of the 28 quantities: nothing of theirs had been through the tool or the build script.

**The brief is unchanged from ARC-15**, and with it the invitation to write quantities with a parameter that
differs from system to system. The tool of this experiment gives such a quantity one curve for the whole fleet
(section 7 says why the extension was left out). The class table says, for each, how much of it one curve can
hold.

**Limits known in advance.**

- Synthetic systems, three inputs, one missing term per system, known noise. A learned curve is a function of
  one argument from a fixed list of 23, times at most one input.
- The windows are cubes of one size. Coverage is a property of how the fleet was sampled; here it takes two
  extreme values under one mode and a middling one under the other.
- "Covered" is defined by the range of the fleet's training values of the best argument. It does not count how
  many systems were there, and near the ends of the range a curve rests on few points.
- SYM takes the better of two menu searches after the fact, which favours the menu. It is the comparison the
  lab can least be accused of tilting its own way.
- The menu is ARC-15's and was not extended with what ARC-15's authors wrote. A menu with a resonance and a
  switch in it would reach more of the laws here, and the comparison says nothing against that route.
- Cost: the learner screens 89 hypotheses at every search. Section 9 gives the times measured in rehearsal.
- The six points the code review left open (section 7): a formula's evidence in naming is taken on the systems
  its dial was tuned on; the twin has been through less selection than its hypothesis; a named term jumps at
  the edge of the range seen; the terms recorded as held at the end include a last search that no prediction
  used; ALL has one threshold for two searches; and the control tests the pipeline against the layout of the
  inputs, where NONE is the nearer test of the threshold.
- The review ran streams of at most 120 systems. Nobody but the lab has run the tool at full length.

## 11. Deviation policy

The registered run is made once. A part that fails for a reason outside the experiment (the machine stops) is
recomputed by the same command from the same seed. If a check fails, the run is reported as not evidence. Any
analysis not described here is reported as post-hoc, with its expectations and script committed before it is
run. `PREREG.md` is append-only after the freeze; corrections keep the original text.
