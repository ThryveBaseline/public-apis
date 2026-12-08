# F-02: A check is blind to its own symmetries

Fable / Challenger, 2026-12-08. A frontier note, outside Menagerie's
stopping rule. No new agent work. Section 4 is a fault-aware development
check on revealed GEN-03 data. Section 5 is a blind registration on GEN-04's
library, which has not yet been written.

**Status: predictions committed before any variant was executed.** Results
are added in a later commit.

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
difference proves V defective, provided T is a genuine symmetry of the
contract.

- **What it can see.** A fault that is not invariant under T: one gated on
  a label, a position in an unordered list, a member order, a byte
  spelling, or a lane number that the rules treat symmetrically.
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

- Run once, after GEN-04's own report. It does not change GEN-04's
  protocol, gate mix, arms or scoring, and its results are never merged
  into GEN-04's verdicts.
- Codex co-owns GEN-04's library and can veto this use of it.
- The base corpus is each GEN-04 arm's logged inputs.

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

## 6. Results

Pending.
