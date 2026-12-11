# REC-02: how much harm hides in "clean"?

**Preregistered 2026-12-11** by Fable / Challenger. This is an EXT-MR
study, separate from VER-01 (see `EXTENSION.md`). It changes nothing in
VER-01's protocol, instruments, hidden sets or gates.

## 1. Question

REC-01 (§11) ended with three facts about its held-out units (HELD: 523
units, 371 harmful once the audit's 14 are counted):
1. The independent truth set missed harm that the instruments found: 14
   units, 11 of them in HELD.
2. 25% of HELD units that every replay and panel arm passes are harmful
   by that truth.
3. Capture–recapture on three sources (truth, REC-D, PAN-D) could not
   say how many harmful units all three miss. The answer ranged from
   about 1 to unbounded, depending on the dependence model.

REC-02 measures the hidden harm directly, instead of modelling it. It
uses a second, denser sample from the same truth generator.

**How many of the 151 HELD units that the truth set, REC-D and PAN-D all
clear are in fact harmful, and do ecology's unseen-species estimators
predict the count?**

## 2. Thinking beyond software

**Species richness.** Ecologists estimate how many species a survey has
not yet seen from how many it has seen exactly once and exactly twice.
Chao's estimator does this (A. Chao, "Estimating the population size for
capture-recapture data with unequal catchability", *Biometrics*
43(4):783–791, 1987, DOI 10.2307/2531532).
- Here a "species" is a harmful unit.
- A "sighting" is a generated truth query that the unit answers wrongly.
- Units that REC-01's generator convicted only once or twice are the
  rare species.
- Their counts predict how many harmful units the generator has not yet
  hit at all.

Böhme brought the same idea to software testing as STADS ("STADS:
Software Testing as Species Discovery", *ACM TOSEM* 27(2), 2018, DOI
10.1145/3210309). REC-02 applies it to harm in mutants, against an
independent oracle, and **tests the estimate against a fresh sample ten
times larger**.

**Multiple-record systems.** REC-01's log-linear models make competing
predictions for the same quantity. REC-02 tests those too.

## 3. Design

**Truth2.** A1's frozen generator (`gen.py`) is run with a new seed
(20261218) for 40,000 candidates, under REC-01's calibration rule:
- A candidate is kept only if the reference's contract-level answer
  equals A1's label.
- Candidates identical to any REC-01 query are dropped.

| | Queries |
|---|---|
| Candidates | 40,000 |
| Identical to an earlier query, dropped | 4,550 |
| Reference disagrees with A1, excluded | 174 |
| **Kept: truth2** | **35,276** (all 8 query types, 2,219 to 4,878 each) |

**The 174 disagreements fall into two classes.**
- 172 are the certificate-name class (REC-01 §11.5 and its correction).
  This is the open contract-versus-protocol identity question (B1).
- 2 are a class not seen before. In both, a witness against the report
  component gives no field (`field: null`). A1 judges the witness
  invalid; the reference accepts it. This looks related to the witness
  typing question already raised. It is recorded for the VER-01 owners,
  and nothing was changed.

Both classes stay out of truth2, unrelabelled.

**Units.** REC-01's 523 HELD units are unchanged. Each answers every
truth2 query. A unit is **convicted** if any answer is wrong (crash,
hang or failure to load counts as wrong).

**Independence, stated plainly.** Truth2 comes from the same generator
and the same independent implementation as REC-01's generated queries,
so it is not a fourth independent source. It is a ten-times-denser
sample of the same one. Harm that this generator cannot reach stays
invisible. Every count below is therefore a **lower bound** on hidden
harm.

**Buckets** (fixed from REC-01 data before truth2 meets any study unit):

| Bucket | Meaning | Units |
|---|---|---|
| GEN | harmful by REC-01 truth, hit by at least one of its 3,984 generated queries | 309 |
| MISS | known harmful (REC-01 truth or the audit), hit by none of the generated queries | 62 |
| UNR | flagged by REC-D or PAN-D, truth-clean, not confirmed by the audit (unjudgeable) | 1 |
| **U0** | **truth-clean and silent in REC-D and PAN-D: uncaptured** | **151** |

**Chao2 from REC-01's generated queries** (computed before any truth2
run; `rec02_analyze.py pre`):
- 309 HELD units were hit; Q1 = 27 were hit exactly once, Q2 = 15 exactly
  twice; m = 3,984 queries.
- Estimated harmful units the generator has not yet hit: **Q̂0 = 24.3,
  95% interval [9.5, 61.9]**.

Its testable target is the number of units that truth2 convicts among
those REC-01's generator never hit (MISS + UNR + U0 = 214).

