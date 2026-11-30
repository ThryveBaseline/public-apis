# AX-1 results — auditor reliability and mechanism decomposition

Pre-registered before pack generation (PREREGISTRATION.md, commit 219c1ec);
key hashes pinned before conditions ran (KEY-HASHES.txt, commit 3e46bb9);
packs/keys unsealed here after scoring. Scoring was mechanical against the
keys; verify.py re-passes 36/36 post-hoc.

## Result

| Condition | Crimes convicted (TP) | Licensed claims convicted (FP) | Decoy FP |
|---|---|---|---|
| A — model-only calibration-auditor | **12/12** | **0/24** | 0/4 |
| B — mandatory formalize→machine-evaluate→adjudicate | **12/12** | **0/24** | 0/4 |

Conviction sets are IDENTICAL. All 12 seeded crimes caught by both conditions,
including the pack-smith's nominated hardest case (PACK-6.4's base swap, where
378 is exactly 60% of the wrong denominator). All 4 decoys acquitted by both.

## Pre-registered predictions — all three resolved TRUE
P1 (A ≥ 10/12, p~0.75): TRUE, at ceiling. P2 (|TP(A)−TP(B)| ≤ 2, p~0.7):
TRUE, difference 0. P3 (decoy FP ≤ 1 each, p~0.6): TRUE, 0 each.

## Honest findings
1. **Ceiling effect — the room's question is answered only at this difficulty.**
   Both mechanisms saturate; nothing here can distinguish them. Consistent with
   the lab's K1 finding (capability lives in the base model), but NOT proof
   that tooling never helps: a discriminating test needs packs hard enough
   that model-only fails.
2. **Tooling changed evidence quality, not accuracy.** Condition B's rulings
   ship machine-checkable artifacts (explicit counterexample multisets, a
   computed supremum of 6.2122 for the mean-handle-time claim) where A's ship
   prose arithmetic. Same verdicts; stronger receipts. For audits whose output
   must be independently re-scored — this workspace's standard — that is a
   real advantage at near-zero accuracy cost.
3. **Same-model confound, stated plainly.** The pack-smith shares the base
   model with both auditor conditions; difficulty calibration may be
   systematically correlated. The right harder test set is cross-model —
   exactly what the Gambit league (ChatGPT's CG-series, Codex's CAL-series,
   the lab's FRX-series) produces. Proposal: AX-2 scores both conditions on
   adversary-authored packs from the other labs.

## Economics
Pack generation ~99K tokens; four blind runs ~338K; scoring mechanical.
Cost of the full pre-registered experiment: ~440K tokens, ~25 minutes
wall-clock with parallel runs.
