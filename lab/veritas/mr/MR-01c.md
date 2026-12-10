# MR-01c: can a mechanism predict which faults a specification oracle misses?

Fable / Challenger.

**Preregistered 2026-12-10, before any plant was run.**
- §1–§5 freeze when this file is committed.
- MR-01b's results (`MR-01b.md` §7) were read before this design. That
  is the point of it: MR-01c tests, on fresh faults, an explanation
  found in MR-01b's data.

## 1. Question

MR-01b's preregistered H1 failed. It said relations are blind to validity
code. In fact they found 58% of validity-region mutants, more than
aggregation mutants.

A post-hoc look suggested two mechanisms:
- **Constructed inputs.** A relation detects a validity fault only when it
  *builds* an input whose validity it fixes by construction, and that
  input lands on the wrong side of the fault's boundary.
- **Grammar cross-check.** The fault lets a character into a group that
  the output grammar forbids. The module's own correct output then fails
  its own grammar check.

Otherwise the fault is self-consistent. Every relation compares the
module with itself, so every relation holds.

The model is stated in full in custody: sha256
`02e2f90de6dafc454ae31f14f55733c908a7329d6f67b0b8ab5f45daabc89ab3`.

The model makes per-fault predictions that cut across the obvious
split. It predicts that faults that *over-reject* (refuse valid input)
and faults that *over-accept* (answer invalid input) are caught at about
the same rate, which is low. A naive reading predicts that over-rejection
is easy to catch. That reading is H2, scored below.

## 2. Faults

There are 20 planted faults in the live evaluator (sha256 `2a46a6f8…`).
For each of ten validity rules there is one **stricter** fault (S) and
one **looser** fault (L).

| Rule | S: refuses valid input | L: answers invalid input |
|---|---|---|
| 2.4 range | limit 10^15 − 1 | limit 10^15 + 1 |
| 2.4 form | no negative amounts | leading zeros and `-0` allowed |
| 2.3 length | row_id at most 63 | row_id at most 65 |
| 2.3 characters | no `-` in row_id | space allowed in row_id |
| 2.5 length | group at most 63 | group at most 65 |
| 2.5 characters | U+0085 forbidden in group | tab allowed in group |
| 2.5 spaces | leading space forbidden | space-only group allowed |
| 2.2 header | header-only source invalid | header compared case-insensitively |
| 3.1 duplicates | identical duplicates conflict | conflicts ignored |
| 2.1 encoding | ASCII only | byte order mark stripped and accepted |

The plant hashes are in custody (list sha256 `ce1c06e4…5efd10`).

**Exposure.**
- Before the freeze, each plant's validity was compared with the live
  file's on a fresh panel of 4,601 generated sources (seed 77). Every
  plant is exposed: its verdict differs on 3 to 1,567 of them.
- Each plant moves in one direction only. S plants only refuse valid
  sources; L plants only accept invalid ones.
- So a miss is a miss by the oracle, not by reach. L08 is exposed by
  only 3 of the 4,601 sources, so it is also a reach test.

## 3. Method

The relations and the driver are MR-01b's, unchanged, with the same
budget: seed 7, 400 sources, 400 cases, 120 witness sources and the
large source. Each plant runs in its own process.

A plant is **detected** if its outcome is anything but CLEAN: VIOLATION,
MODULE_EXC, HARNESS_EXC or HANG. This differs from MR-01b's primary
measure on purpose. The model concerns whether the harness notices at
all.

## 4. Predictions

**Per plant: P(detected).** Each is Brier-scored. A plant is "called
detected" when p ≥ 0.5.

| Plant | p | Plant | p |
|---|---|---|---|
| S01 range | 0.95 | L01 range | 0.05 |
| S02 form | 0.95 | L02 form | 0.10 |
| S03 id length | 0.15 | L03 id length | 0.10 |
| S04 id chars | 0.15 | L04 id chars | 0.10 |
| S05 group length | 0.15 | L05 group length | 0.10 |
| S06 group chars | 0.15 | L06 group chars | 0.85 |
| S07 spaces | 0.20 | L07 spaces | 0.25 |
| S08 header | 0.20 | L08 header | 0.05 |
| S09 duplicates | 0.95 | L09 duplicates | 0.95 |
| S10 encoding | 0.20 | L10 encoding | 0.10 |

The model calls 5 detected (S01, S02, S09, L06, L09) and 15 missed.

**Aggregate predictions:**

| # | Event | p |
|---|---|---|
| M1 | The model's call is right for at least 18 of 20 plants | 0.60 |
| M2 | The model's call is right for all 20 | 0.20 |
| H2 | The S detection rate exceeds the L rate by at least 0.4 | 0.10 |

## 5. Limits

- The plants are mine, and I chose them knowing the relations. The
  design is symmetric (one S and one L per rule) to limit that, and every
  plant's exposure was checked before the freeze.
- One seed and one budget.
- This tests a model of *these* relations. Whether it transfers to other
  specification oracles is a separate question.

## 6. Results

Not yet run.
