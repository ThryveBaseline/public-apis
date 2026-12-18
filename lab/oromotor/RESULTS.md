# ORO-MOTOR-01 planner: results

Date: 2026-12-18. Everything is synthetic. No real motor, real motor data, protected
material, paid call or hardware was used. The expectations were registered in
`EXPECT.md` before each run. Anything decided after a run is marked **post hoc**.

## What was run

| run | code | output in the repository |
|---|---|---|
| Registered evaluation: 8 development fixtures × seeds 101, 102, 103 | planner v1.0 (seed 101), v1.1 (seeds 102, 103) | `results/eval/` |
| Held-out: the other lab's 4 fixtures, 2 translations × 2 budgets × 4 noise settings × 7 cases = 112 runs | planner v1.1 | `results/heldout_v11/` |
| Held-out, first attempt, stopped by a crash at run 31 | planner v1.0 | `results/heldout_v10_partial/` |

v1.1 is a one-line fix made after the freeze (EXPECT.md §5). v1.1 gives the same output as
v1.0 on every run that v1.0 completes. The 30 runs v1.0 completed on the held-out grid are
identical, field by field, in the v1.1 re-run (verdict, alternatives, reason, actions, cost
and grade). The three evaluation seeds raised no error.

The two scorers (`score_dev.py`, `score_heldout.py`) were written after the runs. They
apply the registered wording. Each run's own grade comes from the frozen run scripts.

Reproduce:

```
python3 run_fixtures.py <out> 101        # also 102, 103
python3 score_dev.py <out>
python3 run_heldout.py <out2>
python3 score_heldout.py <out2>
```

## 1. Registered evaluation (development fixtures)

| id | registered expectation | observed | verdict |
|---|---|---|---|
| E1 | planner correct on A1, D2, B1, B2, N1 in ≥ 14 of 15 | 15 of 15 | held |
| E2 | ABSTAIN with {load, current bias} on D1, 3 of 3 | 3 of 3 | held |
| E3 | selects drag (the `quad` mechanism) on C1 in ≥ 2 of 3 | 3 of 3, cost 12 of 16 each | held |
| E4 | NONE or ABSTAIN on C2, 3 of 3 | 3 of 3 (NONE) | held |
| E5 | mean cost on A1, B1, B2, N1 ≤ 6 | 4.33 (rival 14.00) | held |
| E6 | no wrong SELECT in 24 runs | 0 wrong | held |
| E7 | rival correct on A1, D2, B1, B2, N1 in ≥ 14 of 15 | 15 of 15 | held |
| H | planner ≥ 21 of 24 and rival ≤ 15 of 24 | 24 of 24; rival 15 of 24 | held |

| fixture | planner correct | rival correct | planner cost | rival cost |
|---|---|---|---|---|
| A1 resistance | 3/3 | 3/3 | 4, 4, 4 | 14 |
| D1 exact symmetry, no speed sensor | 3/3 (ABSTAIN) | 0/3 | 0, 0, 0 | 9 |
| D2 same, speed sensor available | 3/3 | 3/3 | 8, 8, 8 | 14 |
| B1 imbalance | 3/3 | 3/3 | 5, 5, 5 | 14 |
| B2 coherent pickup | 3/3 | 3/3 | 6, 5, 5 | 14 |
| C1 truth not among the candidates | 3/3 (found `quad` in the library) | 0/3 | 12, 12, 12 | 14 |
| C2 truth not in the library | 3/3 (NONE) | 0/3 | 8, 8, 8 | 14 |
| N1 nothing wrong | 3/3 | 3/3 | 3, 3, 3 | 14 |

What this shows, and what it does not:

- Where both can be right, both were right (15 of 15). The planner used 4.33 cost units on
  average on A1, B1, B2 and N1, against the rival's 14.
- The rival's 0 of 9 on D1, C1 and C2 is structural. It cannot abstain, extend its
  candidates or say none. That is a difference in kind, not a measured margin.
- These fixtures and the planner have the same author, and debug seed 0 was used during
  development. This is a development check, not independent evidence.

## 2. Held-out fixtures (the other lab's specification)

The other lab's physics task supplied four cases:

- A: resistance against load or current bias.
- B: imbalance against coherent pickup.
- C: two candidates that agree passively and both fail an intervention.
- D: an exact load / current-bias / speed-bias symmetry.

This lab translated them into a steady-state adapter (`heldout.py`). The translation
reproduces their published readings to six decimals. Dc_ref and Dc_noref (truth = the
composite D candidate) are this lab's addition.

