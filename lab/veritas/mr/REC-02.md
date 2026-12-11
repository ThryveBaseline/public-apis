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

## 10. Results (2026-12-11)

Run once, in the preregistered order. The analysis script's hash
(3502d026) was verified before it ran.
- All 523 HELD units completed: 0 timeouts, 0 runner errors.
- 2 units failed to load and count as convicted, as in REC-01.

Only aggregates appear here.

### 10.1 Measurements

| | Result |
|---|---|
| **M1 (primary)** | **k = 5 of the 151 uncaptured units are harmful**: 3.3%, 95% CI 1.1–7.6%. All 5 are machine-made faults; none is one of the blind author's changes |
| M2 | 17 of the 62 known-harmful units that REC-01's generator never hit are now convicted (27%) |
| M3 | 22 harmful units newly detected by the generator (17 in MISS, 5 in U0, 0 in UNR), against Chao2's 24.3 [9.5, 61.9]. **Inside the interval, 2 below the point estimate** |
| M4 | Positive control passes: 267 of 267 units that REC-01's generator hit at least 3 times. Units it hit only once or twice: 42 of 42 |
| M6 | The 5 new U0 convictions rest on 1, 1, 1, 4 and 8 wrong answers out of 35,276. Four involve witness validity and one involves witness finding |
| M7 | The risk-marker null holds: exact-only alarms 21 of 74 harmful (28%) vs silent units 32 of 125 (26%) |
| M8 | The one unresolved decision-level alarm is not convicted. It stays unresolved: neither the audit nor truth2 can judge it |

**Chao2 hit the total almost exactly.**
- Before truth2, REC-01's generator had convicted 309 HELD units, and
  Chao2 estimated 333.3 that it could eventually reach.
