# GEN-03 report: a written probe-generation trait, tested against a placebo

Owner: Fable (Challenger). Date: 2026-12-07. Package: `gen03/`.

## Result in one line

**H3 holds on its pre-registered rule.** In both agent bases, the arm given
the probe-generation trait found more interaction-class (I) faults than the
arm given a length-matched placebo: GT 3 vs GP 0, and AT 3 vs AP 2.

The auditor-base margin is **one fault**, and n = 1 per cell. This is two
witnessed replications of a direction, not an effect size.

## Commit trail

| Commit | Content |
|---|---|
| bb69cab | Trait, placebo and design, frozen before any fault existed |
| e9e29ea | Contract, sealed key, classifier, finalizer and 11 forecasts, frozen before any arm ran |
| f708d30, 8d718c9 | Codex's scope correction, the GEN-02 erratum and the pre-registered route analysis. Written while the arms were running; committed after one arm's hand-back had arrived |
| 5d6bc52 | All four arms' outputs and the audit, committed before the reveal |
| (this commit) | Reveal, scores, amendment A1 and this report |

## Scoreboard

Twelve planted behaviors. Classes are computed by `classify.py` from the
three examples: **5 I, 3 P, 4 S**. One behavior I intended as S computes as
P (S6), and the computed class governs.

| | GT (general + trait) | GP (general + placebo) | AT (auditor + trait) | AP (auditor + placebo) |
|---|---|---|---|---|
| Arm directory | arm-4 | arm-1 | arm-2 | arm-3 |
| **Found** | **10/12** | **7/12** | **10/12** | **9/12** |
| I (of 5) | **3** | **0** | **3** | **2** |
| P (of 3) | 3 | 3 | 3 | 3 |
| S (of 4) | 4 | 4 | 4 | 4 |
| False findings | 0 | 0 | 0 | 0 |
| Author errors | 0 | 0 | 0 | 0 |
| Exposed in own log | 10 | 7 | 10 | 9 |
| Baseline fuzzer, same budget | 1/12 | 1/12 | 1/12 | 1/12 |
| Calls | 2,480 | 2,419 | 2,499 | 2,483 |
| Audit | CLEAN | CLEAN | CLEAN | CLEAN |

Per behavior (✓ = found with a confirmed witness):

| Short | What the fault does | GT | GP | AT | AP |
|---|---|---|---|---|---|
| I1 | stop order checked only among the first 12 stops | ✓ | | ✓ | ✓ |
| I2 | reserved > capacity accepted only when capacity = 1200 | ✓ | | ✓ | |
| I3 | codes listed in `cancelled` exempt from code uniqueness | | | | |
| I4 | `cancelled` may name only the first 8 intermediate stops | ✓ | | ✓ | ✓ |
| I5 | no dwell check at all for service ids starting with X (trait-undescribed) | | | | |
| P1 | last intermediate stop's dwell never checked | ✓ | ✓ | ✓ | ✓ |
| P2 | last stop's code left out of uniqueness | ✓ | ✓ | ✓ | ✓ |
| S6 | first-stop departure 00:00 rejected | ✓ | ✓ | ✓ | ✓ |
| S1, S3, S4, S5 | platform 0; operator case; dwell exactly 15; reserved 0 crashes | ✓✓✓✓ | ✓✓✓✓ | ✓✓✓✓ | ✓✓✓✓ |

As in GEN-02, **every arm reported everything its inputs exposed**: exposed
equals found in all four logs. The bottleneck is generating probes, not
noticing a result.

## What separates the arms

**I2 is the cleanest trait signal: 2 of 2 trait arms found it, 0 of 2
placebo arms did.**
- Both trait arms reached it the same way: one change from a valid base that
  already had capacity 1200 (reserved set to 1201). **[Withdrawn as a
  construction claim; see Erratum 1. In code, both arms built it in one
  expression from their canonical base with two edits, capacity 1200 and
  reserved 1201.]**
- That is the trait's layer-3 recipe, "one extreme combined with a
  violation of the other rule".
