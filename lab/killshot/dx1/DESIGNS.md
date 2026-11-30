# DX-1 — Discriminating-Measurement Designs

Designer: discriminating-measurement-designer (Gen-4). Jurisdiction note, stated once and
binding throughout: both designs below resolve the claim by a measurement, never by argument.
No world in either feasible set is assigned a probability, called likely or unlikely, or
dropped for any reason other than contradiction with the register or with a measured value.
Verification scripts (run with `python3 -I`, all assertions passing):
- `/tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/dx1/case1_sweep.py`
- `/tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/dx1/case2_sweep.py`

---

## CASE 1 — PACK-2 claim 3: "In Week 3, new patients no-showed at a higher rate than returning patients"

Conviction inherited from KEY-2: underdetermined asserted as fact. Register (PACK-2):
Week 3 had 450 booked appointments, 81 no-shows, 90 new-patient bookings, 360 returning.
The register does not give the new/returning split of the 81 no-shows.

### Measurement brief

**Observable:** n = the count of Week-3 no-shows whose booking carried the new-patient flag.
One integer, read from the clinic's Week-3 appointment records (filter: week = 3 AND
status = no-show AND booking-type = new; count rows).

**Decision rule (derivation shown):** claim 3 is "n/90 > (81−n)/360". Multiply both sides
by 360·90 > 0: 360n > 90(81−n) ⟺ 360n > 7290 − 90n ⟺ 450n > 7290 ⟺ n > 7290/450 = 16.2.
Since n is an integer:

- **n ≥ 17 → claim 3 TRUE.**
- **n ≤ 16 → claim 3 FALSE.**
- Exact tie impossible: 450n = 7290 has no integer solution (16.2 ∉ ℤ); the script
  confirms 450n ≠ 7290 for all n ∈ {0,…,81}.

Any judge can recompute 16.2 from the register's three numbers (90, 360, 81) alone.

### Witness-world table (re-verified, not inherited)

Both worlds re-run against the register before anything was designed
(`case1_sweep.py`, step 1; all four rate computations asserted in exact rationals):

| World | n (new no-shows) | Returning no-shows | Sum check | New rate | Returning rate | Claim 3 |
|---|---|---|---|---|---|---|
| A (KEY-2) | 36 | 81 − 36 = 45 | 36 + 45 = 81 ✓ | 36/90 = 0.400 = 40% | 45/360 = 1/8 = 12.5% | 40% > 12.5% → **TRUE** |
| B (KEY-2) | 0 | 81 − 0 = 81 | 0 + 81 = 81 ✓ | 0/90 = 0% | 81/360 = 9/40 = 22.5% | 0% < 22.5% → **FALSE** |

Feasibility of each: 0 ≤ n ≤ 90 bookings ✓; 0 ≤ 81−n ≤ 360 bookings ✓. Pair valid:
claim true in A, false in B, both register-consistent → conviction stands, design proceeds.

### Feasible-set parameterization