| id | registered expectation | observed | verdict |
|---|---|---|---|
| L1 | literal, budget 3: SELECT the true point on A, B, D_ref, Dc_ref, 16 of 16 | 12 of 16; D_ref 0 of 4 | failed |
| L2 | literal: ABSTAIN with the pair {composite, nominal} on D_noref, Dc_noref, 16 of 16 | 0 of 16 (the set has a third member) | failed |
| L3 | literal, budget 3: C ends outside the original candidates, 4 of 4 | 4 of 4 | held |
| L3b | ...and SELECTs a post-hoc model containing drag in ≥ 2 of 4 | 4 of 4 (drag+load) | held |
| L4 | literal, budget 1: A, B, D_ref, Dc_ref ABSTAIN "sole survivor not confirmed" in ≥ 14 of 16 | 12 of 16 (D_ref ends "several adequate") | failed |
| F0 | family, budget 1: A ABSTAIN, B imb, D_ref and Dc_ref nominal, ≥ 14 of 16 | 16 of 16 | held |
| L5 | repeat_V11 never chosen to discriminate | 0 times to discriminate, 20 times to confirm | held |
| F1 | family, budget 3: R+load on A, 4 of 4 | 4 of 4 | held |
| F2 | family, budget 3: imb on B, 4 of 4 | 4 of 4 | held |
| F3 | family, budget 3: D_ref and D_noref SELECT nominal, ≥ 6 of 8 | 8 of 8 | held |
| F4 | **predicted failure**: family, budget 3, truth composite: wrong SELECT in ≥ 6 of 8 | 8 of 8 select nominal | held (the failure happened) |
| F5 | family, budget 3: C ends outside the original candidates, 4 of 4 | 4 of 4 (drag+load) | held |

9 of 12 held. Against the other lab's own verdicts (registered grade), the planner was
right on 48 of 112 runs:

| translation | budget 1 | budget 3 |
|---|---|---|
| literal | 4 of 28 | 16 of 28 |
| family | 12 of 28 | 16 of 28 |

### Findings

1. **C: the planner rejected both offered explanations and found the true one.** The C
   truth doubles the drag and removes the load torque. Both offered candidates fit the
   passive reading. One intervention (13.1 V) refuted both against the known noise level
   (absolute adequacy, not ranking). The library extension then found drag+load, and a
   further action confirmed it. This happened in all 8 budget-3 runs, in both
   translations. This is the case the other lab asked to preserve: "C's absolute
   model-adequacy rejection".
2. **D: exact symmetry is recognised when it is stated as points.** In the literal
   translation, without the reference speed, the planner says "observationally equivalent
   under every available action" in all 16 runs. With the reference (Dc_ref, truth
   composite), it runs the calibrated speed action, selects the composite and confirms it
   with a further action: 4 of 4 at budget 3.
3. **All three failures (L1, L2, L4) have one cause.** The literal translation contains the
   nominal model twice: once as the `@D_nominal` point and once as the empty family that
   closure builds by intersecting the two D points. The planner correctly finds them
   identical and declines to choose between them. Strict grading counts that as wrong, as
   registered.
   - **Post hoc:** merging the two copies gives L1 16 of 16 and L2 16 of 16. For L4, all 16
     runs already end in ABSTAIN. The 4 D_ref runs give the reason "several adequate"
     instead of "not confirmed", for the same cause. This reading decides nothing.
   - The defect is real: the planner has no step that merges candidates identical by
     construction before it decides equivalence.
4. **The predicted failure happened: parsimony plus confirmation is unsafe under exact
   symmetry (F3, F4).** In the family translation, the composite family nests nominal and
   cannot fit better under voltage-only data, so parsimony drops it. Nominal is then the
   only survivor. The planner confirms it with a voltage action, which cannot see the
   difference by construction. So it selects nominal when the truth is composite (8 of 8)
   and when the other lab's answer is ABSTAIN (D_noref, 4 of 4). Even with the reference
   speed available (Dc_ref), it never runs it, because nothing is left to discriminate.
   - The lesson is about the mechanism, not this fixture: **a family dropped by Occam's
     razor must stay a rival for choosing the confirming action.** Confirmation on fresh
     data only tests a survivor against noise, not against the rivals it beat by
     parsimony.
   - Not fixed. A fix would be a new registered version.
5. **Budget 1 is too small for the confirmation rule.** With one action after the baseline
   reading, a sole survivor cannot be confirmed (L4, as predicted). Against the other
   lab's one-unit setting, the rule costs one extra action. That is a stated cost of
   refusing to accept a survivor on the data that removed its rivals.

## 3. Baseline

The comparison here is with a classical fixed-design rival: every affordable action in a
fixed order, then the minimum-BIC candidate. **No single language-model baseline at equal
budget has been run.** The owner's direction asks for one. It is the next comparison, not a
result.

## 4. Limits

- Synthetic worlds with Gaussian noise of known size. Real sensors have drift, quantisation
  and unknown noise. The adequacy test depends on knowing the noise.
- The held-out cases are this lab's translation of another lab's specification. The two
  translations show that the verdict depends on how candidates are stated (points against
  families). That is a finding about the boundary, and a limit on any claim of transfer.
- Held-out adapter: steady state only. The development adapter simulates transients.
- Mechanism libraries contain the true mechanism in every case except C2. Discovery here
  means finding a mechanism from a list the system already holds, not inventing one.
- One author for the planner, the development fixtures and the translation of the held-out
  fixtures.
- Nothing here bears on a real motor. Use on real data needs an honest held-out protocol,
  as the shared build says.
