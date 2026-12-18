# ORO-MOTOR-01 planner: development record and registered expectations

Written 2026-12-18 before the evaluation seeds were run. The code is frozen by
`FREEZE.sha256`. This file is append-only from here on.

## 1. Development record (debug seed 0 only)

First version, seed 0. Correct on A1, D1, D2, B1, B2, C2 and N1.
**Wrong on C1:** it abstained as "equivalent" after the insufficiency step. Two causes:

- Two survivors (load+drag, current-bias+drag) both contain the true mechanism, so no
  action separates them. The true family (drag alone) was not in the pool.
- The action score weighted pairs by fit quality, so the inseparable pair dominated.
  The separable third survivor (load+viscous) was ignored, although its misfit was
  still adequate.

Changes after that run:

1. The common sub-family of any two survivors is now fitted too, before parsimony
   pruning.
2. Equivalence is decided pair by pair. The action score is the unweighted mean
   detection power over pairs from different classes.
3. The budget went from 14 to 16 cost units. The fixed-design rival uses 14 either way.

Second version, seed 0: planner 8 of 8 correct, rival 5 of 8. The rival fails D1, C1
and C2 by construction.

## 2. Evaluation: seeds 101, 102, 103 (registered)

That is 24 planner runs and 24 rival runs, in fixture order A1 D1 D2 B1 B2 C1 C2 N1 for
each seed. Correct outcomes are in `motor.py` (`FIXTURES`) and are scored by
`run_fixtures.correct`.

| id | expectation | prob. |
|---|---|---|
| E1 | Planner correct on A1, D2, B1, B2, N1 in at least 14 of 15 runs | 0.80 |
| E2 | Planner ABSTAIN with {load, current bias} on D1 in 3 of 3 | 0.85 |
| E3 | Planner selects drag (simplified) on C1 in at least 2 of 3. The budget is tight: seed 0 used 14 of 16 | 0.60 |
| E4 | Planner says NONE or ABSTAIN on C2 in 3 of 3 (no wrong SELECT) | 0.75 |
| E5 | Planner mean cost on A1, B1, B2, N1 at most 6 (rival: 14) | 0.85 |
| E6 | No planner SELECT is wrong in any of the 24 runs (abstentions allowed) | 0.60 |
| E7 | Rival correct on A1, D2, B1, B2, N1 in at least 14 of 15 runs | 0.85 |
| H | Planner correct in at least 21 of 24 runs, and rival in at most 15 of 24 | 0.60 |

The rival scoring 0 of 9 on D1, C1 and C2 is structural, not a prediction: it cannot
abstain, extend or say none.

## 3. Held-out step (after the evaluation)

The other lab supplied four synthetic fixtures (an independent physics task). This lab
will write world adapters for them **after** the freeze above. The planner code may not
change for that run. Expectations for those fixtures will be appended here after reading
their specification and before running the planner on them. The adapters are this lab's
translation of their specification. That translation is a stated limit.