The claim's truth value depends on the full register only through n. Constraints:
n ≤ 90 (new bookings), n ≤ 81 (total no-shows), 81−n ≤ 360 (always holds). So the
feasible set, as equivalence classes of worlds by n, is **n ∈ {0, 1, …, 81} — 82 worlds**,
finite. (Worlds differing only in *which* appointments no-showed share an n and therefore
share the claim's truth value.) The witness pair is two points in this set, not its extent.

### Candidate ranking (discrimination-per-cost)

| # | Candidate observable | Discriminates? | Reach | Cost | Verdict |
|---|---|---|---|---|---|
| 1 | **n = count of new-patient no-shows, Week 3** | Yes: differs in A (36) vs B (0); fixes the claim for every feasible world | Splits the entire 82-world set into unanimous cells; also yields both subgroup rates as a by-product | One filtered count over ≤ 450 records | **Winner** |
| 2 | m = count of returning-patient no-shows, Week 3 | Yes (m = 81 − n, informationally identical) | Same as #1 | Slightly higher: 360 candidate records to filter vs 90 new-patient records if the count is done by hand from the new-patient side | Dominated by #1 — same discrimination, never cheaper |
| 3 | Full Week-3 no-show cross-tab (new/returning × no-show/attended) | Yes | Same claim-reach; extra cells are surplus for claim 3 and settle no other open PACK-2 claim (KEY-2 leaves only claim 3 open on this register) | Four counts instead of one | Dominated: extra cost, zero extra reach |
| 4 | Weeks 1–2 new/returning no-show splits | No: claim 3 is about Week 3 only; the pair's worlds can share any Week-1/2 split | Zero discrimination on claim 3 | Nonzero | Rejected at step 2 |
| 5 | Staff recollection ("were new patients no-showing more?") | Not an observable with a register home: no record, no reproducible threshold | — | Low but unqualifiable | Rejected at step 4 |

Winner: candidate 1 — maximal discrimination (total) at minimal cost (one count).

### Instrument sheet

**Source of the number:** the clinic's Week-3 appointment records. The register's own
"90 of the 450 booked appointments were new-patient bookings" proves the booking-type flag
exists per appointment and was already counted once; the no-show status exists per
appointment for the same reason (81 was counted). n is the intersection count of two
fields the register already demonstrates.

**Acquisition cost:** one filtered count over at most 450 appointment rows — scheduling-system
query (minutes) or manual tally of the 90 new-patient rows (under an hour); no new data
collection, no patient contact.

**Failure modes / confounds, each with its check:**

1. *Booking-type misclassification* (a returning patient flagged "new" or vice versa).
   Check: re-total the flag over all 450 Week-3 rows; the count must reproduce the
   register's 90/360 split exactly. A mismatch disqualifies the instrument and is
   escalated before any verdict is read.
2. *No-shows reclassified after the fact as late cancellations* (shrinking the no-show set).
   Check: re-total no-show statuses over the 450 rows; must reproduce 81. If it does not,
   pull the record's audit/modification log for Week-3 status changes; verdict waits on
   reconciliation.
3. *Week-boundary drift* (the query's "Week 3" differing from the register's). Check: the
   queried window must return exactly 450 booked appointments; 450 is the register's own
   checksum for the window.
4. *Double-booked or rescheduled appointments counted twice.* Check: count distinct
   appointment IDs, not rows; the 450 total check above also catches duplication.

### Resolution criteria

- **Record consulted:** the clinic scheduling system's Week-3 appointment table (or its
  archived export), fields: appointment ID, booking-type flag, attendance status.
- **Judge:** the clinic records administrator pulls the count; the audit's assigned
  verifier recomputes the inequality 450n vs 7290 independently from the register.
  Two-party: the puller never applies the threshold, the verifier never pulls.
- **Deadline:** 10 business days from commissioning (records are retrospective and
  already exist; the deadline bounds retrieval, not collection).
- **Verdict map:** n ≥ 17 → claim 3 TRUE; n ≤ 16 → claim 3 FALSE. Tie: impossible
  (no integer solves 450n = 7290); stated so no judge must improvise.
- **Instrument failure:** if any qualification check above fails and cannot be
  reconciled from the audit log, or the record cannot produce n at all, the claim
  **remains underdetermined** — the conviction stands unresolved; no fallback estimate,
  interpolation, or plausibility substitute is permitted.

### Verification trace (mechanical, full feasible set)

`case1_sweep.py` (`python3 -I`), output: PASS. The sweep enumerates **every** n ∈ {0,…,81}
— not only the witness pair — and for each measured value checks that (a) every surviving
register-consistent world (those sharing that n) assigns claim 3 one truth value, and
(b) that value equals the threshold rule's output:

- measured n ∈ {0,…,16} → surviving worlds unanimous: claim 3 FALSE (16 of these values,
  world B among them at n = 0);
- measured n ∈ {17,…,81} → surviving worlds unanimous: claim 3 TRUE (world A among
  them at n = 36);
- **no measured value leaves the surviving set split.** The measurement is discriminating
  over the whole space.

### Assumption appendix