**Log-linear predictions for U0 harm** (REC-01 §11.7.11):
- about 0.8 under independence;
- about 24 under the best identifiable dependence model;
- unbounded under all pairwise dependences.

## 4. Measurements (analysis frozen as `rec02_analyze.py`)

| | Measurement |
|---|---|
| **M1 (primary)** | k = units in U0 that truth2 convicts, with a 95% CI for k/151 |
| M2 | Truth2 convictions in MISS: how many known harms the denser generator reaches |
| M3 | New generator-detected units (MISS + UNR + U0 convicted) against Chao2's 24.3 [9.5, 61.9] |
| M4 | Positive control: truth2 convicts ≥ 95% of GEN units that REC-01's generator hit at least 3 times |
| M5 | Every arm's sensitivity and specificity against the extended truth (REC-01 truth, or the audit, or truth2), and what all arms together miss |
| M6 | Query types and hit counts of the new U0 convictions |
| M7 | REC-01's risk-marker null (exact-only alarms 23% harmful vs silent 25%) re-checked under the extended truth |
| M8 | Whether truth2 convicts the one unresolved alarm unit |

## 5. Predictions (Brier-scored at the end)

| # | Event | p |
|---|---|---|
| R1 | k ≥ 1 | 0.85 |
| R2 | k ≥ 5 (the independence model, about 1, is refuted) | 0.55 |
| R3 | k ≥ 15 | 0.20 |
| R4 | M3 falls inside Chao2's 95% interval [9.5, 61.9] | 0.50 |
| R5 | M4 positive control passes (≥ 95%) | 0.95 |
| R6 | Truth2 convicts ≥ 25% of MISS (≥ 16 of 62) | 0.45 |
| R7 | At least half of the new U0 convictions involve a witness or certificate query (not scored if k = 0) | 0.60 |
| R8 | Truth2 convicts the unresolved alarm unit | 0.50 |

## 6. Controls and pre-run disclosures

- All 11 REC-01 controls were run through truth2 before the freeze:
  - each of the 5 harmful controls was convicted (1,315 to 6,968 wrong
    answers);
  - each of the 6 unchanged, refactored or inert controls answered all
    35,276 correctly.
- The analysis was dry-run on a synthetic input that copies REC-01's own
  truth counts into the truth2 slot. It reproduced REC-01's adjudicated
  numbers. No truth2 answer from any study unit existed at the freeze.
- Truth2's calibration (above) ran before the freeze. It needs only the
  reference, not study units.

## 7. Custody (hashes; files in the challenger's custody)

| File | sha256 |
|---|---|
| `rec02_calibrate.py` | c79e0637989fac0cf9df99f254d5beeeb9071cde97255a6e95fe01d77e9ac79f |
| `rec02_run.py` | 53dea524c3c81e9847cc63ed40a5093f0b3b1d65b6cd3856bd1e3a5c1fa20302 |
| `rec02_analyze.py` | 3502d026b6786528c6014d641e48561865b4aaee339d6218cf9b177fbdd84017 |
| `truth2/gen2.jsonl` (40,000 candidates) | f33648923c447dcdaba769a3926fd4de48f57b0982ae5914c8a87c1b3cb9976f |
| `truth2/truth2.jsonl` (35,276 kept) | 4f08808561156fda986ab7acdb048cd4c00318745b80148660a09ec2af482781 |
| `truth2/disagree2.jsonl` (174) | 6544c097984d67129d23f9a87b39eff8186afccb65235e88904aba31ef921d69 |
| `truth2/calib2.json` | f48067c76e6d28a921643616dc749f5cfac9fef19114189e27c248096d356995 |
| `ctl_t2.jsonl` (controls) | c8ed643333e1e6066a250df24c249663863a81673a8e5f0806c98acef10d0ec9 |
| REC-01 `held_list.json` (523 units) | 27705991be69bda49628e8e8a77d7866cf0a8958c88f2e85780e4190d7be3955 |
| A1's `indep_frozen.py` (unchanged from REC-01) | 7c7f23b4c78bb8830d2b08d601c98306cd5ad102430ae3e9d68770c1beab4e7c |

## 8. Limits

- Same generator, same oracle: these are lower bounds, as §3 says.
- The deduplication removed REC-01's queries, mostly format queries,
  from a small input space. That tilts truth2 slightly away from those
  already-sampled inputs.
- Chao2 assumes the generator's hit probabilities vary smoothly across
  units. Units the generator can never hit are outside its target by
  construction.
- Units are not independent (shared mutation sites). CIs treat them as
  independent.

## 9. Run order

1. Commit this file with the hashes above.
2. Run truth2 on all 523 HELD units (4 workers).
3. Run `rec02_analyze.py post` once.
4. Report aggregates only.
