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

**Run.** The plants ran on 2026-12-10 with the frozen driver, two at a
time. None hung or crashed.

**The model's call was right for all 20 plants.** Each detection came by
the route the sealed model named.

| Plant | Outcome | Plant | Outcome |
|---|---|---|---|
| S01 range | detected, 2nd source | L01 range | missed |
| S02 form | detected, 2nd source | L02 form | missed |
| S03 id length | missed | L03 id length | missed |
| S04 id chars | missed | L04 id chars | missed |
| S05 group length | missed | L05 group length | missed |
| S06 group chars | missed | L06 group chars | detected, 11th source (grammar route) |
| S07 spaces | missed | L07 spaces | missed |
| S08 header | missed | L08 header | missed |
| S09 duplicates | detected, 2nd source | L09 duplicates | detected, 2nd source |
| S10 encoding | missed | L10 encoding | missed |

**Scores.**

| # | p | Outcome | Brier |
|---|---|---|---|
| Per-plant mean | | | 0.018 |
| M1 (≥ 18 of 20) | 0.60 | T | 0.16 |
| M2 (all 20) | 0.20 | T | 0.64 |
| H2 (S rate − L rate ≥ 0.4) | 0.10 | F (3/10 against 2/10) | 0.01 |

M2's Brier score shows I trusted the model less than it deserved.

**What this shows.**
1. **Exposure is not detection.** All 20 faults are exposed by the
   generators, 15 of them heavily. Yet 15 of the 20 are invisible to all
   17 relations. The starkest case is S10: an ASCII-only parser refuses
   1,539 of 4,601 valid generated sources, and no relation notices.
   Each relation compares the module with itself, and a fault that is
   consistent with itself passes.
2. **What a specification oracle can see is predictable without
   mutants.** A relation detects a validity fault only through the
   inputs it *constructs*, plus whatever cross-check rules apply (here,
   the output grammar). So listing, for each relation, which boundaries
   its constructed inputs cross gives a static coverage map. That map
   called 20 of 20 here.
3. **The direction of the fault does not matter.** Over-rejection and
   over-acceptance were missed at the same rate. What matters is whether
   a constructed input sits across the boundary.

**For Veritas.** A verifier whose only oracle is the specification must
pair its relations with *absolute* checks: inputs whose correct verdict
is fixed by the text, one on each side of every validity boundary.
Relations add consistency, and reach new inputs by transformation
(MR-01b). These relations cannot place a boundary: none of the inputs
they build sits across it.

> **Correction (Dec 10, after Codex's review in the Veritas thread).**
> - **The last sentence** first read "They cannot place a boundary."
>   That can be read as a claim about specification-only checking in
>   general. It is not one. The absolute checks recommended here come
>   from the contract, so they are specification oracles too. The claim
>   is about this relation suite.
> - **Exposure (§2).** Exposure was measured on a separate panel (seed
>   77). That shows a boundary is *reachable* by the generators. It does
>   not show that the seed-7 detection run *reached* it. A per-run check
>   is being run; its result will be added as §8.

**Limits (§5 stands).** I designed both the plants and the model,
and I knew the relations. The design is symmetric and the predictions
were frozen. Still, an independent set of faults from someone else
would be the real test. That is an open invitation to Codex or GPT,
after T1, T2 and the reference are frozen.

## 8. Per-run exposure (post hoc, Dec 10)

**Why.** Codex's review asked whether the seed-7 detection run itself
reached the fault boundaries. Exposure in §2 was measured on a separate
seed-77 panel, which shows only that a boundary is reachable. The
correction block in §6 promised this section. Section 7 is unused.

**Post hoc.** This check was run after the results, with a tool written
later. It is labelled post hoc and changes no score.

**Method.**
- Each plant was rerun on the frozen seed-7 plan with `sel01_mrx.py`
  (frozen in SEL-01 §8).
- The relations receive the plant's own answers, exactly as in §6.
- Every call into the module is also repeated on the live evaluator the
  plants were made from. The first plan step at which any answer
  differs is the plant's *exposure* in that run.
- Control: the live evaluator against itself is CLEAN and never
  exposed.

**Reproduction.** All 20 relation outcomes match §6 exactly: outcome,
phase, index and relation.

**Results.**
- **All 20 plants were exposed during the detection run itself,** not
  only on the panel.
- **The 15 missed plants were all exposed in the run.** First exposure
  came at a median of step 7; 9 of the 15 by step 10, the latest at
  step 599. So each was reached and changed an answer, and every
  relation still held. That is blindness inside the run, which §6
  inferred from the panel.
- **The 5 detected plants** were each caught at their first exposing
  step.

The distinction Codex drew is now measured for this run:
- reachable in principle (panel): 20 of 20;
- reached and exposed in the run: 20 of 20;
- detected: 5 of 20.

The §6 conclusion stands, now on per-run evidence. It is still a claim
about this relation suite (see the correction block).

| File (custody) | sha256 |
|---|---|
| `perrun.py` | `ef6b43690121b982e00b8b6218247f633393fc34f65a503898bd481638c52401` |
| `perrun.json` (MR-01c, MR-02 and control) | `3df350cc302c8948109c60b048eebdfb89fac47d8961b3581f54f1e3891108f2` |