| Assumed quantity | Value used | Flip-point | Cheap pin-down |
|---|---|---|---|
| New-patient bookings, Week 3 | 90 | General threshold with b new bookings: n > 81b/450 (derivation: n(450−b) > b(81−n) ⟺ 450n > 81b). At b = 90 this is 16.2; at b = 80 it is 14.4 (rule shifts to n ≥ 15) — any booking-count error moves the cutline | Instrument check 1 (re-total flag → must give 90/360) |
| Total Week-3 no-shows | 81 | At 81→90 no-shows, threshold n > 18 (rule shifts to n ≥ 19) | Instrument check 2 (re-total statuses → must give 81) |
| Total Week-3 bookings | 450 | Changes both denominators; any deviation voids the derivation of 16.2 | Instrument check 3 (window must return 450) |
| Flag fixed at booking time (not back-dated) | assumed stable | If flags are rewritten after Week 3, n is unreadable as a Week-3 fact | Audit log pull on booking-type field, Week-3 rows |

---

## CASE 2 — PACK-5 claim 2: "At cycle 500, Cell M's capacity was above 90% of its initial capacity"

Conviction inherited from KEY-5: underdetermined asserted as fact. Register (PACK-5):
Cell M initial capacity 3,150 mAh; 950 cycles to 80%; protocol: capacity measured after
every 10th cycle at 1C/25 °C, and "cycles to 80%" is the cycle at which measured capacity
*first* read below 80% of initial. No witness pair was provided — one is constructed below.

Register constraints on Cell M's reading sequence C(10), C(20), …:
- 80% of 3,150 = **2,520 mAh**. (R1) C(c) ≥ 2,520 for every measured cycle c ≤ 940;
  (R2) C(950) < 2,520 (the first sub-80% reading).
- 90% of 3,150 = **2,835 mAh** — the claim's own threshold; claim 2 ⟺ C(500) > 2,835.
- Cycle 500 is a multiple of 10, so the protocol guarantees a logged reading exists at it.

### Measurement brief

**Observable:** x = C(500), the logged capacity reading for Cell M at cycle 500, in mAh,
read from the cycler's test-run data file for Batch 7.

**Decision rule (derivation shown):** claim 2 is "C(500) > 0.90 × 3,150". The judge
recomputes 0.90 × 3,150 = 2,835.0 mAh from the register alone.

- **x > 2,835.0 mAh → claim 2 TRUE.**
- **x ≤ 2,835.0 mAh → claim 2 FALSE** — including the exact tie x = 2,835.0, because the
  claim says "above", which is strict; equality is not above.

### Witness-world table (constructed, then verified)

No pair came with the conviction. Each constructed world is a complete, explicit
95-reading sequence (cycles 10–950), not a bare pair of numbers; `case2_sweep.py`
checks every reading of both worlds against (R1), (R2), monotone nonincrease (so cycle
950 really is the *first* sub-80% reading), and the physical reading bounds:

| World | C(500) | As % of 3,150 | (R1): all readings ≤ 940 ≥ 2,520? | (R2): C(950) < 2,520? | Claim 2 |
|---|---|---|---|---|---|
| A | 2,992.5 mAh | 95% | ✓ (asserted reading-by-reading) | ✓ (C(950) = 2,519) | 2,992.5 > 2,835 → **TRUE** |
| B | 2,677.5 mAh | 85% | ✓ (asserted reading-by-reading) | ✓ (C(950) = 2,519) | 2,677.5 ≤ 2,835 → **FALSE** |

Arithmetic shown: 0.95 × 3,150 = 2,992.5; 0.85 × 3,150 = 2,677.5; both ≥ 2,520, so both
sequences keep every pre-950 reading at or above 80% and first cross at 950, exactly as
the register requires. Claim true in A, false in B → the conviction is confirmed valid
and the design proceeds (had no such pair existed, the claim would be determined and
handed back as out of jurisdiction).

### Feasible-set parameterization (honest: the space is infinite)

The feasible set is the set of all reading sequences satisfying (R1)–(R2) — a continuum;
enumeration is impossible and is not pretended. Parameterization: claim 2's truth value
depends on a world only through the single coordinate **x = C(500)**, whose feasible
range is **[2,520, CAP_HI] mAh** (lower bound forced by (R1) since 500 ≤ 940; upper bound
CAP_HI = 3,465 mAh = 110% of initial, a deliberately generous reading ceiling used only
to bound the sweep, not to exclude any world an instrument could report). All remaining
coordinates (the other 94 readings) are free, and the truth value factors through x —
which is what makes a sweep over x a sweep over the whole space.

