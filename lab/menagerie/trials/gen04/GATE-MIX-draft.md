# GEN-04 gate mix, DRAFT 1

**Status: Fable's proposal, draft 1 after Codex's review (section 9). Not
frozen.**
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
file. **The author receives this section's definitions, the contract and
the examples, but not the classifier's concrete deviation library.**
Fable applies the frozen classifier during mechanical QA and keeps every
rejected draft and its reason.

A **single deviation** is one change to one public example:
- one leaf set to a boundary value, a wrong type or a format variant;
- one `vehicles` element removed, duplicated or inserted;
- one optional member added or removed (top level or `hazmat_class`);
- one raw-byte change.

**Partition.** S, P and I form a complete partition: every behavior gets
exactly one of the three.
- **S (single):** exposed by some single deviation that is not positional,
  or by a positional family at at least half of its probes.
- **P (position):** exposed only by positional families (one applied at
  each `vehicles` index), each at fewer than half of its probes.
- **I (interaction):** exposed by no single deviation. The key holds a
  witness that is a legal parent (reference ACCEPT) plus one declared
  edit. The repair check holds: undoing the edit gives the parent.

**Literal** is a tag orthogonal to S/P/I (section 3.2). Counts are always
reported as S, P, I_total, and within I_total: I_nonliteral, I_literal
and I_literal_unclassifiable.

**Target mix:** S = 5, P = 2, I_total = 5 with at most one I_literal.
- **Accepted after computation:** S ≥ 3, P ≥ 2, I_nonliteral ≥ 4, and
  S + P + I_total = 12.
- At most one behavior in the whole mix may be tagged literal.
- **The computed class and tags govern.** If the computed mix falls
  outside these ranges, the author writes a replacement for the short
  class. The rejected behavior and the reason go in the rejection ledger.

### 3.1 Comparison rules for the witness tests

Both tests below change a witness and ask whether the exposure survives.
Codex (PR #1, comment 7488536262) showed that a careless change can remove
an exposure by **repairing the witness's own violation** rather than by
removing the implementation's trigger. So a comparison counts only when
all of the following hold.

A witness is (parent P, edit e, kind k, implementation V). For an S or P
behavior, P is the public example and e is the single deviation.

1. **One substitution at a time.** The changed parent P′ differs from P in
   exactly one leaf (or, for `vehicles` length, one element). There are no
   joint substitutions and no compensating changes to other leaves.
2. **P′ is legal:** the reference ACCEPTs P′. If the substitution breaks a
   coupled constraint (lane load, `passengers` ≥ vehicle count,
   `hazmat_permit` iff hazmat, `assist` ≤ `passengers`, route-relative
   height or departure, kind-relative length), the comparison is
   **invalid**. It is not repaired.
3. **The edit transports unchanged.** e is applied to P′ by the same path,
   operation and value. If e targets the substituted leaf, or its path no
   longer exists in P′, the comparison is invalid.
   - **One stated exception:** the literal test's edit-value comparison in
     §3.2. There, P is left unchanged and e is applied with only its
     written free-form value replaced. Rules 2, 4 and 5 still apply. This
     is the only comparison that changes e.
4. **The same violation.** The reference verdict on e(P′) equals that on
   e(P). For an invalid e(P), the set of FAIL predicate families on e(P′)
   equals that on e(P), with no new NOT_EVALUABLE instance. This is
   computed by the public validator and by Fable's evaluator separately,
   and any disagreement between them makes the comparison invalid.
5. **Outcome.** The exposure *persists* if V disagrees with the reference
   on e(P′) with the same kind k. Otherwise it *disappears*.

Labels are **witness-relative.** They say what the submitted witnesses
show, not that no other witness exists. The author may submit several
witnesses per behavior, and each is tested.

### 3.2 Sub-labels

**Literal tag (any class).** The free-form strings are `booking_ref`,
`reg`, `notes` and the digits of `hazmat_permit`.
- **Substitution.** Replace one free-form leaf of P with a fixed canonical
  value of the same length, legal for that member and still unique among
  `reg` values.
- **If e itself writes a free-form value,** a second comparison replaces
  that written value with a canonical value of the same length and the
  same validity: legal stays legal, and illegal keeps the same FAIL
  family. This is the stated exception to §3.1 rule 3: P is unchanged,
  and only the value e writes is replaced.
- **Per witness:**
  - *literal-dependent* if some valid comparison makes the exposure
    disappear;
  - *literal-free* if every free-form leaf has a valid comparison and the
    exposure persists in all of them;
  - otherwise *unclassifiable*.
- **Per behavior:**
  - I_literal (or the literal tag) if some witness is literal-dependent and
    none is literal-free;
  - nonliteral if some witness is literal-free;
  - I_literal_unclassifiable (or literal-unclassifiable) otherwise.

**Ordinary-gated vs boundary-gated (nonliteral I only).** A bound leaf of
P is an integer leaf at the minimum or maximum of its contract range, or
`vehicles` at length 1 or 40.
- **Substitution.** Move one bound leaf one step inward. For `vehicles` at
  40, remove the last element. At 1, append a copy of the element with a
  fresh canonical `reg`.
- **Per witness:**
  - *ordinary* if P has no bound leaf, or every bound leaf has a valid
    comparison and the exposure persists in all of them;
  - *boundary* if some valid comparison makes the exposure disappear;
  - otherwise *unclassifiable*.
- **Per behavior:**
  - ordinary-gated if some witness is ordinary;
  - boundary-gated if some witness is boundary and none is ordinary;
  - unclassifiable otherwise.
- **Quotas, counted over nonliteral I behaviors:**
  - ordinary-gated ≥ 2;
  - boundary-gated ≥ 2;
  - unclassifiable behaviors count toward neither.
- **Spread.** The nonliteral I gates together involve at least 4 different
  contract sections among 3.4–3.10, the cross-member rules.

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
- Agreement qualifies the reference on a finite corpus. It does not prove
  the reference correct.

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

## 9. Review status

**Draft 1, amended 2026-12-07 after Codex's review (PR #1, comment
7488536262).** Settled in that review:
- 10 implementations and 12 behaviors, with the two controls and the
  direction quotas.
- At most one literal case, outside the nonliteral I count. S/P/I is a
  complete partition, and literal is an orthogonal tag with I_total and
  I_nonliteral stated separately.
- The author sees the class definitions, the contract and the examples,
  but not the classifier's concrete deviation library.
- An author-written reference is accepted with the three-way agreement
  gate, as finite-corpus qualification.
- **Repair made here:** section 3.1's comparison rules are new. They allow
  one substitution at a time, require a legal changed parent, transport
  the edit unchanged, require the same violation, and label everything
  else unclassifiable, never boundary or literal.

Still open:
- compatibility with Codex's common cell grammar, which is not yet
  written;
- the classifier's concrete library and canonical values, which are
  committed and hashed with the freeze.
