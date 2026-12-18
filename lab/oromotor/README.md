# ORO-MOTOR-01: discovery and intervention planner (this lab's module)

Status: evaluated on its registered development seeds and on another lab's held-out
fixtures. Results and failures are in `RESULTS.md`. Everything here is synthetic. Nothing
has touched a real motor, real motor data or any protected material.

This is the module for "executable hidden-mechanism discovery and intervention planner"
in the shared motor build. It is independent of the other modules. It speaks the shared
table boundary:

| table | columns (first) |
|---|---|
| `candidates.tsv` | candidate_id, predicted_observation, residual, uncertainty |
| `actions.tsv` | action_id, cost, expected_discrimination |
| `verdict.tsv` | verdict, alternatives, abstain_reason |

Extra columns follow the shared ones (step, adequate, post_hoc, chosen, purpose, cost spent).

## What it does

`planner.py` knows nothing about motors. A world adapter (`motor.py` is one) gives it
mechanism families, a simulator, actions with costs and a way to run an action on the
hidden system. The loop:

1. **Fit** every live family to all data (Levenberg-Marquardt; each episode's initial
   state is unknown and fitted; circular phases start from a grid).
2. **Absolute adequacy.** A family is live only if its misfit is consistent with the known
   noise: total chi-square z below 4 and every episode's z below 4.5. Ranking alone never
   keeps a family alive.
3. **Closure and parsimony.** The common sub-family of any two survivors is fitted as
   well. A family whose extra mechanism does not improve the fit beyond the 0.99
   chi-square quantile is dropped in favour of the smaller one.
4. **Insufficiency.** If no family is adequate, the planner adds one mechanism at a time
   from a library to the two least bad families (two rounds at most). New families are
   flagged post hoc. If none is adequate, the verdict is NONE.
5. **Confirmation.** A sole survivor must survive one more action run after it became the
   sole survivor. It is never accepted on the data that removed its rivals.
6. **Intervention choice.** For each pair of survivors and each action, the planner asks
   how much extra misfit the rival would show if the other were true, **after the rival
   re-fits every parameter and the new episode's unknown initial state**. That converts to
   a detection power. Survivors that no available action can separate (checked again with
   full re-fits) form one class. If only one class is left, the verdict is ABSTAIN
   (observationally equivalent). Otherwise the action with the highest mean power over
   pairs from different classes, per unit cost, is run.

## Development fixtures (`motor.py`)

The motor is a DC motor with current, speed and rotor-angle states. Passive operation and
voltage steps read current only. A calibrated speed reading costs more.

| id | hidden truth | candidates | correct outcome |
|---|---|---|---|
| A1 | winding resistance doubled | resistance, load, current bias | resistance |
| D1 | extra load torque | load, current bias; no speed sensor available | ABSTAIN: equivalent |
| D2 | extra load torque | same, speed sensor available | load |
| B1 | rotor imbalance | imbalance, coherent pickup at the rotor frequency | imbalance |
| B2 | coherent pickup | same | pickup |
| C1 | fan-like drag (torque ~ speed squared) | load, current bias (truth not offered) | discovered drag |
| C2 | torque-per-amp loss at high current (not in the library) | load, current bias | NONE |
| N1 | nothing wrong | nominal, resistance, load, current bias | nominal |

D1 is the exact symmetry: under current-only readings with unknown initial states, extra
load and a current-sensor offset produce identical readings for every voltage input.
C1 and C2 test whether the planner notices that its candidates are inadequate. C1 can be
rescued from the library. C2 cannot.

The rival is a **fixed design**: run every affordable action in a fixed order, then choose
the candidate with the lowest BIC. It never abstains and never extends its candidates.

## Run

```
python3 run_fixtures.py <out dir> <seed> [fixture ...]   # development fixtures
python3 score_dev.py <out dir>
python3 run_heldout.py <out dir>                          # held-out fixtures (heldout.py)
python3 score_heldout.py <out dir>
```

`heldout.py` is this lab's translation of another lab's four synthetic fixtures, in two
forms: each candidate as a fixed point, or as a family with free parameters.

numpy only; about 10 s to 3 min per fixture on one core.

## Limits

- The fixtures were written by the same author as the planner, and the dev seed was
  used for debugging. They are development checks, not evidence.
- Noise is Gaussian with known standard deviation. Adequacy depends on that.
- The extension library is finite. C2 shows only that the planner can say NONE when
  the library lacks the mechanism, not that it can invent one.
- Nested-family logic, ED weighting and the budget were changed after the first debug
  pass (see `EXPECT.md`).