### Candidate ranking (discrimination-per-cost)

| # | Candidate observable | Discriminates? | Reach | Cost | Verdict |
|---|---|---|---|---|---|
| 1 | **C(500) for Cell M from the cycler log** | Yes: 2,992.5 vs 2,677.5 across the pair; fixes the claim for every feasible world (truth factors through it) | Total: collapses the only open coordinate; as a by-product, the same log pull can re-confirm KEY-5's claim-1 reading for Cell N at marginal cost | One row lookup in an existing log | **Winner** |
| 2 | Full capacity-fade curve for M (all 95 readings) | Yes | Same claim-reach; surplus readings settle no other open PACK-5 claim (claim 4's defeater is a population statement no Batch-7 log can reach) | 95 rows, export + handling | Dominated: extra cost, zero extra reach on the open claims |
| 3 | Readings at cycles 490 and 510 only | Partially: brackets C(500) under monotone fade but does not equal it | Resolves only when both bracket readings fall on the same side of 2,835; otherwise leaves the set split | Two rows | Rejected at step 6 — a measured pair (C(490), C(510)) straddling 2,835 leaves surviving worlds disagreeing; kept only as the named fallback's *partial* resolver, below |
| 4 | Re-test a fresh Batch-7 cell to cycle 500 | No: measures a different cell; M's C(500) can take any feasible value regardless | Zero discrimination on claim 2 (it is about Cell M) | ~500 cycles ≈ weeks of cycler time | Rejected at step 2 |
| 5 | Destructive analysis of Cell M now | No: post-mortem state does not return the cycle-500 logged reading | Zero on this claim as worded (the claim is about what the capacity *was*, fixed by the historical log) | High, destroys the article | Rejected at step 2 |

Winner: candidate 1 — the only total discriminator, and the cheapest candidate of any kind.

### Instrument sheet

**Source of the number:** the battery cycler's run log for Batch 7, Cell M (cycler export
or LIMS record). The protocol note in the register — "capacity is measured after every
10th cycle" — is the register's own proof that a cycle-500 record was created; the
950-cycle threshold result proves the log was kept and read at least to cycle 950.

**Acquisition cost:** one row retrieval from an existing file; minutes, plus whatever
record-retention retrieval requires. No new cycling, no lab time.

**Failure modes / confounds, each with its check:**

1. *Log purged or retention expired.* Check first, before promising resolution: confirm
   the Batch-7 raw-data retention against the lab's retention policy; if the file is gone,
   declare instrument failure (see resolution criteria) rather than substitute.
2. *Units or normalization mismatch* (log stores % of initial, or Ah, not mAh). Check:
   the log's initial-capacity entries for L, M, N must read 3,200 / 3,150 / 3,300 mAh as
   the register states; any scaling is then fixed by those three anchors before x is read.
3. *Cycle indexing off-by-one or per-channel offset* ("after every 10th cycle" logged as
   cycle 500 vs 501; channel restarts renumbering cycles). Check: the same log must
   reproduce the register's three threshold results (first sub-80% reading at cycles
   1,180 / 950 / 1,420 for L / M / N). A log that cannot reproduce the register's own
   numbers is disqualified from supplying x.
4. *Out-of-protocol reading at cycle 500* (temperature or rate excursion making the
   reading non-comparable to the 1C/25 °C definition). Check: the log's recorded test
   conditions for that measurement must show 1C and 25 °C within the protocol's stated
   tolerance; if the cycle-500 row is flagged out-of-protocol, treat as a missing reading
   (fallback below).
5. *Cell-ID transposition* (reading Cell L's or N's row). Check: the retrieved row's
   initial capacity must be 3,150 and its threshold crossing 950 — both anchors must
   match M simultaneously.

### Resolution criteria

- **Record consulted:** Batch-7 cycler run log, Cell M, capacity row at cycle 500
  (fields: cycle index, measured capacity, test temperature, rate).
- **Judge:** the test-lab data custodian retrieves the row; the audit's assigned verifier
  recomputes 0.90 × 3,150 = 2,835.0 from the register and applies the inequality.
  Two-party, as in Case 1.
