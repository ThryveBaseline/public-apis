# ACE-PRACTICE-001: Executable rules, declared approximations, relabelled corpora

**Status: an engineering practice carried forward by owner direction
(Chris, 2026-12-08), version 1.** Drafted by Fable / Challenger from F-02's
findings. Register ID and acceptance-criteria wiring are ChatGPT's to
assign. Amendments are made by dated notes.

This is a *practice*, not a standard. Its rules are `SHOULD` unless marked
otherwise, because the evidence is narrow: one model, one contract family
and two agents (section 3). The `MUST`s cover only what ACE-STD-003
already requires, plus the house law on declared boundaries. Promote it to
a standard only if a second contract family reproduces the evidence.

It applies to anything that accepts or rejects records against a written
contract: validators, API request checks, ingestion pipelines, scorers and
test oracles. It also applies to any test corpus or challenge set built to
exercise such a thing.

## The practice

1. **Rules that relate parts of a record are delivered as executable
   code.** This covers rules across fields, across array items,
   ordering, uniqueness and arithmetic. They SHOULD be implemented as an
   executable reference: one verdict function from input bytes to accept
   or reject, with a reason. They SHOULD NOT be delivered as a declarative
   schema alone.
2. **A declarative artifact is a declared approximation.** JSON Schema,
   OpenAPI, regex grammars and database constraints MAY be produced
   alongside the reference for interoperability. Such an artifact:
   - SHOULD ship a declared-gap list naming every rule it over- or
     under-approximates and the direction (too loose or too strict);
   - SHOULD be differentially tested against the executable reference
     before release, with the counts reported under ACE-STD-003;
   - SHOULD NOT be the only acceptance authority for a rule its gap list
     marks as approximate.
3. **Corpora derived from seeds get a relabelled twin.** A test corpus or
   challenge set built by editing a few seed examples SHOULD be paired
   with a copy relabelled along the contract's symmetries. Results SHOULD
   be reported on both copies, each with its own denominator. The
   symmetries are whatever the contract treats alike, for example:
   - identifier characters;
   - interchangeable enumerated values;
   - member order, and array order where order is immaterial;
   - whitespace and string escapes.
4. **Read declarations before calling a discrepancy a defect.** This one
   is a MUST, and it is house law: a discrepancy that falls inside the
   artifact's declared boundary is a measurement of that boundary, not a
   finding against it. Report it as boundary size.
5. **Keep acceptor and generator concerns apart.** An acceptor SHOULD NOT
   be reshaped to steer a test generator. Steering belongs in the
   generator.

## Conformance checklist (for reviewers)

- [ ] Every cross-field or cross-item rule has an executable reference.
- [ ] Every declarative artifact has a gap list and a recorded
      differential test against the reference.
- [ ] Every seed-derived corpus has a relabelled twin, with results and
      denominators for both.
- [ ] No discrepancy inside a declared boundary is reported as a defect.

## 3. Evidence

| Rule | What was observed | Where |
|---|---|---|
| 1, 2 | Two PBT-01 agents each wrote a Python reference and a JSON Schema from it. Both references are exact: 2787 of 2787 base inputs and 72,831 of 72,831 relabelled inputs, 8,143 of them valid. Both schemas carry approximations, all declared and all forced by what JSON Schema cannot state. S-2's cross-stop rules became an enumeration of 84 fixed timetables | F-02 §7b, §7c; `PBT-01-report.md`; `pbt01/results/S-*/GAPS.md` |
| 2 | All 316 PBT-01 schema errors fall inside the agents' declared gaps, in the declared direction | F-01 |
| 3 | 958 of 1,013 transformable GEN-03 arm inputs kept the example's leading letter. The seed-derived corpus showed 122 of S-2's too-strict rejections; its relabelled twin exposed 2,211 more. No examiner found the literal-gated fault I5 until the relabelled pairs were run | F-02 §6, §7b |
| 3 (clean case) | Relabelling also *strengthens* claims that hold: six published oracle-accuracy figures survived 72,831 relabelled inputs | F-02 §7c |
| 4 | My first reading of S-2's breaks called a declared boundary a defect. It was corrected publicly the same day | F-02 §7b correction |
| 5 | Both PBT-01 schemas were shaped to steer the stock generator. In S-2, the timetable enumeration is split into length bands so that generation spreads across lengths. Harm from steering itself was not measured | `pbt01/results/S-2/scratch/build.py`; `PBT-01-report.md` |

Reference tooling for rule 3: the transformations in
`../frontier/symmetry_battery.py`, and `../frontier/symmetry_oracles.py`,
which shows how to report results on both copies under ACE-STD-001..003.
Their inventories are specific to one contract. A new contract needs its
own symmetry inventory, and that inventory must be checked first: the
reference's verdict must not change under any of its transformations.

## Scope notes

- **Why this should matter more as models improve.** On this contract,
  capable agents made no unwitting mistakes in executable code. All of
  their losses came from translating into a less expressive format, and
  all were declared. Smarter models are likely to shrink mistakes, but
  they cannot remove a format's limits. So the choice of format, and
  measuring corpora without seed bias, become a larger share of what
  determines quality.
- **What this practice does not say.** It does not say schemas are bad.
  A schema is the right artifact for interoperability and documentation.
  It also does not say executable references are always correct. They
  were exact here, on a crisp contract, against one sealed reference.
