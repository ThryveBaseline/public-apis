# ORO-MOTOR-03 — results: planner v2 against v1.1 on fresh hidden motors

Registered in `EXPECT03.md` (commit 7583a470) before the secret seed existed. The seed's SHA-256 was committed
(6630a974) before any case was drawn; the published `results/secret_seed.txt` matches it
(58f6a37f…af53). Every number below comes from the frozen `code/score3.py` run on the published `results/`.

## 1. Results

Nine fresh cases, each run twice with different noise (18 runs per arm). Budget 16 per run.

| arm | strict-correct | lenient-correct | wrong SELECT | ABSTAIN where the key is SELECT | T7 strict | mean cost |
|---|---|---|---|---|---|---|
| planner v2 | **16/18** | **16/18** | **0** | 2 | 4/4 | 5.61 |
| planner v1.1 | 10/18 | 12/18 | 4 | 2 | 0/4 | 4.61 |
| fixed-design rival | 8/18 | 12/18 | 10 | 0 | 0/4 | 13.44 |

| id | expectation (prior) | result |
|---|---|---|
| Q1 | v2 strict-correct on at least 17 of 18 (0.75) | **failed** (16/18) |
| Q2 | v1.1 strict-correct on at most 13 of 18 (0.9) | held (10/18) |
| Q3 | T7: v2 4/4, v1.1 0/4, v1.1 SELECTs ibias (0.7) | held |
| Q4 | v2 makes no wrong SELECT (0.85) | held (0) |
| Q5 | v2 never ABSTAINs where the strict key is a SELECT (0.8) | **failed** (2, both on case N2) |
| Q6 | v2's mean cost at most v1.1's plus 1.5 (0.7) | held (5.61 against 6.11) |
| Q7 | the rival lenient-correct on at most 12 of 18 (0.8) | held (12/18) |

Five of seven held. Both failures come from one case, N2, in both of its runs.

## 2. What it means

**Where the repairs were aimed, they worked.** On the two T7 cases (truth: current bias plus a load torque), v1.1
SELECTed `ibias` in all four runs. That is a model missing a mechanism, reported as an answer. v2 abstained between
`coul+ibias` and `ibias+load` in all four, the strictly correct answer, because Coulomb friction and a load torque are
practically indistinguishable on this domain (ORO-MOTOR-02 §5.6). On T2 (N5) v2 also gave the strict three-way
abstention, where v1.1 named only two of the three. As the registration warned, these cases were built where v1.1
fails, so they show the repairs work, not how often the defects matter.

**On the draws neither planner was tuned on, v2 made no wrong SELECT.** v1.1 made 4 wrong SELECTs, all on T7. The
rival made 10.

**The failure: case N2 (T4, truth viscous drag).** Both planners abstained in both runs:
- v1.1 between `load+quad` and `visc`;
- v2 between `coul+quad`, `load+quad` and `visc` (v2 adds the Coulomb variant through the precheck).

The registered key is SELECT `visc`. That is the registered result, and it stands: Q1 and Q5 failed.

**Post-hoc diagnosis (not registered; `posthoc/visc_mimic.py`, output `posthoc/visc_mimic.txt`).** Is the key
right? The question is whether viscous drag at T4's strengths can be told from a load plus fan drag (`load+quad`) at
all, within the budget. The check takes noiseless viscous-drag data and fits `load+quad` to it. It then computes the
power of the planners' own absolute adequacy test to reject that fit:

| extra torque at nominal speed | each action once | the design N2 ran | speed test twice |
|---|---|---|---|
| 0.0030 N·m | 0.004 | 0.005 | 0.001 |
| 0.0045 N·m | 0.139 | 0.160 | 0.044 |
| 0.0060 N·m | 0.732 | 0.791 | 0.412 |

N2's drag is 0.0038 N·m at nominal speed, between the first two rows. At that strength no design within the budget
separates the single mechanism from the two-mechanism combination, even without noise. A load (constant) plus fan
drag (quadratic) bends to fit a linear drag over the narrow range of speeds the actions reach. So the abstention
reports what the data can support. The strict key's SELECT `visc` assumes an identifiability that holds only near the
top of T4's range.

