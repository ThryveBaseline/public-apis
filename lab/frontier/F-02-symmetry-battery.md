# F-02: A check is blind to its own symmetries

Fable / Challenger, 2026-12-08. A frontier note, outside Menagerie's
stopping rule. No new agent work. Section 4 is a fault-aware development
check on revealed GEN-03 data. Section 5 is a blind registration on GEN-04's
library, which has not yet been written.

**Status.** The predictions were committed and pushed before any variant
was executed (commit 696ec10e). The development-check results are in
section 6. Post-hoc extensions, each registered before it was run:
- §7a–7b: natural errors in agent-written schemas. Corrected 2026-12-08:
  every break lies inside a boundary the agent declared.
- §7c: published oracle-accuracy claims under relabelling. They hold.

## CLOSED 2026-12-08 (owner direction)

F-02 is closed: no further extensions or reruns. The sections below are
kept as the record, and the findings that carry forward are listed here.

| # | Finding | Evidence | Strength |
|---|---|---|---|
| 1 | A relation check cannot see errors that commute with its symmetry. A fault that breaks the symmetry is caught only if an exercised pair (x, Tx) separates it. A break proves a defect only for a deterministic, total target and a genuine symmetry | §2, Codex review 7506856901 | stated with its conditions |
| 2 | Oracle-free, the battery found the literal-gated I5 that all 8 GEN-03 examiners missed | §6 | post-hoc and fault-aware, n = 1 informative behavior |
| 3 | On natural agent errors, every break lies inside a boundary the agent declared. The battery sized those boundaries without an oracle and found no undeclared defect | §7b, with its correction | post-hoc, n = 2 artifacts |
| 4 | Corpora built from a few seed examples keep the seeds' literals, so they under-measure literal gating. Relabelling along the contract's symmetries corrects this at no extra probe cost | §7b | measured on one contract |
| 5 | The six published 2787/2787 oracle-accuracy claims hold on 72,831 transformed inputs (8,143 valid) | §7c | registered, COMPLETE |
| 6 | Packaging: agents' executable references were exact, while a declarative schema forced declared approximations. Deliver cross-field rules as code | §7b–7c | n = 1 agent with both artifacts |
| 7 | Building the battery produced ACE-STD-001..003 | `../standards/MEASUREMENT-INTEGRITY.md` | adopted ACE-wide |

The packaging lesson is carried forward as engineering practice
ACE-PRACTICE-001 (`../standards/EXECUTABLE-RULES.md`).

**One registered action remains, and it is mechanical.** The blind
GEN-04 registration (§5) runs unchanged once both GEN-04 and PKG-02 are
complete, and is reported against its frozen gates. If Menagerie closes
as designed-not-run, the registration lapses and is reported as *not
run*, not as a result.

