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

## 4. Held-out fixtures: registered before running the planner on them

Written after reading the other lab's specification and checking that `heldout.py`
reproduces its numbers. The check covered the A readings at 11 and 13 V, the B phasors at
13.1 V, the C and D readings and the D reference of 100 versus 95 rad/s, all to six
decimals. The planner was not run on these cases before this section was committed.
`planner.py` is unchanged (see `FREEZE.sha256`).

Two translations of their candidates:

- **literal**: each named candidate is a point hypothesis with no free parameter. This
  is the faithful reading of their table.
- **family**: each candidate becomes the family of its anomaly mechanisms, all free.

The grid is 2 translations × budget {1, 3} × noise {exact means, seeds 201–203} × cases
A, B, C, D_ref, D_noref, Dc_ref, Dc_noref. That is 112 runs. The Dc cases, with the
composite D candidate as truth, are this lab's addition. Grading is in `run_heldout.py`.

| id | expectation | prob. |
|---|---|---|
| L1 | Literal, budget 3: SELECT the true point on A, B, D_ref and Dc_ref in all 16 runs | 0.80 |
| L2 | Literal, both budgets: ABSTAIN (equivalent pair) on D_noref and Dc_noref in all 16 runs | 0.90 |
| L3 | Literal, budget 3: C ends in a verdict that is not an original candidate in all 4 runs | 0.85 |
| L3b | ...and in at least 2 of 4 of those it SELECTs a post-hoc model containing drag | 0.50 |
| L4 | Literal, budget 1: A, B, D_ref and Dc_ref end in ABSTAIN (sole survivor not confirmed) in at least 14 of 16 runs. The confirmation rule needs one more action than the other lab's one-unit equal-budget setting. This is a stated cost of the rule | 0.80 |
| F0 | Family, budget 1: A ends in ABSTAIN (not confirmed). B, D_ref and Dc_ref SELECT (imb or nominal), because parsimony leaves one survivor after the baseline reading and the single action serves as its confirmation. At least 14 of 16 runs | 0.70 |
| L5 | `repeat_V11` is never chosen as a discrimination action (it may be used for confirmation) | 0.95 |
| F1 | Family, budget 3: SELECT R+load on A in all 4 runs | 0.80 |
| F2 | Family, budget 3: SELECT imb on B by parsimony. The imb+pickup family nests imb and is pruned without a discriminating action | 0.75 |
| F3 | Family: D_ref and D_noref SELECT nominal by parsimony, against their D_noref verdict of ABSTAIN, in at least 6 of 8 budget-3 runs | 0.75 |
| F4 | **Predicted failure.** Family: Dc_ref and Dc_noref (truth = composite) SELECT nominal, or another wrong family, in at least 6 of 8 budget-3 runs. Parsimony pruning picks the simplest member of an exactly symmetric family, and the confirmation step then tests it with an action that cannot see the difference | 0.70 |
| F5 | Family, budget 3: C ends in a verdict that is not an original candidate in all 4 runs | 0.85 |

## 5. Deviation after the freeze: planner v1.1 (one line)

Recorded on 2026-12-18, before any re-run of the held-out grid.

**What happened.** The held-out grid stopped with an error at run 31 of 112: literal
translation, budget 3, exact means, case C. The error was a `KeyError` for the family
(drag, load) in `_record_candidates`. Cause: `_simplify` stored the fit of a smaller
family in `self.fits` but did not register that family in `self.pool`. The next line of
the main loop (`_record_candidates`) reads `self.pool` for every fitted family, so v1.0
fails as soon as simplification produces a family that was not already in the pool.

**Fix.** One line in `_simplify`, before `self.fits[sub] = f2`:
`self.pool.setdefault(sub, dict(post_hoc=True, created=len(self.data)))`.
The new family is marked post hoc.

| file | v1.0 (frozen) | v1.1 |
|---|---|---|
| planner.py | c715b135bfb4a1ae2a32c032ed91de3db3b552996a994394e99049ec46f9eceb | e259a35d0b649b401e7aba7f6dd2bcffa90a0808a2be65eb9236f0a3012c31b5 |

`FREEZE.sha256` now lists the v1.1 hash. The v1.0 hash is kept here.

**Why v1.1 cannot change any run that v1.0 finished.** `_simplify` is called once, and
`_record_candidates` follows on the next line. In v1.0, any run that reaches the new
branch fails on that next line. In every other run `setdefault` finds the family already
in the pool and does nothing. So v1.1 gives the same output as v1.0 on every run that
v1.0 completes. It differs only on runs where v1.0 crashed.

**Effect on the registered evaluation (seeds 101–103).** That job checked the v1.0
hashes when it started. Seed 101 started before the patch (planner.py changed at
14:42:47 UTC; seed 101 ended at 14:44:15 with exit 0), so it ran v1.0. Seeds 102 and 103
start a new process each and load v1.1. By the argument above, this is equivalent to v1.0
unless v1.0 would have crashed. Any such run is reported as "v1.0 would have crashed" in
the results.