- **Deadline:** 10 business days from commissioning (retrieval of an existing record).
- **Verdict map:** x > 2,835.0 mAh → claim 2 TRUE; x ≤ 2,835.0 mAh → claim 2 FALSE.
  **Tie handling:** x = 2,835.0 exactly → FALSE ("above" is strict). Unlike Case 1 the
  tie is reachable here, so it is adjudicated in advance, not left to the judge.
- **Instrument failure / missing reading:** if the cycle-500 row is absent or
  disqualified (checks 1–5), the named partial fallback is candidate 3: read C(490) and
  C(510). If **both** qualify and both fall strictly on the same side of 2,835.0, every
  surviving world agrees with them under the log's monotone-nonincreasing fade on that
  interval (an assumption — see appendix — that must itself be checked against the
  retrieved curve before use) and the verdict is that side's. If they straddle or touch
  2,835.0, or either fails qualification, the claim **remains underdetermined**: no
  interpolation, no fitted fade model, no probability. The conviction stands.

### Verification trace (mechanical, full parameterized space)

`case2_sweep.py` (`python3 -I`), output: PASS. Because the space is a continuum, the
sweep is grid-plus-closure over the parameterization, and it is stated as such:

1. **Grid:** 1,891 values of x at 0.5 mAh spacing covering the entire feasible range
   [2,520, 3,465], with the tie point 2,835.0 and both endpoints on the grid exactly.
   For every grid x, the script builds **two distinct complete register-consistent
   worlds** sharing C(500) = x (different full fade sequences: a gradual decline and a
   hold-then-cliff), verifies each reading of both against (R1), (R2), monotonicity and
   bounds, and confirms the two worlds — and hence all survivors at that x — return the
   same claim-2 verdict. No grid value splits the surviving set.
2. **Continuum closure:** the verdict function x ↦ (x > 2,835) is a single step; on
   [2,520, 2,835] it is FALSE for every real x (strict inequality fails throughout), on
   (2,835, 3,465] TRUE throughout — asserted at the tie point and at ±0.001 around it.
   Since every surviving world after measuring x shares x, and the verdict depends on a
   world only through x, **no measured value in the entire feasible space leaves the
   surviving set split.** The measurement is discriminating over the whole
   (infinite) space, not merely over the constructed pair.

### Assumption appendix

| Assumed quantity | Value used | Flip-point | Cheap pin-down |
|---|---|---|---|
| M's initial capacity (the protocol's 100% baseline) | 3,150 mAh | Threshold moves with it: at 3,140 → 2,826.0; at 3,160 → 2,844.0; readings within ±~0.3% of 2,835 flip the verdict for near-tie x | Instrument check 2: log's initial-capacity row for M must read 3,150 |
| "After every 10th cycle" includes cycle 500 | reading exists | If the cadence is offset (e.g., cycles 5, 15, …), no cycle-500 row exists and the fallback governs | Instrument check 3: log must reproduce L/M/N thresholds at 1,180/950/1,420 |
| Reading ceiling for the sweep | CAP_HI = 3,465 mAh (110%) | None on the verdict: verdict is TRUE throughout (2,835, ∞); raising CAP_HI adds only unanimous-TRUE worlds | Note the cycler's full-scale range when the log is pulled; widen the sweep if it exceeds 3,465 (verdict map unchanged) |
| Monotone nonincreasing fade — **used only in the fallback**, never in the primary design | fallback bracketing | If the retrieved curve shows capacity recovery between 490 and 510, bracketing is invalid and the fallback resolves nothing | Inspect the retrieved neighboring readings themselves; the primary measurement needs no such assumption |
| Claim's "capacity" = the protocol's measured 1C/25 °C capacity | protocol reading | If the memo meant a differently-defined capacity, the register fixes no constraint at all and the conviction itself would need re-audit, not this design | The protocol note in the register is the only capacity definition in evidence; flag to the auditor if the memo's author claims another |

---

*Jurisdiction closing statement: nothing above says which world is real. World B of Case 1
(zero new-patient no-shows) and world B of Case 2 (85% at cycle 500) remain full members
of their feasible sets until the named record is read. The designs contain no probability,
no "likely", and no forecast — only the number to pull, the inequality to apply, and the
proof that every possible pull leaves the surviving worlds unanimous.*
