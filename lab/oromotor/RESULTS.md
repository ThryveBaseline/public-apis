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

## 5. ORO-MOTOR-02: the planner against a single agent on fresh hidden motors

Run 2026-12-18 as registered in `EXPECT.md` §6. Everything is in `om2/`. The registered code
and the case file match their committed hashes (`om2/OM2_FILES.sha256`). `fresh.py`, run on
`om2/secret_seed.txt`, regenerates `cases.json` byte for byte.

Arms:

- the planner v1.1 and the fixed-design rival (`om2/results/arms/`);
- two agents, one per replicate (`om2/results/agent_r1/`, `agent_r2/`), each with all 8
  cases, a budget of 16 per case enforced by the server, and every reading logged
  (`om2/results/server_logs/`).

### 5.1 Registered grade (`om2/results/score2.txt`)

| | planner | agent | rival |
|---|---|---|---|
| correct, of 16 | **16** | 12 | 10 |
| wrong SELECT | 0 | 0 | 6 |
| mean action cost per case (budget 16) | **6.38** | 12.94 | 13.38 |
| compute | 854 s CPU for 16 runs, no tokens | 176k and 182k tokens; 12 and 24 min | 60 s CPU |

| id | expectation | result |
|---|---|---|
| Q1 | planner ≥ 13 of 16 | held (16) |
| Q2 | planner makes no wrong SELECT | held |
| Q3 | rival ≤ 10 (structural) | held (10) |
| Q4 | agent ≥ 10 of 16 | held (12) |
| Q5 | planner ≥ agent | held (16 vs 12) |
| Q6 | agent makes ≥ 1 wrong SELECT | **failed** (0) |
| Q7 | agent's mean cost > planner's | held (12.94 vs 6.38) |
| Q8 | agent right on T2 in ≤ 1 of 2 | held (0 of 2), for the wrong reason (see 5.2) |

The two agents worked independently and gave the same verdict on all 8 cases. Both found:

- the out-of-library motor (NONE);
- the family outside the candidates (fan drag);
- the imbalance/pickup distinction, by the frequency of the ripple after a step down.

My written expectation was wrong. The agent's errors were not commitments: it made no wrong
SELECT.

### 5.2 The agent found an error in the answer key (post hoc)

All four agent answers marked wrong are ABSTAINs that list Coulomb friction (`coul`, torque
`tc·tanh(w/5)`) beside a constant load. The agents' reason: no action slows the motor below
about 51 rad/s, where `tanh(w/5)` equals 1 to within 2e-9, so the two mechanisms are the
same constant torque.

The computed witness (`om2/code/coul_load.py`, output in `om2/results/witness_coul_load.txt`)
confirms it:

- **Size of the difference:** readings differ by at most 2.6e-10 A and 5.1e-9 rad/s under
  every action, against noise of 0.02 A and 0.5 rad/s.
- **What the brief's rule implies:** "an ABSTAIN is right only if the true family cannot be
  told apart from the others by any action available". So a truth containing `load` cannot
  rightly be SELECTed.
- **Where the key went wrong:** the registered key expects `SELECT load` on M2, and
  `ABSTAIN ibias|load` on M5 without `coul`.
- **Where the planner went wrong:** it checks equivalence only among the families it
  holds, never across the library, so it made the same omission.

Re-grade, written after the agent's hand-in and before the cases were read
(`om2/code/score2_posthoc.py`, output in `om2/results/score2_posthoc.txt`). Nothing replaces
the registered grade:

| key | planner | agent | rival |
|---|---|---|---|
| registered | 16 | 12 | 10 |
| corrected (equivalence enforced) | 12 | **16** | 8 |
| lenient (either key) | 16 | 16 | 10 |

### 5.3 What this shows

- **The planner:** cheaper (half the actions, seconds of CPU, no tokens) and exactly
  right inside the hypothesis space it is handed.
- **The agent:** questioned that space. From the physics alone it found a structural
  non-identifiability that the registrant and the planner both missed.