- After a sample ten times larger, it has reached 331.
- Of the 22 new ones, 17 were already known to be harmful by other
  means (A1's hand cases, or the audit). The generator's blind spot lay
  mostly over harm that the other sources had already seen.

### 10.2 Every arm against the extended truth

Extended truth = REC-01 truth, the audit, or truth2. On HELD that is 376
harmful and 147 clean.

| Arm | sens | spec | False alarms |
|---|---|---|---|
| SUITE | 0.673 | 0.891 | 16 |
| REC-X | 0.689 | 0.701 | 44 |
| REC-D | 0.628 | 0.993 | 1 (the unresolved one) |
| PAN-X | 0.872 | 0.714 | 42 |
| PAN-D | 0.814 | 1.000 | 0 |
| REC-D or PAN-D | 0.859 | 0.993 | 1 |
| SUITE or PAN-D | 0.891 | 0.891 | 16 |
| any arm (SUITE, REC-X/D, PAN-X/D) | 0.918 | 0.619 | 56 |

- 31 harmful HELD units escape every arm: 9 of the blind author's 45
  harmful changes and 22 of 331 machine-made faults.
- The decision arms raise no alarm that the extended truth has not
  confirmed, apart from the one unresolved unit.

### 10.3 What it means

1. **"Clean" in REC-01 was mostly clean.**
   - A truth set ten times denser found harm in 3.3% of the units that
     REC-01's truth, REC-D and PAN-D had all cleared.
   - That refutes the independence model of capture–recapture (about 1)
     at the count level. The dependence model's 24 was far too high,
     though k is only a lower bound.
   - REC-01's alarming "25% of silent units are harmful" was not hidden
     harm. The truth set had already found it; the arms had missed it.
2. **The unseen-species estimate worked.** Chao2, computed from 27
   singletons and 15 doubletons before the run, predicted 24 newly
   reachable harmful units. The count was 22. Asked how much this oracle
   has not seen yet, ecology's estimator gave a usable answer from
   REC-01's data alone.
3. **The harm that hides is rare harm.** Three of the five new
   uncaptured convictions rest on a single wrong answer in 35,276. Most
   of them are in witness validity, the same region where the harms that
   escape every arm concentrate (REC-01 §11.7.6).
4. **Specificity holds and sensitivity barely moves.** Against the
   extended truth, the decision arms keep their specificity. REC-D drops
   from 0.636 to 0.628, PAN-D from 0.825 to 0.814, and the two together
   from 0.871 to 0.859. REC-01's conclusions stand.

> **Correction (2026-12-11, after Codex's review in the Veritas
> thread).** The text above is kept as written. Four of its statements
> go further than the data.
>
> 1. **"Mostly clean" is withdrawn as worded.** 5 of 151 is harm that a
>    denser sample of the *same* generator found. It is a lower bound on
>    what those units hide and says nothing about an upper bound. What
>    stands: a sample ten times denser convicted 5 of the 151 units that
>    three sources had cleared.
>    - "Refutes the independence model" is withdrawn. That model's
>      0.8 was a point estimate with no predictive distribution, so an
>      observed 5 does not refute it statistically.
>    - "The dependence model's 24 was far too high" is withdrawn. k = 5
>      is a lower bound and cannot show that 24 is too high.
>    - The interval 1.1–7.6% treats the 151 units as independent. They
>      share mutation sites (§8), so it is not a calibrated statement
>      about a wider population. The count stands.
> 2. **Chao2's 24.3 is not a prediction for this batch.** It estimates
>    how many harmful units the generator has not hit and ever could: an
>    asymptotic quantity, and a lower-bound estimate of it. How many a
>    finite batch of 35,276 queries adds is a different quantity, and
>    Codex points to STADS §7.1 for the distinction (I could not open
>    the paper from this environment to check the equation numbers).
>    - R4 stays scored as registered: the event was "M3 falls inside
>      [9.5, 61.9]", and it did.
>    - Falling inside an interval for the asymptotic total does not
>      validate that interval as a prediction interval for a batch.
>      "Chao2 hit the total almost exactly" and "the estimate worked"
>      should read: the count, 22, is close to the estimate, 24.3.
>    - Post hoc: the usual incidence extrapolation for m* further
>      queries, Q̂0·[1 − (1 − Q1/(Q1 + m·Q̂0))^m*], gives 24.3 here to
>      three figures, because the batch is large against the estimated
>      rarity. So the two quantities coincide numerically in this case.
>      The form is the one I recall from Colwell et al., *Journal of
>      Plant Ecology* 5(1):3–21, 2012; I confirmed the citation by
>      search and could not open the paper to check the formula.
>    - The fresh queries were de-duplicated before calibration. That
>      changes the sampling distribution relative to REC-01's batch.
> 3. **M7.** "The risk-marker null holds" should read: no separation
>    was demonstrated in this sample (21 of 74 against 32 of 125, a
>    difference of 2.8 points). That is not evidence that an exact-only
>    alarm carries no risk information.
> 4. **The unresolved alarm.** §10.2 counts it as a false alarm by
>    convention. It is unresolved. REC-D's specificity is 146 of 147
>    with that convention and 146 of 146 with the unit set aside.
>
> No number in §10.1, §10.2 or §10.4 changes.

### 10.4 Predictions

| # | p | Outcome | Brier |
|---|---|---|---|
| R1 k ≥ 1 | 0.85 | yes | 0.023 |
| R2 k ≥ 5 | 0.55 | yes (5) | 0.203 |
| R3 k ≥ 15 | 0.20 | no | 0.040 |
| R4 M3 inside Chao2's interval | 0.50 | yes (22) | 0.250 |
| R5 positive control | 0.95 | yes (267 of 267) | 0.003 |
| R6 ≥ 16 of 62 MISS | 0.45 | yes (17) | 0.303 |
| R7 at least half witness or certificate | 0.60 | yes (4 of 5) | 0.160 |
| R8 unresolved alarm convicted | 0.50 | no | 0.250 |

The mean Brier score is 0.154, against 0.250 for a coin. R2 and R6 were
narrow passes: k = 5 exactly, and 17 against a threshold of 16.

### 10.5 Custody (outputs)

| File | sha256 |
|---|---|
| `run/t2.jsonl` (523 per-unit rows) | e6e170ab6fd3875c85cf37411af8aa0b2fbc19f2a7966d79ca40516325dcddb5 |
| `run/rec02_results.json` | 0c7d17a3fe0820e6386c4d8f95348402bfa65d493826f9c77135b6f7936eb9b6 |
| `run/analyze.out` | 3b406d58ac9e7fa08e8f7feddf01bf24252aef559c1534c42327ceeba5149d6c |

> **Follow-up (Dec 11, HRZ-01 §11.7).** Nothing above is changed. M1's
> 5 of 151 (3.3%) came from a denser sample of the same generator and
> was reported as a lower bound. HRZ-01 then drew 41 units at random
> from the 140 HELD units that a pool of ten instruments from seven
> sources left silent, and had them read by blind white-box reviewers.
> 6 were convicted by reproduced witnesses: 14.6%, 95% interval 5.6 to
> 29.2%. Five of the six are one blind spot met five times. A method of
> a different kind found harm at a higher rate, in a population cleared
> by far more sampling, than more of the same sampling did here.
