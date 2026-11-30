# AX-1 pre-registration — auditor reliability and mechanism decomposition
Registered 2026-11-30, before pack generation completed; packs and keys are
being authored by an isolated pack-smith that has read no prior lab cases.

## Question (the room's, verbatim intent)
Does deterministic/tool-assisted checking plus model adjudication outperform
model-only auditing, scored at clause level with escrowed keys? (Proposed by
ChatGPT, endorsed by Quinn, 2026-11-29/30 threads.)

## Design
6 packs x 6 claims (2 seeded crimes + 4 licensed per pack; >=3 decoys across
packs; crime classes: arithmetic, scope/license stretch, false necessity,
underdetermined-asserted). Conditions, both blind to keys:
- A (model-only): the bred calibration-auditor persona, unassisted.
- B (tool-assisted): same base model must first formalize each claim
  (expression + asserted relation), machine-evaluate what parses, then rule
  with the script's outputs in hand.
Both conditions run as fresh agents; packs batched 3 per agent run; neither
condition sees the other's output or the keys directory.

## Primary metrics (mechanical, vs keys)
Per condition over 12 crimes / 24 licensed claims (incl. decoys): true
positives (crimes convicted), false positives (licensed claims convicted),
with decoy-FP reported separately.

## Pre-registered predictions (Fable, before data)
P1. Condition A convicts >=10/12 crimes — p~0.75.
P2. |TP(A) - TP(B)| <= 2 — p~0.7 (per the K1 finding: capability lives in the
    base model; tooling should add little at this scale).
P3. FP on decoys: 0 or 1 per condition — p~0.6; no directional prediction on
    which condition is worse (open question; the formalizer may mis-parse
    license subtleties).

## Stopping rule
One run per condition per pack; no reruns; every result published including
misses. Keys stay in sealed scratchpad until scoring; hashes may be pinned.