- **Two kinds of competence:**
  - the planner does severe local discrimination at low cost;
  - the agent reasons globally about identifiability.

  They are complementary, not ranked. The obvious hybrid is:
  1. a library-wide identifiability check, run before any action
     (structural identifiability analysis; profile likelihood);
  2. then the planner's adaptive design.

  The agent did step 1 by hand.
- **A same-model point for the ceiling question:** in another role, the same model kind as
  the registrant caught what the registrant missed.

### 5.4 Review from the other lab (2026-12-18), answered

1. **Pruning, then confirmation, is unsafe.** Agreed. See §2, finding 4. Not fixed in v1.1.
2. **`_classes` merges non-transitively by union-find.** Confirmed at code level:
   - the witness (`om2/code/classes_witness.py`, output in
     `om2/results/witness_classes.txt`) gives separations of 0.04 for A–B and for B–C, and
     0.20 for A–C;
   - all three end up in one class, and the planner would ABSTAIN although an action
     separates A from C;
   - this is a control-flow witness, not a motor world.

   The next version needs an explicit equivalence rule: mutual indistinguishability, tested
   pair by pair, and a library-wide check as in 5.2.
3. **The shared TSV has no units.** Agreed. Its residual is a chi-square z score, and its
   uncertainty is a standard deviation of late mean current. Units and meaning metadata are
   needed before the shared TSV is treated as one interface.

### 5.5 Limits

- 8 cases × 2 replicates, from 6 templates written by the registrant.
- One agent model kind.
- The agent got the exact simulator, so this tests diagnosis with known physics, not
  discovery of unknown physics.
- The answer-key error means the registered comparison measures, in part, agreement with
  the registrant's oversight.
- The planner's CPU time was measured at the lowest priority, beside other jobs.
- Agent folders were searched after the runs:
  - the hidden folder's name: 0 files;
  - the planner code: 0 files;
  - the repository path: only the brief's own rule not to read it;
  - other matches are the agent folder's own path, compiled into its cache files.

### 5.6 Correction, 2026-12-18: the scope of the Coulomb/load claim (after the other lab's review)

The text of 5.2 and 5.3 stands above unchanged. Two of its words claim more than the witness
shows: "confirms" in 5.2 and "structural non-identifiability" in 5.3.

What `coul_load.py` checks:

- three torque sizes (0.003, 0.0045, 0.006 N·m);
- four initial states each, drawn around the cases' starting point: current 0.65 ± 0.05 A,
  speed 225 ± 3 rad/s, any angle;
- the six actions of the brief.

Over that grid the two mechanisms' readings differ by at most 2.6e-10 A and 5.1e-9 rad/s,
against noise of 0.02 A and 0.5 rad/s. The lowest speed any action reaches there is 51.5
rad/s. At that speed 1 − tanh(w/5) is below 3e-9, so the torques differ by less than 2e-11
N·m. Within a budget of 16 cost units, no sequence of the brief's actions could tell the two
apart on that grid.

That is practical indistinguishability on a stated domain: these noise levels, these six
actions, these parameter values and initial states, this budget. It is not exact structural
equivalence. tanh(w/5) is below 1 at every finite speed. An initial state near standstill,
a torque large enough to slow the motor far down, a new action or a much larger budget would
each make the two separable. A library-wide scan of the kind proposed in 5.3 would likewise
hold only for the library it scans.

The corrected key in 5.2 is therefore one reading of the brief's rule ("cannot be told apart
… by any action available") on this domain, not a proof. The registered key and the corrected
key stay side by side, as in the table. Matching a key that is wrong is not diagnostic success,
and neither key alone grades the comparison.

The other lab checked the arithmetic of the three keys from the published rows (16/12/10,
12/16/8, 16/16/10; mean costs 6.375, 12.9375 and 13.375). That checks the tables. It does not
check the runs behind them or that the two agent runs were independent.
