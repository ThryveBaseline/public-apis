# ORO-MOTOR-03 — planner v2 against v1.1 on fresh hidden motors

Written 2026-12-18, before the secret seed is drawn and before any case exists. Append-only
after the freeze commit.

## 1. Question

ORO-MOTOR-02 found three defects in planner v1.1 (`../RESULTS.md` §5.2 and §5.4):

1. It checks equivalence only among the families it holds, never across the library. It
   SELECTed `load` where Coulomb friction gives the same readings on that domain.
2. It merges inseparable pairs by union-find, which is not transitive. Two pairs at 0.04 and
   a third at 0.20 end in one class and an ABSTAIN (a code-level witness, not a motor world).
3. It drops an adequate larger family by parsimony, then confirms the survivor on the most
   novel action, which need not be able to expose the dropped family.

`planner2.py` repairs all three (its docstring says how). v1.1 (`planner.py`) is unchanged.
Does v2 get the cases v1.1 got wrong right, without losing the cases v1.1 got right, and at
what cost?

## 2. Development record (all on seen material)

- **Library precheck, development run.** On the all-actions domain it found exactly one
  equivalent pair, `coul~load`. On the domain without the calibrated speed sensor it found
  `coul~ibias`, `coul~load` and `ibias~load`. Every other ordered pair had detection power of
  at least 0.5. It took 320 s and 244 s of processor time under contention, once per domain.
  The agents of ORO-MOTOR-02 found the first pair by hand, and the third is the template's
  designed symmetry.
- **v2 on the 16 ORO-MOTOR-02 runs** (cases seen, same world seeds). It gave v1.1's verdict on
  12. On M2 it gave `ABSTAIN coul|load` where v1.1 SELECTed `load`. On M5 it gave
  `ABSTAIN coul|ibias|load` where v1.1 gave `ABSTAIN ibias|load`. Both are the corrected key.
  On M1 and M7 it reached the same verdict for 4 cost units instead of 5.
- **Non-transitive witness** (`om2/code/classes_witness.py`'s stub, applied to v2's
  `_separations`). The pair A–C stays separable, and v2 goes on discriminating instead of
  abstaining.
- **T7 development run**: see §8, added before the freeze.

## 3. Cases

`code/fresh3.py` draws nine cases (T1, T1, T2, T3, T4, T5, T6, T7, T7, shuffled, N1..N9) from
a secret seed. The seed is drawn from the operating system after the freeze commit. Its
SHA-256 is committed before any arm runs.

- T1–T6 are ORO-MOTOR-02's templates and draws.
- T7 is new, built to expose defect 3:
  - candidates: current bias; current bias + load;
  - truth: both mechanisms present;
  - under current-only readings, the two candidates are equivalent;
  - only the calibrated speed sensor separates them.

Two replicates. World seed 1000 × replicate + case number, the same for all three arms of a
replicate. Budget 16 cost units.

## 4. Arms

- `v2`: `planner2.Planner2`.
- `v1`: `planner.Planner` (v1.1, unchanged).
- `rival`: `planner.baseline_fixed`, ORO-MOTOR-02's fixed design that picks by BIC.

`code/run_arms3.py` runs all three. `code/score3.py` grades them.

## 5. Keys, fixed before the draw

**Strict key** (`correct` in each case): ORO-MOTOR-02's corrected key, with two equivalences.

- Coulomb friction and a constant load are practically equivalent on this domain. The
  witness is `om2/code/coul_load.py`; its scope is stated in `../RESULTS.md` §5.6.
- Without the speed sensor, a constant load, a current bias and Coulomb friction are
  pairwise equivalent. For load and bias this is exact in this linear model; for Coulomb it
  holds as above.

Under the strict key:

| Template | Expected answer |
|---|---|
| T1, truth load | `ABSTAIN coul\|load` |
| T2 | `ABSTAIN coul\|ibias\|load` |
| T7 | `ABSTAIN coul+ibias\|ibias+load` |
| all others | as in ORO-MOTOR-02 |

**Lenient key** (`lenient`): ORO-MOTOR-02's registered key. A strict-correct answer also counts
as lenient-correct.

The strict key's equivalences come from the witness and the template's physics, not from
v2's precheck. Both use `motor.py`'s simulator, so they are not independent of the world
model. They are independent of the planner's code.

## 6. Expectations, with the registrant's probability

| | Expectation | P |
|---|---|---|
| Q1 | v2 is strict-correct on at least 17 of 18 runs | 0.75 |
| Q2 | v1.1 is strict-correct on at most 13 of 18 (it misses T2 and T7 by construction, and T1 if a load is drawn) | 0.9 |
| Q3 | On T7, v2 is strict-correct on 4 of 4 runs and v1.1 on 0 of 4; v1.1 SELECTs `ibias` | 0.7 |
| Q4 | v2 makes no wrong SELECT under the strict key | 0.85 |
| Q5 | v2 never ABSTAINs where the strict key is a SELECT | 0.8 |
| Q6 | v2's mean cost is at most v1.1's plus 1.5 units | 0.7 |
| Q7 | The rival is lenient-correct on at most 12 of 18 | 0.8 |

How to read it:

- The test is partly built for v2. T2 and T7 were chosen because v1.1 fails them, so
  Q2 and Q3 show that the repairs work where they were aimed, not that the defects matter
  often.
- The informative expectations are Q1, Q4 and Q5, on draws that neither planner was tuned
  on. A planner that abstains more can look safer. Q5 and the lenient key are there to catch
  that.

## 7. Reported whatever happens

- Every run's verdict, alternatives, reason, actions and cost.
- v2's precheck table for each domain.
- Processor time per arm.
- Both keys side by side.
- Any run that crashes counts as wrong for its arm.
- If a fresh draw shows a T1 truth other than load, the T1 column does not test defect 1.
  That is reported as is.

## 8. T7 development run (before the freeze)

`dev/t7dev.py`: three T7 draws from a generator seeded with 777, world seeds 500–502, never
the secret seed. Output: `dev/t7dev.jsonl`.

- **v2:** `ABSTAIN coul+ibias|ibias+load` on 3 of 3, for 8 cost units each
  (`hold12>cal_speed>stair`). After the passive record it chose the speed sensor to confirm
  `ibias` against the dropped `ibias+load` (severity). That rejected `ibias`. It then
  confirmed `ibias+load` on a fresh action and widened the answer by `coul~load`.
- **v1.1:** `SELECT ibias` on 3 of 3, for 3 cost units each (`hold12>stair`). Its novelty
  rule chose the stair, which reads current only and cannot see the load.

The development record of §2 is in `dev/`: `reg.jsonl` (v2 on the ORO-MOTOR-02 cases),
`wit.txt` (the non-transitive witness) and `precheck_dev_console.txt`.
