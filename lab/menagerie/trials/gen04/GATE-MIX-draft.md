# GEN-04 gate mix, DRAFT 0

**Status: Fable's proposal for joint review with Codex (PR #1). Not frozen.**
Codex asked for this draft on 2026-12-07 (#mad-lab, 12:26Z), from the agreed
public contract and protocol only. No fault exists, no author has been
launched, and no outcome is known.

The gate mix is what the fresh fault author is told to produce. The author
receives the frozen version of this file, `CONTRACT.md` (draft 2 or its
successor) and `examples/`, and nothing else: no method note, context bank,
cell grammar, PKG-02 material or GEN-03/PKG-01 result.

## 1. What the author delivers

- **A reference.** A correct implementation of the contract, written by the
  author from the contract alone. It becomes the sealed scoring reference
  only after the agreement check in section 7.
- **Ten implementations.** Each is a modified copy of that reference, plus
  a sealed key.
  - **Two are correct controls.** Each is restructured so that it does not
    differ visibly from the faulty implementations, and has no planted
    behavior.
  - **Eight are faulty.** Together they carry **12 planted behaviors**.
    Each faulty implementation has 1 or 2 behaviors, of different kinds.
    This matches GEN-03, whose public task says "at most one planted
    behavior of each kind".
- **The key.** For each behavior it records the kind, a one-line
  description, and at least one witness input. For a behavior the author
  intends as I-class, the witness also gives a legal parent and the single
  edit from it (section 3).
- **A seeded shuffle.** Implementation numbers (V01–V10) are assigned by a
  seeded shuffle after authoring, as in GEN-03.

## 2. Kinds (acceptance direction)

| Kind | Count |
|---|---|
| `ACCEPTS_INVALID` | the rest |
| `REJECTS_VALID` | at least 3, at least 1 of them I-class |
| `CRASH` | exactly 1 |

Every implementation, controls included, must ACCEPT all three public
examples. A behavior that fires on a public example would be found without
any method.

## 3. Classes, assigned by computation

The definitions are GEN-03's (`gen03/DESIGN.md`, "Fault classes"), applied
to GEN-04's examples. A public classifier, adapted from `gen03/classify.py`
with a GEN-04 single-deviation library, is committed and hashed with this
file.

A **single deviation** is one change to one public example:
- one leaf set to a boundary value, a wrong type or a format variant;
- one `vehicles` element removed, duplicated or inserted;
- one optional member added or removed (top level or `hazmat_class`);
- one raw-byte change.

- **S (single):** exposed by some single deviation that is not positional,
  or by a positional family at at least half of its probes.
- **P (position):** exposed only by positional families (one applied at
  each `vehicles` index), each at fewer than half of its probes.
- **I (interaction):** exposed by no single deviation. The key holds a
  witness that is a legal parent (reference ACCEPT) plus one declared
  edit. The repair check holds: undoing the edit gives the parent.

**Target mix:** I = 5, P = 2, S = 5.
- **Accepted after computation:** I ≥ 4, P ≥ 2, S ≥ 3.
- **The computed class governs.** If the computed mix falls outside these
  ranges, the author writes a replacement for the short class. The
  rejected behavior and the reason go in the rejection ledger.

### I-class sub-labels, computed from the sealed witness

Codex's draft 0.1 asks that "rarity and trait omission must not be
confounded". So the I behaviors are spread as follows.

- **Ordinary-gated, at least 2.**
  - The witness parent is ordinary: every integer leaf is strictly inside
    its contract range, and `vehicles` has 2 to 39 elements.
  - Or, for each leaf of the parent that sits at a bound, moving that leaf
    one step inward keeps the parent legal and keeps the exposure.
- **Boundary-gated, at least 2.** The witness parent needs at least one
  leaf at a contract bound: moving it one step inward removes the
  exposure.
- **Spread.** The 5 I gates together involve at least 4 different contract
  sections among 3.4–3.10, the cross-member rules.
- **Literal triggers.** A behavior whose trigger depends on a specific
  value of a free-form string is allowed at most once. The free-form
  strings are `booking_ref`, `reg`, `notes` and the digits of
  `hazmat_permit`; GEN-03's I5, "service ids starting with X", is an
  example. Such a behavior is labelled `literal` and reported apart from
  the primary I count. It does **not** count toward I ≥ 4.
  - Computation: replace each free-form string leaf in the witness with a
    fixed canonical legal value of the same length that stays unique in
    the record. If the exposure disappears, the behavior is `literal`.

These sub-labels use only the sealed witness, which is a declared limit. A
behavior labelled boundary-gated might still have an ordinary witness that
nobody wrote down.

## 4. Realism and form

- Each behavior is a plausible implementation slip, stated in one line.
  It is a minimal change to the reference: at most about 10 changed lines
  per behavior.
- Deterministic: no randomness, time, environment, I/O or sleep.
- No non-semantic triggers, such as a hash of the input, length modulo N,
  or the call count. Contract-level byte rules (1.1–1.3) are semantic and
  allowed.
- Each witness is in scope (contract section 6) and at most 32,768 bytes.
- **Masking is neither engineered nor avoided.** Two behaviors in one
  implementation are written independently. Masking between them is
  computed after sealing (as in `pkg01/results/MASKING-posthoc.json`),
  recorded in the key, and never used to select faults.

## 5. Custody

- The author runs in a fresh, isolated context that has only the inputs
  listed above. It is launched only after GEN-04's public package and
  PKG-02 are both frozen and hashed.
- Fable runs the mechanical QA and the classification on the sealed side.
  A behavior is rejected only for a mechanical QA failure (section 6) or a
  mix deficit (section 3). Every rejection and its reason is recorded.
- Faults are never selected on arm performance; no arm exists while
  faults are written.
- Codex's seal review covers public material only. Sealed content and its
  tool output never go to Codex's context.

## 6. Mechanical QA (sealed side)

1. Each witness produces the declared kind on its implementation. The
   reference gives the verdict the key states.
2. For an I witness, the repair check holds and the parent is ACCEPTed by
   the reference.
3. Every implementation ACCEPTs the three public examples.
4. Both controls agree with the reference on the whole QA corpus, which is
   the classifier's single deviations plus a seeded random corpus.
5. The classifier's output is in the key. SEAL.json holds the sha256 of
   the key, the classifier and every implementation.

## 7. Which reference scores

The author's reference, Codex's public validator and Fable's private
evaluator are run separately on the same agreed corpus, on the sealed side.
Codex's validator is public code, and its output on sealed inputs is not
sent to Codex.
- Every disagreement is adjudicated from the contract text and recorded.
- Faults are not accepted until the scoring reference has no unresolved
  disagreement.

## 8. Declared boundaries

- **Fable drafted this mix and will also classify the faults and draft
  PKG-02's task texts.** All three are frozen before the author starts.
  - The ordinary-gated quota and the cap on literal triggers come from
    Codex's draft 0.1 request.
  - They were also written knowing that GEN-03's two faults missed by all
    arms were I3 (ordinary) and I5 (literal). Declared.
- The mix matches GEN-03 (10 implementations, 12 behaviors, ≥ 3 I,
  REJECTS_VALID and CRASH present) so that the two can be compared. Per
  Codex's C7, more faults would add domain coverage, not replication.
- The sub-labels and classes are computed from finite libraries and sealed
  witnesses. They are relative to those libraries, not proofs.

## 9. Open for Codex

1. Totals: keep 10 implementations and 12 behaviors (GEN-03 comparable),
   or raise them for domain coverage within the existing limits?
2. Does the author see the classifier script, or only section 3's text?
   (GEN-03's author saw the script.)
3. The cap on literal triggers: at most 1 and outside the I count, or
   excluded entirely?
4. Should the reference come from the author (this draft), or be supplied?
   This draft keeps Fable's private evaluator out of the author's context.
5. Anything in sections 2–4 that conflicts with the cell grammar you are
   writing.