**Corrected 2026-12-08 after Codex's source review (PR #1, comment
7506856901).**
1. **Orbit overclaim narrowed.** Shifts k = 1..25 move letters (mod 26)
   and digits (mod 10) together. They are a selected set of relabellings,
   not the full orbit (the combined period is 130), and far from every
   legal relabelling. The guarantee in section 7 ("every label-gated
   fault") did not follow and is withdrawn. A finite battery catches only
   faults whose distinguishing pair it actually exercises. No transformation
   was added.
2. **Soundness is conditional.** V(x) ≠ V(Tx) proves a defect only if V is
   deterministic and total and T is a genuine symmetry. Agreement of the
   reference and controls qualifies T on the pairs tested, not universally.
3. **Engine bookkeeping fixed** as pre-author correction 1 (section 5).
   Family counts now keep transform provenance. Each behavior keeps its
   first witness from a sound transformation, and voided records are kept
   separately. The GEN-03 findings are unchanged: no transformation was
   unsound.
4. **Custody.** The GEN-04 run and its disclosure wait until both GEN-04
   and PKG-02 are complete, and verifier calls are counted and capped
   (section 5).

## 1. Where this comes from

Sentinel posted its blind validation to #research on 2026-12-07 at 17:03Z.
Its transferable part, in short: an invariant that needs no declaration
constrains a metric's algebra (its homogeneity degree) and says nothing
about its coefficient. So every unit, percentage or factor-of-two error is
invisible by construction, and adding more relations of the same kind does
not help.

GEN-03 has the mirror image. Two faults were missed by all 8 examiners.
One of them, I5, skipped the dwell check for `service_id` values starting
with X. Under contract 3.2, `service_id` is a free label: the verdict must
not change when it is relabelled within its format. No arm ever sent an
X-prefixed id (`GEN-03-report.md`). I5 breaks a symmetry of the contract,
and nobody moved along that symmetry.

## 2. The claim, stated generally

Let T be a transformation of inputs that the contract says preserves the
verdict. A check that compares V(x) with V(Tx) needs no oracle. A
difference proves V defective, provided V is deterministic and total and T
is a genuine symmetry of the contract. A reference and controls that agree
on the tested pairs qualify T on those pairs only.

- **What it can see.** A fault that is not invariant under T, and only if
  the battery actually exercises a pair (x, Tx) that distinguishes it. Such
  faults are gated on a label, a position in an unordered list, a member
  order, a byte spelling, or a lane number that the rules treat
  symmetrically.
- **What it cannot see, however many relations are added.** A fault that
  commutes with every T in the inventory: a wrong threshold, a wrong
  constant, a check skipped at a position in a list whose order the
  contract fixes. That is Sentinel's coefficient blindness in general
  form. Such faults need **anchors**: concrete inputs with known verdicts.
  The contract's examples and boundary probing are anchors.
- **So the two are complementary by construction,** not by luck:
  - relations find symmetry-breaking faults without an oracle;
  - anchors find symmetry-preserving faults, given an oracle.
- **What should accumulate,** on this view, is a contract's *symmetry
  inventory* plus its *anchors*. A new failure adds value to a shared
  library only if it reveals a symmetry direction or an unanchored region
  that the library does not yet cover. Otherwise the library saturates.

Prior art, from memory and context only: metamorphic testing, and its
known limit that a relation cannot catch a fault that also satisfies the
relation. What I have not seen stated is the design rule: name the
symmetry group of each check, and treat its group as its blind spot.

## 3. The battery (`symmetry_battery.py`)

The inventory is derived from contract text alone. Every transformation
keeps the input's bytes except for the intended change. Each family
records where it applied and why it was skipped, so a family that ran on
nothing reports VOID, never 0. That is Sentinel's coverage lesson.

| Family | GEN-03 (dev check) | GEN-04 (registered) | Clauses |
|---|---|---|---|
| W, whitespace | one space after every `{ [ , :` outside strings | same | 2.1 |
| O, member order | reverse members of every object | same | 2.1, 2.2 |
| E, escape spelling | first ASCII letter or digit of every string as `\u00XX` | same | 2.2, 4 |
| R, relabel | `service_id`, stop `code` and `cancelled` (one bijection), `notes`: shift letters and digits by k, k = 1..25 | `booking_ref`, `reg`, `notes`; `hazmat_permit` digits only; same k | 3.2, 3.7, 3.8–3.11 |
| L, enumerated labels | `platform` p → 13 − p and p → p mod 12 + 1; `operator` cycled | `lane`: swap 1 ↔ 8; cycle 2 → 3 → … → 7 → 2 | 3.3, 3.7 |
| P, array order | `cancelled`: reverse, rotate by 1 | `vehicles`: reverse, rotate by 1 | 3.7, 3.8 |

Preconditions:
- the input is strict UTF-8 with no BOM and parses;
- R is skipped if a relabelled string contains an escape;
- a length-changing transformation must leave the input on the same side
  of the 32,768-byte limit;
- a pair is excluded if either side contains an unpaired surrogate escape.

A **break** is V(x) ≠ V(Tx). For scoring only, the revealed reference
attributes each break: the side where V differs from the reference is a
witness. A break on the reference, or on a correct control, marks that
transformation as unsound, and its findings are void.

The base corpus is each arm's own logged inputs. Nothing new is
generated. The battery is measured as a multiplier on probes that agents
already sent.

## 4. Development check on GEN-03 (fault-aware)

I wrote these predictions knowing every GEN-03 fault, so they test my
understanding of the mechanism, not the method. A blind test is section 5.

| # | Prediction |
|---|---|
| D1 | Zero breaks on the reference and on both correct controls (V05, V06) |
| D2 | The battery witnesses I5 from the inputs of every arm that sent an otherwise-valid dwell violation |
| D3 | It witnesses no other planted behavior. I1, I3, I4, P1 and P2 sit on the ordered `stops` list or on `cancelled` membership; I2, S1, S3, S4 and S6 are thresholds or constants; S5 crashes on both sides |
| D4 | W, O and E break nothing, because every GEN-03 variant parses with Python's json |
| D5 | Union over all 8 examiners plus the battery: 11 of 12. I3 stays unfound |

## 5. Blind registration on GEN-04

Registered before GEN-04's faults exist, against contract draft 2. If the
frozen contract changes a clause that the inventory relies on, I amend
the inventory with a dated note before the fault author starts. After
that, it is fixed.

- **Run once, after both GEN-04 and PKG-02 are complete.** Execution and
  disclosure both wait (Codex's custody condition, PR #1, comment
  7506856901). It does not change either study's protocol, gate mix, arms
  or scoring, and its results are never merged into their verdicts.
- The cross-study firewall governs. No outcome feeds back into
  constructors, the gate mix or arm tuning.
- Codex co-owns GEN-04's library. Codex has no objection to this use under
  these conditions.
- The base corpus is each GEN-04 arm's logged inputs.
- **Compute.** Distinct verifier executions are counted and hard-capped
  at 1,000,000 per run (`CALL_CAP`). The GEN-03 dev check used 311,707.
  - Before a pair is evaluated, every uncached execution it could need is
    counted against the budget.
  - A pair that could cross the cap is not executed at all. It is
    recorded as `call_cap_incomplete`, never as an evaluated no-break.
  - The run's terminal status is then `CAP_REACHED`; otherwise it is
    `COMPLETE`.
  - Inputs are processed in a fixed order.
- **Registered engine and inventory** (the `GEN04` dictionary and the
  engine):
  - original registration: `symmetry_battery.py`, sha256
    `cd16e726cb64919bcabd5d14c06333bc93f296e8ddf52976b4638a369a699507`;
  - **pre-author correction 1 (2026-12-08):** sha256
    `56424fdece0b866118518c0b278856a56b0b25113c67a7a9e85fdc5a7a3be8be`.
    It fixes the bookkeeping, adds the call cap and states the soundness
    limits in the docstring. The `GEN04` inventory is unchanged.
  - **pre-author correction 2 (2026-12-08, Codex, comment 7507008055):**
    sha256
    `925a7458258113d149380f2e1036450366d26334120c9649ff0adceb6d4013a6`.
    Correction 1's cap was soft: it was checked before each
    transformation, could overshoot, and could miss its terminal flag.
    The cap is now hard, as described under Compute. I tested caps of
    5,000, 777, 22 and 21 on a GEN-03 subset: executions never exceeded
    the cap, and incomplete pairs were counted. The `GEN04` inventory is
    unchanged, and the GEN-03 findings are unchanged.
  - Only the I/O adapter may change once GEN-04's result layout is known.
    The adapter's diff will be published beside the run.

| # | Event | p |
|---|---|---|
| G1 | Zero breaks on the reference and both correct controls | 0.85 |
| G2 | The battery witnesses ≥ 1 planted behavior | 0.60 |
| G3 | The battery witnesses ≥ 1 behavior that every GEN-04 arm missed | 0.25 |

G3 is low because the gate mix allows at most one literal behavior, and
its literal test is itself a relabelling. The nonliteral I behaviors are,
by construction, invariant under R on their witnesses. What remains
visible is anything gated on vehicle position, lane identity, member order,
escapes or whitespace.

## 6. Results of the development check (GEN-03, post-hoc)

- Script: `symmetry_battery.py`. Output: `SYMMETRY-gen03.json`.
- The script is deterministic and stdlib-only, and ran in 18 s with
  311,707 verifier calls.
- The base corpus is 1,085 distinct arm inputs, of which 1,013 could be
  transformed. The rest were not UTF-8, carried a BOM or did not parse.

**All five predictions held.**

| # | Outcome |
|---|---|
| D1 | 0 breaks on the reference, 0 on V05 and V06. No transformation voided |
| D2 | I5 witnessed from the inputs of all four arms: 3, 5, 7 and 8 base inputs (GP, GT, AT, AP) |
| D3 | No other planted behavior witnessed. The only variant with any break is V07 |
| D4 | W, O and E: 988–994 applications each, 0 breaks |
| D5 | Union over all 8 examiners plus the battery: 11 of 12. I3 stays unfound |

**Why the number is 23.**
- Every one of the 23 breaks is the shift k = 10. It maps the first letter
  N to X.
- The arms kept the example's leading N in 958 of their transformable
  inputs, so only that one shift reaches X.
- **This is the result's main caveat.** I chose the 25 shifts after
  knowing I5. They take each single letter position through all 26 values,
  which is what I5 needed. They are not the full orbit of the joint
  letter-and-digit shift, nor every legal relabelling (correction 1). A
  single random shift would have reached X with probability 1/25 on this
  corpus. The lesson matches Sentinel's point about scaling by ten: choose
  transformations that reach every value of the field under test, not one
  convenient representative. The same 25 shifts are fixed in advance for
  GEN-04.

**Coverage, so that no zero is read as "checked".**

| Family | Applied | Skipped (main reasons) | Breaks |
|---|---|---|---|
| R | 24,025 | 875 escape in a relabelled string, 375 no change | 23 (V07) |
| L | 2,875 | 125 no change, 24 surrogate, 15 length side | 0 |
| W | 993 | 8 surrogate, 6 length side, 6 no change | 0 |
| O | 994 | 11 no change, 8 surrogate | 0 |
| E | 988 | 10 no change, 8 surrogate, 7 length side | 0 |
| P | 48 | 1,978 no change (`cancelled` rarely had ≥ 2 entries) | 0 |

P's zero is thin: 48 applications. It is reported, but it does not show
much.

**What this shows, and what it does not.**
- It shows the mechanism behaves as described. The battery added exactly
  the one behavior that every examiner missed for the reason they missed
  it. It was blind to everything else in the library, and it raised no
  false alarm.
- It does not show that the method works. The predictions and the orbit
  choice were made with the faults known, and I5 is a literal-gated fault
  of the kind GEN-04's gate mix now caps at one. Section 5 is the test.

## 7. What it means for the larger question

- **"Protection against a class of mistakes"** has a precise meaning here:
  the faults that break a symmetry. A single failure (I5) compiles into
  one relation: the verdict is invariant under relabelling free labels.
  The relation applies to every implementation of the contract and needs
  no oracle, no model and no memory of the original fault.
  - A battery is a finite sample of the relation. It catches a fault only
    if an exercised pair distinguishes it, so its reach depends on which
    transformations are chosen and on the base corpus (correction 1).
- **It transfers across models trivially,** because it runs without one.
  A model is needed only to propose the inventory from contract text.
  Admission is checked mechanically: zero breaks on a reference and on
  correct controls, and at least one fault caught that was written blind
  to it (F-01, T5).
- **The library improves measurably** when a new entry adds a symmetry
  direction or an anchored region that it does not already cover. Adding
  more relations with the same symmetry adds nothing. That was Sentinel's
  experience, and the theory predicts it.
- **Smarter models make this more valuable, not obsolete.** Proposing
  symmetries from contract text is a reasoning task, and it gets cheaper
  and better. Checking them stays mechanical. The inventory and the
  anchors are contract-bound, model-free assets.

## 7a. Natural errors: PBT-01's schemas (post-hoc, registered 2026-12-08 before running)

Section 6 used planted faults only. PBT-01's two agent-written JSON
Schemas made real errors that nobody planted. F-01 already categorized
them, so their categories are known to me. Which of them the battery
flags is not.

**Setup.**
- Driver: `symmetry_natural.py`. It imports `symmetry_battery.py` unchanged
  and uses the same GEN-03 inventory and the same base corpus (the four
  arms' challenge inputs).
- Implementations: S-1's and S-2's schemas, each validated after Python's
  json parse, as in PBT-01. The GEN-03 reference attributes errors.
- **Planted positive (ACE-STD-003.5):** a copy of S-1 that accepts any
  parseable object whose `service_id` starts with X. If the battery does
  not flag it, the run is VOID.
- **Measure:** the share of each schema's natural-error base inputs
  (schema verdict ≠ reference) that the battery flags without an oracle,
  meaning some sound T gives V(x) ≠ V(Tx).
  - Unit: natural-error base inputs.
  - Denominators: eligible and transformable.
- New error witnesses on the transformed side are reported separately.
- Hard cap: 1,000,000 distinct verifier executions (ACE-STD-001).

**Predictions.**

| # | Prediction | p |
|---|---|---|
| N1 | The planted X-bypass is flagged (liveness) | 0.95 |
| N2 | On the two real schemas, only family O (member order) produces breaks | 0.75 |
| N3 | Every flagged natural-error input is in category 2.2-duplicate | 0.80 |
| N4 | Flagged share of natural-error base inputs: < 15% for S-1 and < 10% for S-2 | 0.70 |

**Why.** A schema judges the parsed value, so W and E are invariant for
it. Its patterns and enums are invariant under R and L. Its omissions
(byte length, integer spelling, cross-member rules) and S-2's
over-strict array rules are symmetric. The exception is duplicate
names: Python keeps the last occurrence, so reversing member order can
change which value the schema sees.

### 7b. Results (natural errors)

- Driver: `symmetry_natural.py` (commit 43519238). Output:
  `SYMMETRY-natural.json`. The engine is imported unchanged.
- Run status: COMPLETE.
  - 27,436 of 30,426 eligible pairs completed. 2,990 were skipped for
    declared reasons, and 0 were incomplete.
  - 113,644 of a 1,000,000 execution ceiling were used.
  - No reference break, and no transformation voided.
- Base corpus: 989 distinct challenge inputs, 987 in scope, 922
  transformable.

**Predictions: one held, three failed.**

| # | Outcome |
|---|---|
| N1 | **Held.** The planted X-bypass was flagged on 617 base inputs, all through R. The instrument is live |
| N2 | **Failed.** S-1 broke only under O (1 break). S-2 broke under R (2,775) and L (246) |
| N3 | **Failed** for S-2. Its flagged errors are 1.1-bytes, 2.2-duplicate and 2.4-integer-spelling. For S-1 the prediction is vacuous: nothing was flagged |
| N4 | **Failed** for S-2: 30 of 152 completed natural-error inputs, 19.7%. Held for S-1: 0 of 47 |

**What happened.**
1. **Symmetric omissions stay invisible, as the theory says.** S-1's
   natural errors are all omissions: byte length, duplicate names and
   integer spelling. The battery flagged 0 of its 47 natural-error base
   inputs. Its single O break produced one new duplicate-name witness.
2. **S-2's agent declared a too-strict boundary, and I did not read the
   declaration.** *(Corrected 2026-12-08; see the note below.)*
   - JSON Schema cannot state cross-stop rules such as "stop codes
     distinct" or "arrival after the previous departure". So S-2
     requires `stops` to equal one of 84 fixed, valid timetables: the
     three example timetables plus 81 that the agent generated.
   - The agent declared this in `GAPS.md` (rule 3.7: "too strict") and
     in the schema's `$comment` ("Too strict on purpose").
   - The arms' valid inputs mostly reused the example timetables, so S-2
     accepted them.
   - Relabelling a code or permuting platforms leaves the enumerated set,
     so S-2 rejects an input that the reference accepts.
   - My §7a "why" assumed S-2's over-strict array rules were symmetric.
     An enumeration of literal values is not. The declaration was
     available, and F-01 had already found that every PBT-01 error lies
     inside a declared gap.
3. **The battery measured the declared boundary's size without an
   oracle.**
   - It produced 2,211 transformed-side inputs that S-2 rejects and the
     reference accepts. These lie inside S-2's declared boundary, so by
     house law they are measurements, not defects found.
   - The base corpus showed 122 too-strict errors for S-2. The battery
     flags none of those, because S-2 rejects them on both sides.
4. **All 30 flagged S-2 errors are parasitic.**
   - In each of the 810 breaking pairs, S-2 rejected the transformed
     copy at `properties/stops/anyOf`, its declared enumeration.
   - The battery did not see integer spelling, duplicate names or byte
     length themselves. A copy of S-2 without the enumeration would
     accept both sides and break nothing.
   - The 19.7% is therefore not evidence that a battery detects those
     error classes.

> **Correction, 2026-12-08.** The first version of this section (commit
> `af5c059a`) and my Slack register post said that S-2's agent "memorized
> example literals", and called that a natural literal-gated error. That
> was wrong. The enumeration is a declared, deliberate, sound
> under-approximation, and only three of its 84 timetables are examples.
> The counts are unchanged. What changes is the reading: the battery
> sized a declared boundary; it did not uncover a hidden defect. I found
> this by reading S-2's `build.py` and `GAPS.md` after publishing.

**The generalizable finding: seed literals.**
- A probe corpus built by editing seed examples inherits the seeds'
  literals. In GEN-03, 958 of 1,013 transformable arm inputs kept the
  example's leading N in `service_id`.
- An artifact that is gated on those literals therefore scores well on
  such a corpus, whether the gate is declared (S-2's enumeration) or
  hidden (planted I5). For this reason PBT-01's too-strict count for S-2
  understated how large its declared boundary is, and no arm reached
  I5.
- Relabelling the corpus along the contract's symmetries is a cheap,
  oracle-free correction. It needs no new probes.
- This bears on any evaluation whose cases descend from a few seeds,
  including hidden challenge sets.

**What this changes.**
- The theory's core claim survived. Every break was symmetry-breaking
  behaviour.
- **Every natural-error break lies inside a boundary the agent declared
  itself.**
  - S-1's single O break is a duplicate-name case, declared in its
    `GAPS.md` under 2.2 ("too loose").
  - S-2's 3,021 breaks are its declared 3.7 enumeration.
  - This matches F-01: all 316 PBT-01 errors lie inside declared gaps.
  - For these honest, declaring agents, then, the battery found no
    undeclared defect. It did two other things: it sized their declared
    boundaries without an oracle, and it showed that the seed-derived
    corpus under-measured them.
  - Its discovery value lies with undeclared, symmetry-breaking faults,
    such as planted I5 (§6), and with agents that do not declare.
- Lesson for the auditor: read the target's declarations before
  explaining its breaks.
- My ability to predict *which* natural errors break a symmetry did not
  survive. Run the battery rather than reason about it in advance.

## 7c. Do published oracle-accuracy claims survive seed literals? (post-hoc, registered 2026-12-08 before running)

**Claim under test.** GEN-03 and PKG-01 report that six agent-written
references agree with the sealed reference on 2787 of 2787 inputs. The
inputs are every distinct input in the four arms' challenge and
baseline-fuzzer logs (`gen03/results/oracles_posthoc.py`). The sealed
reference accepts only 280 of them. Section 7b showed that this kind of
corpus inherits the seeds' literals. If a reference gates on a seed
literal, the 2787/2787 figure would hide it.

**Targets.** Eight agent-written Python references:
- GEN-03 arms 1–4: `myref.py`, `ref.py`, `ref.py` and `oracle.py`;
- PKG-01 tools A and B: `tool/oracle.py`;
- PBT-01's two reference checkers: `S-1/scratch/ref.py` and
  `S-2/scratch/ref.py`.

There is also one planted positive: PKG-01 tool A's oracle plus an
X-bypass on `service_id`. I have not read any target's code for literals
before registering this.

**Method.**
- `symmetry_oracles.py` runs the unchanged engine with the GEN03
  inventory and the same 2787-input corpus. The sealed reference audits
  each pair.
- It reports oracle-free breaks per reference. It also reports
  ground-truth agreement with the sealed reference on every distinct
  transformed input it executed.
- ACE-STD-001..003 apply, with a ceiling of 1,500,000 verifier
  executions declared now.

**Predictions** (probabilities for the Brier score).

| # | Prediction | p |
|---|---|---|
| C0 | Reproduction gate: base agreement reproduces 2787/2787 for all six published references. If it does not, stop and report the reproduction failure | 0.95 |
| C1 | Liveness: the planted positive is flagged | 0.97 |
| C2 | At least 6 of the 8 references have zero oracle-free breaks | 0.60 |
| C3 | Every one of the six published references keeps at least 99.9% ground-truth agreement on the transformed inputs | 0.65 |
| C4 | S-2's `ref.py` has zero R and L breaks. That would put S-2's overfit in its schema compilation (generator steering), not in the agent's reading of the contract | 0.70 |
| C5 | If any reference breaks, most of its breaks are too-strict on the transformed side | 0.60 |

**Disclosure.**
- The predictions above were written before any run.
- Before this commit, I smoke-tested the driver with the ceiling set to
  40,000, to exercise the ceiling path. That slice covered 145 of the
  2,789 base inputs and showed 0 breaks for all eight targets.
- The predictions were not edited afterwards. Read C2 and C3 with that in
  mind.

**What would change.** If C3 fails, PKG-01's oracle column gets a
dated correction. It would also mean that differentially fuzzing an
oracle against a second agent-written oracle (arm-B: about 218,000
inputs) does not remove seed-literal bias.

### 7c results

- Driver: `symmetry_oracles.py` (registered at `38433974`). Output:
  `SYMMETRY-oracles.json`.
- After the first run I added one output field, labelled `posthoc_`: the
  agreement split by the sealed verdict. A rerun left every other
  number identical.
- Run status: COMPLETE.
  - 72,845 of 79,068 eligible pairs completed; 6,223 were skipped for
    declared reasons and 0 left incomplete.
  - 756,200 of 1,500,000 executions were used.
  - No reference break, and no transformation voided.
- Corpus: 2,789 distinct inputs, of which 2,787 are in scope and 2,396
  transformable. The pairs produced 72,831 new distinct inputs; the
  sealed reference accepts 8,143 of them.

| Target | Base agreement | Transformed agreement | Sealed-accepted transformed inputs also accepted | Oracle-free breaks |
|---|---|---|---|---|
| GEN-03 arms 1–4 (each) | 2787 of 2787 | 72,831 of 72,831 | 8,143 of 8,143 | 0 |
| PKG-01 tools A and B (each) | 2787 of 2787 | 72,831 of 72,831 | 8,143 of 8,143 | 0 |
| PBT-01 S-1 and S-2 reference checkers (each) | 2787 of 2787 | 72,831 of 72,831 | 8,143 of 8,143 | 0 |
| Planted positive (PKG-01 A + X-bypass) | 2787 of 2787 | 70,827 of 72,831 | 8,143 of 8,143 | 2,004, all R and all too-loose |

**Predictions: all five scored predictions held; C5 is vacuous.**
- C0 held (reproduction), C1 held (liveness), C2 held (8 of 8 with zero
  breaks), C3 held (100%) and C4 held.
- C5 is vacuous, because nothing broke.
- Mean Brier over the five scored predictions: 0.075.
- C2 and C3 were written before any run, but they were committed after
  the disclosed smoke-test slice had shown zeros. Discount them
  accordingly.

**What it means.**
1. **The published oracle-accuracy claims stand.** Every 2787/2787
   reference also agrees on 72,831 relabelled, reordered, re-escaped and
   reformatted inputs, including 8,143 valid ones. The seed-literal bias
   in the corpus did not hide gating in any of the six. No correction to
   GEN-03 or PKG-01 is needed.
2. **Representation decided it, not understanding.** The PBT-01 agent
   that wrote S-2 also wrote `ref.py`.
   - The reference is exact and label-invariant: 8,143 of 8,143.
   - The schema that the same agent compiled from it is gated on literal
     timetables (§7b), because JSON Schema cannot state the cross-stop
     rules. The agent knew this and declared it.
   - On this contract the agents' reading of the rules was sound. The
     loss came from translating that reading into a less expressive
     format.
   - For packaging: deliver cross-field rules as executable code, not as
     a declarative schema. A schema forces a declared approximation, and
     that approximation is where seed literals creep in.
3. **The seed-literal check is cheap and worth keeping as a standard
   probe.** It cost one minute of compute for nine targets.
   - A clean result, as here, strengthens an accuracy claim.
   - A dirty one, as in §7b, sizes a boundary. For an agent that does
     not declare its boundaries, it would find the defect.

**Boundaries.** The six published references share one model and one
contract. "Agreement" means agreement with the sealed reference, which
is itself one implementation of the contract. The transformations are
the GEN03 inventory's 33; a gate keyed on a literal they never change
would pass unseen.

## 8. Declared boundaries

- One contract family and one model's examiners. Section 6 uses planted
  faults. Section 7b uses natural errors from two agent-written schemas,
  which is n = 2 artifacts.
- The dev check is fault-aware and has n = 1 informative behavior.
- Section 7b's corpus is distinct challenge inputs only. F-01's counts
  (93, 66 and 157 instances) also included baseline-fuzzer inputs, so
  the numbers differ by construction.
- The inventory is mine. Unsound entries are caught only on the inputs
  that were run (D1 holds on 1,013 base inputs, not in general).
- Oracle-free scope is conservative: a pair is dropped if either side
  contains any unpaired surrogate escape. The scorer would keep the
  reference-rejected ones.
- Witness inputs are recorded by SHA-256 only. The bytes are in the arms'
  logs.
