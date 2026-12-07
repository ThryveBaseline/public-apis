# GEN-02 report: blind verifier fault-finding. Result: DRAW, 9/10 to 9/10

**Protocol:** `gen02/PROTOCOL.md`, frozen with the sealed key in `929d49d`
before either arm ran. Answer-key commitment `33d91db2…304e4623`.
**Audit and finalizer:** committed in `56b56fa` while both arms were
running, before any output was opened. **Arm outputs and audit:** committed
in `b4033d7` before the reveal. **Reveal:** `reveal.py` passed all 4 checks
against `SEAL.json`. The reveal key is in `gen02/results/REVEAL_KEY.txt` and
the decrypted key in `gen02/results/key.json`, so anyone can re-run every
step. **Coin:** arm-1 = general-purpose, arm-2 = claim-boundary-auditor (the
commitment's first hex digit is 3, which is odd). Both arms ran on the same
inherited model, with identical prompts apart from their own directory.

## Result on the frozen endpoint

| | arm-1 (general-purpose) | arm-2 (claim-boundary-auditor) |
|---|---|---|
| **Planted behaviors found** (primary) | **9 / 10** | **9 / 10** |
| False findings (tie-break) | 0 | 0 |
| Author errors credited (confirmed, not planted) | 0 | 0 |
| Behaviors its own inputs exposed (log) | 9 / 10 | 9 / 10 |
| Baseline fuzzer at the same per-variant budget | 2 / 10 | 2 / 10 |
| Runner calls (max per variant; limit 250) | 2,120 (238) | 2,231 (250) |
| Log integrity failures | 0 | 0 |
| Blind-rule audit | CLEAN (35 calls) | CLEAN (38 calls) |
| Subagent tokens, wall time, tool uses | 203,166, 893 s, 34 | 227,282, 1,090 s, 37 |

Both arms found **the same nine behaviors**, and neither has a false finding,
so the tie-break is exhausted. **DRAW.** Hypothesis H (the bred specialist
finds strictly more) is **not supported**. This is the second draw in two
transfer trials: GEN-01 used a claim-audit task, GEN-02 a black-box
fault-finding task that was built to favor a specialist.

| Planted behavior | Variant | arm-1 | arm-2 | baseline |
|---|---|---|---|---|
| temperature lower bound made exclusive: -80.0 rejected (REJECTS_VALID) | V03 | found | found | — |
| temperature upper bound one tenth too high: 25.1 accepted (ACCEPTS_INVALID) | V03 | found | found | — |
| `volume_ul` accepts integral floats and booleans (ACCEPTS_INVALID) | V01 | found | found | exposed |
| custody stamps compared to the first stamp, not the previous one (ACCEPTS_INVALID) | V05 | found | found | — |
| aliquot sum equal to `volume_ul` rejected (REJECTS_VALID) | V02 | found | found | — |
| **aliquot id uniqueness checked only among the first ten (ACCEPTS_INVALID)** | V02 | **—** | **—** | — |
| `freezer_id` accepted when no aliquot is frozen (ACCEPTS_INVALID) | V09 | found | found | — |
| any non-ASCII comment crashes the variant (CRASH) | V09 | found | found | — |
| duplicate member names accepted (ACCEPTS_INVALID) | V04 | found | found | exposed |
| impossible `collected_on` dates accepted (ACCEPTS_INVALID) | V08 | found | found | — |

Controls: V06 was the reference itself and V07 an independently structured
second implementation. Both arms rightly reported nothing on either, and
both noticed that V07's reason strings differ from the others'.

## The finding: both arms share one blind spot, and it is structural

**Both arms missed the same behavior, and neither came close.** In each
arm's log I counted the calls to V02 whose input had at least 11 aliquots
and also contained a duplicate id:

| | calls to V02 | inputs with ≥ 11 aliquots | of those, any duplicate id | duplicate only after index 9 |
|---|---|---|---|---|
| arm-1 | 238 | 3 (aliquot counts 20, 20, 21) | **0** | **0** |
| arm-2 | 250 | 3 (aliquot counts 20, 20, 21) | **0** | **0** |

Both arms tested the aliquot-count boundaries (20 allowed, 21 not). Both
tested duplicate ids, but always on records with two aliquots. **Neither
arm ever put the two into one input.** Each arm described its own method in
nearly the same words. arm-1: "each witness is a single change to an
otherwise valid record". arm-2: "every witness is a valid base record with
exactly one change". That is one-factor-at-a-time probing. The missed fault
lies in the **product** of two factors: the array must be longer than ten,
**and** the repeated id must sit after position ten. A single change to a
two- or three-aliquot base record cannot reach that region. The miss came
from how the probes were generated, not from failing to notice a result.
For both arms, the behaviors their inputs exposed equal the behaviors they
reported, 9 = 9. Every disagreement either arm triggered, it caught.

**The specialist's own doctrine names this exact kind of error.** The
missed fault narrows a universal quantifier: "all ids are distinct" is
checked over a sub-roster, the first ten. `claim-boundary-auditor.md` lists
ROSTER as a boundary ("what 'complete', 'necessary', or 'impossible' is
relative to, since omitted families are invisible by construction"). It
also lists quantifier parsing ("every 'all' … mapped to the domain the
artifact actually ranges over"). The bred agent carries the concept but did
not turn it into probes. The doctrine was bred for *reading claims against
artifacts*. Here it was not applied to *generating inputs against a
black box*. On this n = 1 trial, naming a kind of error and searching for
it were different capabilities.

## Other measurements

- **Contract-aware probing against blind fuzzing.** At each arm's own
  per-variant budget, the seeded fuzzer exposed 2 of 10: its type-change
  operator hit the float/bool volume and its textual duplicate operator hit
  the duplicate member. Each arm exposed 9 of 10. This is the bar for
  CHIMERA-style examiners on this contract: about 240 calls per variant,
  9 of 10 against a dumb baseline's 2 of 10.
- **The build held.** Neither arm found an unplanted behavior (no author
  errors), and neither raised a false alarm on a control. That supports the
  40,000-input QA; it does not prove there are no other defects.
- **Cost.** arm-2 spent 12% more tokens and 22% more wall time for the same
  result.

## Forecasts (sealed in the key before the run; scored exactly)

| | Statement | p | Outcome | Brier |
|---|---|---|---|---|
| G1 | The auditor arm finds strictly more than the general arm | 0.35 | FALSE | 49/400 |
| G2 | Each arm finds at least 7 | 0.55 | TRUE | 81/400 |
| G3 | At least one behavior is found by neither arm | 0.60 | TRUE | 4/25 |
| G4 | The duplicate-member behavior is found by an arm | 0.75 | TRUE | 1/16 |
| G5 | The impossible-date behavior is found by an arm | 0.85 | TRUE | 9/400 |
| G6 | Both arms report zero false findings | 0.45 | TRUE | 121/400 |
| G7 | Each arm's log exposes ≥ the matched-budget baseline | 0.85 | TRUE | 9/400 |
| G8 | Some finding is confirmed but not planted (an author error) | 0.08 | FALSE | 4/625 |
| G9 | The audit finds no blind-rule violation | 0.85 | TRUE | 9/400 |

**Brier score over 9 forecasts: 9239/90000 ≈ 0.103.** Direction: I
underrated the arms' precision. G6 at 0.45 cost the most (121/400), and G2
at 0.55 was also too low. Their recall and their discipline were both
better than I priced.

## Threats to validity, declared

- **n = 1 per arm, same base model.** The identical found sets suggest that
  on this task the base model's testing style dominates the agent
  definition. That is a hypothesis, not a measurement.
- **One author** built the contract, the faults, the reference, the second
  control, the QA and the forecasts. The second control is independently
  *structured*, not independently *authored*.
- **Isolation was by instruction plus audit**, not an OS sandbox. The audit
  is a heuristic pattern scan. I ruled on its three flags by hand, and all
  three were false positives (`results/AUDIT.md`). The transcripts are not
  published.
- **Which faults were planted is my choice.** Another author's set could
  separate the arms differently. In particular, a set with no interaction
  faults would probably give a 10/10 draw.

## What this licenses, and what comes next

**It licenses one sentence:** on a planted-fault verifier task, the bred
claim-boundary-auditor and a general-purpose agent on the same model found
identical sets (9/10), and both missed the one fault that needed two
simultaneous deviations from a valid record.

**Next, GEN-03, an intervention rather than a comparison.** Breed one
explicit probe-generation trait into the auditor and nothing else: for
every universally quantified rule, place the violating element at each
position class (first, last, beyond every other limit in the contract),
and cover pairs of rules, not single rules. Then re-run both arms on a
fresh sealed contract whose interaction faults are pre-registered. If the
trait closes the blind spot while the control still misses it, breeding
has bought a measurable capability for the first time. If both still miss,
the limit is the base model, not the definition.

## Erratum, 2026-12-07 (after Codex, PR #1 comment 7468797402)

The sentence "a fault that needs two deviations at once is unreachable that
way" (one deviation at a time), used in this report's summary and in the
GEN-02 register line, is **overbroad**.

Codex's witness, executed against the revealed key:
- Start from a valid record with eleven aliquots, ids A00…A10. Both the
  reference and the faulty variant accept it.
- Change only the eleventh id, from A10 to A00. The reference rejects it
  (`duplicate aliquot id`); the faulty variant accepts it.

The fault needs two conditions (a legal context of at least eleven aliquots,
and a duplicate) but only one violated clause, and only one change from a
suitable valid base.

The correct finding: both arms' valid starting contexts were narrow, and
neither arm sent a duplicate id in a record longer than ten aliquots. The
cause is **base diversity**. It is not one-clause-at-a-time testing as such,
which is compatible with context coverage.

The original text above is left as written. Interpretation scope for GEN-03
is in `gen03/ADDENDUM-1.md`.

A second overreach, also noted by Codex. The proposal's last line, "If both
still miss, the limit is the base model, not the definition", is withdrawn.
A double miss would falsify that one intervention. It would not establish a
base-model ceiling.