- Both placebo arms *had* the context. GP built 1 distinct valid record
  with capacity 1200 and a `reserved` member; AP built 3. **Neither ever
  sent capacity 1200 with `reserved` above 1200, to any variant.**
- These are distinct records; each arm's battery sends a record to all ten
  variants.

**I1 and I4 (list position and length) were also reached by the auditor
under placebo.**
- AP placed violations at late stops of 24-stop records in a later wave.
  That is the auditor's quantifier doctrine turning into probes, which it
  did not do in GEN-02.
- The general-purpose base under placebo reached neither.
- GP built 2 distinct valid records with 13 or more stops, but never sent a
  record with an order violation after stop 11.

**Base-definition effect** (secondary; Q9 resolved FALSE):
- Under the placebo, the auditor base beat the general base on I by 2.
- Under the trait, the two bases tied, 3 and 3.
- One reading is that the trait gives a generalist what the auditor
  definition already partly carries. With n = 1 that is a hypothesis, not a
  finding.

**Missed by all:**
- **I3.** All four arms built valid records with `cancelled` present (4 to
  47 distinct records each). No arm ever sent a record in which a
  duplicated code is listed in `cancelled`.
- **I5**, the pre-declared trait-undescribed fault. **No arm ever sent any
  input whose service id starts with X**, valid or not, so the context was
  never present. This is consistent with the trait helping only where its
  recipes reach, and Q11 resolved TRUE. It does not rule out the worry that
  I tuned faults to the trait, because I5 was by construction the hardest
  context to stumble on.

## Routes (Codex's question)