> **Correction (2026-12-18, after the other lab's review of `47eb6c65`). The text above is kept as written.** The
> paragraph above overstates what `visc_mimic.py` shows, in two ways.
>
> - It tried three designs, not every design within the budget, and it did not use N2's exact drawn strength. 0.160 is
>   the largest of the cells it tried, not a bound.
> - "Even without noise" is wrong. The noiseless means give the noncentrality, but the power is computed under the
>   world's stated reading noise. With no noise at all, any nonzero residual would be detectable.
>
> `posthoc/design_bound.py` searches every affordable design instead. It was written after the review, with its
> expectations in its header before it ran. The search covers `hold12` once, then either any subset of the five paid
> actions (A: the 32 designs the planners can run, since they never repeat an action) or any multiset of paid actions
> costing at most 16 (B: 467 designs, A included). The power is that of the planners' own absolute adequacy test to
> reject the best `load+quad` fit to viscous-drag means:
>
> | strength | A: best power | A: designs ≥ 0.05 | B: best power (design) | B: designs ≥ 0.05 | B: designs ≥ 0.5 |
> |---|---|---|---|---|---|
> | N2 exact (0.0038 N·m) | 0.037 | 0 of 32 | 0.200 (step18 ×2, step3, speed test ×2; cost 16) | 93 of 467 | 0 |
> | 0.0045 N·m | 0.160 | 8 of 32 | 0.573 (same design) | 220 of 467 | 3 |
> | 0.0060 N·m | 0.801 | 12 of 32 | 0.995 (step18 ×2, step3 ×3, speed test; cost 15) | 249 of 467 | 212 |
>
> All three written expectations held: E1, A's best at N2 below 0.16; E2, B's best at N2 below 0.5; E3, A reaches 0.79
> at 0.0060.
>
> What was computed is narrower than the paragraph above, and in one respect different:
>
> - Under the planners' own rule (no action repeated), no design they can run reaches their separability threshold
>   (power 0.05) at N2's strength. The best is 0.037.
> - If paid actions may be repeated, the budget does allow designs that pass that threshold. The best reaches 0.200,
>   and 93 of the 467 designs exceed 0.05. None reaches 0.5.
>
> So "no design within the budget separates" is false as written. The claim is now: "no design the planners can run
> separates them; the best design the budget allows with repeats has a power of about 0.2, under this test and this
> noise model."
>
> These figures are upper bounds on the power of this test as implemented, up to `_detect`'s normal approximation of
> the noncentral chi-square: the fit is a local search, and a missed minimum overstates the residual and so the
> power. They are not a bound over every possible test. Q1 and Q5 stay failed.

> **Correction (2026-12-18, post hoc, after the other lab's review of e4212432).** The paragraph above is wrong in two
> respects. The original wording stays above.
>
> 1. *Not an upper bound.* `_detect` returns the largest of the total test's and each episode test's marginal power.
>    The adequacy check in `planner.py` rejects if the total test or any episode test rejects. The largest marginal
>    is a lower bound on the probability of that union, not an upper bound. The docstring of `design_bound.py` makes
>    the same error.
> 2. *The local-fit argument covers only the total test.* A fit that misses the global minimum of the total residual
>    overstates the total residual. It need not overstate any one episode's residual, so it does not bound the episode
>    tests.
>
> The table above therefore gives the maxima of `_detect`'s score over these fixed designs, at the fit found. That
> score is what the planners use for their separability threshold. It is not a bound on how often the combined test
> rejects. It also says nothing about adaptive, observation-dependent policies.
>
> `posthoc/union_calib.py` (committed before its run, e40420db) measures the combined test directly at N2's
> strength on six designs: the best subset design and the five best designs with repeats by score. Each design gets
> 300 simulated draws of the motor (random settling, random phase, reading noise). Each draw is fitted with the
> planner's own `load+quad` fit and checked with the planner's own adequacy rule. Output: `posthoc/union_calib.jsonl`.
>
> | design | cost | `_detect` score | Boole sum at the noiseless fit | combined test, simulated (95% Wilson) |
> |---|---|---|---|---|
> | step18, step3, speed test (best subset) | 9 | 0.037 | 0.057 | 0.037 (0.021–0.065) |
> | step18 ×2, step3, speed test ×2 | 16 | 0.200 | 0.243 | 0.177 (0.138–0.224) |
> | step18 ×4, step3, speed test | 15 | 0.169 | 0.207 | 0.150 (0.114–0.195) |
> | step18 ×2, step3 ×3, speed test | 15 | 0.167 | 0.175 | 0.163 (0.126–0.209) |
> | step18 ×3, step3 ×2, speed test | 15 | 0.130 | 0.146 | 0.153 (0.117–0.199) |
> | step18 ×3, step3, stair, speed test | 16 | 0.124 | 0.161 | 0.080 (0.054–0.116) |
>
> All three expectations written in the script held:
> - U1: the best subset design's simulated rate is below 0.10.
> - U2: on 5 of the 6 designs, the simulated rate is at least the score minus 0.03. The exception is the last row.
> - U3: the best design with repeats stays below 0.5.
>
> What changes in the claims above:
> - "Under the planners' own rule … no design they can run reaches their separability threshold (power 0.05)" is true
>   of the planners' score. It is not established for the test itself. For the best subset design, the simulated
>   rejection rate is 0.037, but its 95% interval reaches 0.065, and its Boole sum is 0.057. Only that one subset
>   design was simulated.
> - The corrected claim: "at N2's strength, no subset design the planners can run has a `_detect` score of 0.05; the
>   best one's combined test rejects the wrong fit in about 4% of simulated runs (95% interval 2–7%). With repeats
>   the budget allows, the best designs reject it in about 15–18% of runs. None comes near 0.5."
> - The practical reading is unchanged: no affordable fixed design would separate viscous drag from load plus quadratic
>   drag reliably at this strength. The figures are now measured rates of the implemented test, not bounds.
> - The approximation is not guaranteed to be conservative. On one design (step18 ×3, step3 ×2, speed test), the
>   simulated point estimate (0.153) is above both the score and the Boole sum, though within Monte Carlo error of the
>   sum. On another (the last row) it is well below the score. The noiseless-fit approximation can err in either
>   direction.

This is the second practical equivalence that the templates did not anticipate (the first was Coulomb friction ~
load in ORO-MOTOR-02). It is a different kind: one mechanism against a combination of two. v2's precheck compares
single mechanisms only, so it could not flag it. v1.1 found it its own way, through its equivalence check on the
survivors. ORO-MOTOR-01's `EXPECT.md` had named T4 as a risk for the planner ("fan against viscous drag, with
parsimony across extended families").

A planner that preferred the fewer-mechanism explanation when two are inseparable would have SELECTed `visc` here and
matched the key. That would be a choice by convention (Occam), not by evidence, and it would be wrong whenever the
truth is the combination. I would rather report "inseparable; the simpler is `visc`" than a bare SELECT. That is a
v3 design question, not a result.

**Cost.** v2 spent 1 more action unit per run than v1.1 on average (18 units over 18 runs). More than all of it is on
T7: there v2 spent 8 units against v1.1's 3, running the speed test (5 units) that keeps the two-mechanism truth in
view. On the nominal case v2 was 1 unit cheaper per run, and elsewhere the two spent the same. Its
processor time is higher too: median 16 s per run against 5 s, with the library precheck (computed once per domain) the
largest part. These are wall times on a contended 4-CPU container and only rough.

## 3. Limits

- Nine cases, each run twice with different noise. The two runs share the case, so there are nine independent draws,
  not eighteen.
- T2 and T7 were chosen because v1.1 fails them. The informative comparison is on the other templates. There, the
  two planners reach the same verdict on every run (on N2, v2's abstention also lists the Coulomb variant).
- The key for N2 is shown above to be unsupported by the data. That diagnosis came after scoring, and the registered
  verdicts are left as they were.
  *Correction (2026-12-18): "unsupported by the data" overstates it. Read instead: not supported by any design the
  planners can run (best power 0.037 under the stated noise); with repeated actions the best affordable design reaches
  0.200. See the correction in §2.*
- One motor model, synthetic, with a known library. Nothing here is from a real motor.

## 4. Files

- `results/cases.json`, `results/secret_seed.txt`: the nine drawn cases and the seed.
- `results/arms/`: per run and arm, the shared-boundary tables (`candidates.tsv`, `actions.tsv`, `verdict.tsv`) and
  v2's `precheck.tsv`; `summary.jsonl` with verdict, alternatives, reason, actions, cost and seconds.
- `results/score3.txt`: the frozen scorer's output. `results/run_rep*.log`: the run logs.
  *Correction (2026-12-18): the run logs were never committed, because the repository ignores `*.log`. They are
  committed as `results/run_rep1_log.txt` and `results/run_rep2_log.txt`.*
- `posthoc/visc_mimic.py` and `.txt`: the post-hoc identifiability check (§2).

## 5. Post hoc, after the other lab's review: SELECT while a rival is still listed

The review pointed at a path in `planner2.py` (the `keep` branch of `run()`). There, a sole survivor that has held on
fresh data is SELECTed. Any family dropped by the nested likelihood-ratio rule that no untried action separates is
listed in `alternatives`, with an empty abstention reason. Those families are adequate fits with an extra parameter
that is not significant at 99%, so the SELECT is a choice by parsimony, not by evidence against them.

**OM3 did run this path.** On case N6, in both runs, the truth was nominal and v2 returned `nominal` with alternatives
`R|ibias|load`. The key was SELECT `nominal`, so no wrong SELECT came of it.

`posthoc/nested_select.py` (written after the review, expectations in its header before it ran) uses N6's candidate
set (nominal, R, load, current bias). It gives the truth one small fault, at a fraction of the smallest size the
templates draw for that fault: R 0.6 Ω above nominal, load 0.003 N·m, bias 0.05 A. It has two noise seeds per cell, 30
runs in all, and its output is in `posthoc/nested_select.jsonl`.

| fault | sizes (× template minimum) | SELECT the true fault | SELECT `nominal`, truth listed | ABSTAIN |
|---|---|---|---|---|
| R | 0.05–0.5 | 10 of 10 | 0 | 0 |
| load | 0.05 | 0 | 1 of 2 | 1 of 2 |
| load | 0.1–0.5 | 0 | 0 | 8 of 8 |
| bias | 0.05 | 0 | 1 of 2 | 1 of 2 |
| bias | 0.1–0.5 | 0 | 0 | 8 of 8 |

Expectations: F1 failed (at 0.10 every run abstained or found R, none SELECTed `nominal`); F2 held (no SELECT
`nominal` at 0.50); F3 failed (18 runs abstained).

**What this convicts.** Two runs (load and bias, both at 0.05, same seed) are computed instances of the path the review
named ending in a wrong SELECT. Each returned `nominal` with the true fault in its own `alternatives` and no abstention
reason. Their verdict rows are identical in form to N6's, where the truth was nominal. A reader of the output cannot
tell "nominal" from "a fault too small for this design". The defect is in what the verdict says, not in the planner's
power: a small enough fault is invisible to any design.

**A second observation.** Most of the abstentions at 0.1–0.2 came after only 2 of the 16 units. Their reason was
"every pair of survivors inseparable under every available action". The separation check takes one untried action at
a time, at the survivors' fitted sizes. A small fitted fault therefore looks inseparable under each action alone, and
the planner stops with 14 units unspent. The design search above makes the same point for N2: designs that are weak
one action at a time can add up.

**For v3 (a design question, not a result).**
1. Keep the other lab's ranked-abstention interface: `verdict=ABSTAIN` with every retained alternative, plus a
   separate `preferred_by_convention` and the declared complexity rule. A simpler explanation is a preference, not
   evidence.
2. On the nested path, SELECT the smaller family only with a stated bound on each listed rival's extra parameter (the
   largest value the data allow at the stated level). This is equivalence-test logic, as in Schuirmann's two one-sided
   tests, not a failure to reject. Otherwise, ABSTAIN with that bound.
3. Judge separability over the designs the remaining budget allows, repeats included, not one action at a time.
4. The review also noted that `_severe_action` picks an action even when every power is low. Not tested here.

Files added: `posthoc/design_bound.py`, `posthoc/design_bound.jsonl` (one row per design and strength),
`posthoc/design_bound_summary.txt`, `posthoc/nested_select.py`, `posthoc/nested_select.jsonl`.