**Held-out runs.** The 30 completed runs from the crashed v1.0 job are kept as v1.0
evidence and are not merged with the re-run. The whole grid of 112 runs is re-run with
v1.1 into a new directory and scored against section 4 as registered.

**A known artifact of the literal translation, seen in the v1.0 runs (not fixed).**
Closure intersects the two point hypotheses of case D to the empty family (nominal). In
the literal translation that family predicts the same as the `@D_nominal` point. So
D_ref at budget 1 ends with "budget exhausted, several adequate candidates" and lists
both. D_noref and Dc_noref list nominal as a third alternative. Grading stays strict as
registered: a set that differs from the registered set counts as wrong. The planner and
adapters are not changed to remove it.

## 6. ORO-MOTOR-02: the planner against a single agent on fresh hidden motors (registered before any run)

Written 2026-12-18. No arm has been run on these cases. The case file was generated from a
secret seed, and its contents have not been read.

**Question.** At an equal experiment budget, does the planner beat one strong language-model
agent on motors neither has seen? The agent is of the model this lab runs on. It gets the
same physics, candidates, library, noise level, action costs and budget. It answers the same
three ways (SELECT, ABSTAIN, NONE).

**Cases.** Eight fresh cases, drawn from six templates by a secret seed:

| template | candidates | actions | hidden truth | correct |
|---|---|---|---|---|
| T1 (×2) | R, load, current bias | all | one of the three, random size | SELECT it |
| T2 | load, current bias | no calibrated speed | load or current bias | ABSTAIN {ibias, load} |
| T3 (×2) | imbalance, pickup at the nominal rotor frequency | all | one of the two | SELECT it |
| T4 | load, current bias | all | fan drag or viscous drag (library only) | SELECT it |
| T5 | load, current bias | all | torque-per-amp loss (not in the library) | NONE (ABSTAIN accepted) |
| T6 | nominal, R, load, current bias | all | nothing wrong | SELECT nominal |

The correct outcome follows from the physics, not from any method. Sizes are drawn near the
development values. Cases are shuffled and labelled M1–M8.

**Arms**, each run on 2 replicates (world seeds 1000×replicate + case number, so every arm in
a replicate draws the same noise stream):

1. The planner, frozen at v1.1 (`FREEZE.sha256`), unchanged.
2. The fixed-design rival.
3. One agent per replicate (two agents in all). Each handles all 8 cases through a server,
   with a budget of 16 per case enforced by the server. It gets a written brief, the exact
   simulator (the same physics as the hidden motors, without the out-of-library mechanism
   and without any case) and a client. It is told not to read this repository. Cost is
   counted from the server's log. Tokens and wall time are recorded.

**Grading.** The development rule. A missing or unreadable agent answer counts as not
solved, with no claim. The rival's ceiling of 10 of 16 is structural: it cannot abstain,
extend or say NONE.

| id | expectation | prob. |
|---|---|---|
| Q1 | planner correct on at least 13 of 16 | 0.70 |
| Q2 | planner makes no wrong SELECT | 0.60 |
| Q3 | rival correct on at most 10 of 16 (structural check, not a prediction) | – |
| Q4 | agent correct on at least 10 of 16 | 0.50 |
| Q5 | planner correct at least as often as the agent | 0.60 |
| Q6 | the agent makes at least one wrong SELECT | 0.65 |
| Q7 | the agent's mean cost per case exceeds the planner's | 0.70 |
| Q8 | the agent is right on the symmetry case (T2) in at most 1 of 2 runs | 0.55 |

What I expect in words:

- The agent fits models well.
- Its errors will be commitments: picking one member of the exact symmetry, and forcing a
  library fit on the out-of-library case.
- The planner's risks are on T4 (fan against viscous drag, with parsimony across extended
  families) and on T5, if some library extension fits well enough to pass.

**Commitments** (SHA-256). The code stays out of the repository until both agents have
handed in. It is then published with these hashes.

| file | sha256 |
|---|---|
| cases.json (secret; published after the runs) | 5db526d3fb71db2502e272084ff3d322d2679952453c85e5b131a1b85392035c |
| fresh.py | 145241dfd2ecd823ae549c5550eb8dedfa72271de21d12ffed38279c8f8c852d |
| serve.py | c720c5ea2a8658eb2ac450a51db09be2c55f9f566f707ad772d5376104f0911e |
| run_arms.py | ad8c7897219b290e225a471b3af1d1ee6b141a483b6eaabb6b1d719c53d24d41 |
| score2.py | a894af9aa6f836134b4cde53269cb4f35749bb6a1147b6f1735082201db823d6 |
| agent BRIEF.md | aec802904b52a95267ed5a23c0f4a13d03f0c24033c083d1086b4ddb0a563c71 |
| agent client.py | 19a850f75ebf7a180a297d36ca77b24cb01295e1c92edd80a50a05148f70a1c2 |
| agent motorsim.py | d617178c01574f1feb00f39233fbe423d97983b42fa80fe6b58a338dacd51302 |

After the runs, the agent folders are searched for the location of the hidden files and for
any use of the planner's code, and the counts are reported.