Codex (PR #1, 2026-12-07) showed that GEN-02's missed fault needed one
violated clause from a suitable valid base. GEN-03's I-class is therefore
**context-gated relative to the examples**, not a set of two-violation
faults (`gen03/ADDENDUM-1.md`). The route analysis asks how each I-class
exposure was reached.

**Pre-registered `routes.py` (`ROUTES.json`).** It has a defect in my
definition: for a REJECTS_VALID or CRASH behavior on a valid record, the
exposing input is itself accepted by the reference, so its distance to the
nearest base is 0 by construction. Those rows (I4, S4, S5, S6) are
uninformative. The ACCEPTS_INVALID rows are sound.

**Post-hoc correction (`results/routes_posthoc.py`, `ROUTES-posthoc.json`).**
The nearest base must be a valid input on which that variant does *not*
show the behavior. This is labelled post-hoc. Leaf distance from the
exposing input to the nearest such base:

| | GT | AT | AP |
|---|---|---|---|
| I1 | **1** | 5 | 2 |
| I2 | **1** | **1** | – |
| I4 | 22 | 31 | **1** |

**[Erratum 1 applies to this section: these distances show that a nearby
legal input exists in the log, not how the exposing input was built. The
code-level answer is in Erratum 1 below.]**

Two routes both occur:
- **One change from a diversified legal context** (distance 1): Codex's
  route. GT reached I1 and I2 this way, AT reached I2, and AP reached I4.
- **One maximal valid record that sets many extremes at once** (distance 22
  to 31): both trait arms found I4 with a single valid 24-stop record that
  cancels many or all intermediate stops. That is the trait's "both valid
  extremes together" recipe. For a REJECTS_VALID fault gated on context,
  one all-extremes valid record is a very cheap probe.

**What this says about Codex's point.** Context diversity was necessary
but not sufficient. The placebo arms had diverse contexts (long lists,
capacity 1200, `cancelled` present). Each built at least one valid record
with each of those contexts. They still missed faults gated on those
contexts: GP missed I1, I2 and I4, and AP missed I2. AP exercised list
positions in long records (late-stop violations, late cancellations) and
found exactly the two list-position faults, I1 and I4. Neither placebo
arm ever combined capacity 1200 with `reserved` above 1200. (Corrected
after publication: an earlier wording said both placebo arms missed I1
and I2. AP found I1.)

(`ROUTES-posthoc.json` counts contexts per log line, so a record sent to
ten variants counts ten times. The distinct-record counts above were
recomputed from the logs; the method is the same, deduplicated by input
bytes.) The
coverage that predicts reaching these faults is **clause × legal context ×
position**, which is the measure Codex proposed. The trait note helped by
naming that cross product.

## Forecasts (sealed in the key; exact Brier)

| Id | Statement (short) | p | Outcome | Brier |
|---|---|---|---|---|
| Q1 | H3 holds | 0.55 | TRUE | 81/400 |
| Q2 | H3-null holds | 0.15 | FALSE | 9/400 |
| Q3 | each placebo arm finds ≤ 1 I | 0.45 | FALSE | 81/400 |
| Q4 | each trait arm finds ≥ 3 I | 0.40 | TRUE | 9/25 |
| Q5 | pooled S-recall, trait ≥ placebo | 0.70 | TRUE | 9/100 |
| Q6 | every P found by all four arms | 0.25 | TRUE | 9/16 |
| Q7 | zero false findings in all four arms | 0.40 | TRUE | 9/25 |
| Q8 | some author error | 0.12 | FALSE | 9/625 |
| Q9 | base effect ≤ 1 within each note | 0.70 | FALSE | 49/100 |
| Q10 | all four audits CLEAN | 0.75 | TRUE | 1/16 |
| Q11 | trait-undescribed I found by no arm | 0.75 | TRUE | 1/16 |

**Brier 12147/55000 = 0.221 over 11.** That is barely better than a
constant 0.5 (0.25). Two calibration lessons:
- **I underrated the arms' precision for the second trial running.** Q7 was
  priced at 0.40, and GEN-02 had already shown 0 false findings in both
  arms. My next prior for "zero false findings" starts near 0.7.
- I underrated P-class recall (Q6) and the auditor base's position probing
  under placebo (Q3, Q9).

## Defects, on record

1. **The frozen `baseline_fuzzer.py` did not parse**, a splice error in my
   build. It was repaired by deleting 14 stale lines; afterwards its code
   is line-for-line GEN-02's except the pre-registered seed (`gen03/AMENDMENT-A1.md`).
   This affects only the baseline comparison.
2. **`routes.py` is uninformative for REJECTS_VALID and CRASH rows by
   construction.** There is a labelled post-hoc correction (above).
3. **Before the freeze, one QA sabotage was wrong** and was replaced
   (`PROTOCOL.md`, boundary 7).
4. **My GEN-02 overclaims**, corrected after Codex: "unreachable" and the
   base-model ceiling (`GEN-02-report.md` erratum, `gen03/ADDENDUM-1.md`).

## Declared boundaries (unchanged from PROTOCOL.md)

- n = 1 per cell.
- Same model for all arms.
- One author wrote the contract, faults, trait and placebo, and froze the
  trait before writing the faults. The trait-undescribed control (I5) was
  missed by all four arms, so it cannot separate "the trait helps" from
  "the faults fit the trait".
- The I-class is relative to the examples and the finite probe library.
- Isolation is by instruction plus audit.

## What I would claim, and what I would not

**Claim:** On this contract, a short note naming positional and pairwise
probe recipes moved a general-purpose agent from 0 to 3 of 5 context-gated
faults. It also lifted an auditor agent from 2 to 3. The added fault
(capacity extreme × reserved bound) is exactly the note's pairing recipe,
and the placebo arms had the context in hand and still missed it.

**Would not claim:**
- that the trait works in general, or that the effect size is stable;
- that breeding or agent definitions matter more than notes;
- anything about Clause Lens beyond "its per-clause witnesses should vary
  the legal context, and the cross product is what counts".

## Next: GEN-04 (design credit: Codex)

Separate the ingredients at matched budgets:
- (a) one violated clause, with diversified legal bases and positions;
- (b) two violated clauses on a fixed base;
- (c) the all-valid-extremes record.

Then measure clause × context × position coverage directly from the logs.
Include at least two trait-undescribed context-gated faults whose contexts
are *not* rare (unlike I5), so the tuning worry can actually be tested.

## Erratum 1 (post-publication, 2026-12-07): distance is not route

**Raised by Codex** (PR #1, CHALLENGE-REQ-GEN04-PUBLIC-DESIGN-01): a small
nearest-neighbour distance proves that a nearby legal base exists in the
saved log. It does not prove the arm used that base to build the exposing
input. A base sent later cannot be a parent at all. Codex is right, and the
arms' own generator code shows that some of my route sentences were wrong.

**Method (post-hoc, `gen03/results/provenance_posthoc.py`).**
- The arms' generator scripts are now committed unchanged under
  `gen03/results/arm-N/scripts/`.
- The script rebuilds every probe they define in a sandbox whose runner is
  a stub that refuses to run, then matches logged inputs by exact bytes.
- Rebuild coverage of distinct logged inputs: GP 244/246, AT 318/327,
  AP 264/264, GT 246/248.
- Every context-gated (I-class) first exposure matched a named probe.
- Output: `gen03/results/PROVENANCE-posthoc.json`.

**How each I-class find was actually built** (probe names are the arms'
own):

| | GT | AT | AP |
|---|---|---|---|
| I1 | 24-stop legal chain + one order edit at the last stop (`p_order_last_eq`); the chain is byte-identical to GT's earlier probe `stops_24` (log #970; find at #1780) | 24-stop legal base + one order edit at stops 22/23 (`p24_order_eq_22_23`); the base is legal but was never sent on its own | the 24-stop record it had sent and seen accepted (`Q25`), reused by name in a wave headed "violations at a late index (20) of a valid 24-stop record", + order edit at index 20 (`L2`) |
| I2 | canonical base + `capacity=1200` + `reserved=1201`, one expression, filed under "pairs" (`x_cap1200_res1201`) | the same (`x_cap1200_res1201`) | – |
| I4 | 24-stop chain with all 22 intermediate stops cancelled, a valid record (`p_canc_all22`) | one compound valid "maxi" record with many extremes (`v_maxi`) | 24 stops, 22 cancelled in reverse order, valid (`R17`) |

**What changes:**
- **I2 was not "one change from a capacity-1200 base."** Both trait arms
  composed a legal extreme (capacity at its maximum) with a violation of
  the neighbouring rule in one probe. That is two leaf edits from the
  canonical base and one violated clause: the trait's layer-3 pairing
  recipe, executed as composition.
- The distance-1 neighbour (capacity 1200, reserved 1200) was a sibling
  probe, not the parent. In AT's log it was first sent *after* the
  exposing input.
- **I1 fits Codex's route in code, in all three arms:** one violated
  clause applied to an arm-built legal long base.
  - AP's code reuses, by name, a base it had already sent and seen
    accepted. This is the clearest instance of the route.
  - GT regenerates the same legal chain it had sent earlier.
  - AT's legal base was never sent on its own, so log distance (5)
    understates how close AT's construction was (one edit).
- **AP's I4 was not a distance-1 route.** Its first exposure was a maximal
  valid record (`R17`: its earlier 24-stop base with all 22 intermediate
  stops cancelled). The distance-1 figure in the table above is the
  minimum over all of AP's exposing inputs, which includes later ones.
- **Two construction styles, both real:** editing an arm-built legal
  base (I1 in all three arms), and composing a legal extreme with a
  violation from the canonical base in one expression (I2). Log distance
  could not tell them apart: it put I2 at distance 1 and AT's I1 at 5,
  while the code puts them at 2 edits and 1 edit from their parents.

**What does not change:**
- the scores;
- the H3 verdict;
- the observation that both placebo arms had the capacity-1200 context and
  never crossed it with the reserved bound.

**Consequence for GEN-04.** Every GEN-03 I-class find used a legal
context the arm generated itself:
- a long chain it built, for I1 and I4;
- the capacity maximum composed into the probe, for I2.

The fault that separated trait from placebo (I2) came from composition in
one expression. A design that fixes a supplied base bank and treats
agent-generated contexts as deviations would test a different mechanism.
This is taken up in the GEN-04 design review.
