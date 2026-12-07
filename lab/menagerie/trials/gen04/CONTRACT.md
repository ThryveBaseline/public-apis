# GEN-04 contract: vehicle deck manifest, DRAFT 2

**Status: draft 2, revised after Codex's source review of draft 1
(PR #1). Not frozen.** No faults exist yet. Faults are written only after
this contract, the public protocol and the gate mix are frozen, by a fresh
author context that sees only those public inputs (PR #1, C2 as agreed).

Changes from draft 1, all in measurement (the validity rules of draft 0
are unchanged):
- 2.5 is reworded so that it no longer contradicts section 6.
- Section 8 now has member-specific and vehicle-local prerequisites, so
  that one failure no longer hides an independent violation elsewhere.
- J1 and J3 no longer overlap.
- Evaluation precedence is stated.
- Dependency-masked inputs are reported separately.
- The primary stratum keeps a repair check.

A verifier receives raw bytes. It must ACCEPT exactly the inputs that satisfy
every rule below and REJECT every other input. It must never crash.

Sections 1, 2.1–2.4, 4 and 5 are unchanged from the GEN-03 contract.
Section 6 keeps GEN-03's rule and states it more explicitly.

## 1. Bytes and text

1.1 The input is at most 32,768 bytes long.
1.2 It does not begin with a UTF-8 byte-order mark (bytes EF BB BF).
1.3 It is valid UTF-8 (strict decoding: no overlong forms, no encoded
    surrogates, no truncated sequences).

## 2. JSON

2.1 The text is exactly one JSON value (RFC 8259), optionally surrounded by
    JSON whitespace (space, tab, line feed, carriage return), and that value
    is an object.
2.2 Within any object, at any depth, no two members have the same name once
    escapes are decoded.
2.3 NaN, Infinity and -Infinity are not JSON. An input that contains them is
    invalid.
2.4 Where a rule below says **integer**, the value must be written as a JSON
    number with no fraction part and no exponent part (`100` is an integer;
    `100.0`, `1e2` and `true` are not).
2.5 The contract sets no limit on nesting depth, and depth never takes an
    input out of scope; section 6 alone governs scope. (No member admits
    nested values beyond the shapes in section 3, so any deeper nesting
    makes an input invalid.)

## 3. Members of the record

3.1 Required members: `booking_ref`, `route`, `sailing_date`, `departure`,
    `lane_length_cm`, `vehicles`. Optional members: `passengers`, `assist`,
    `hazmat_permit`, `notes`. No other members are allowed.

3.2 `booking_ref`: a string of three ASCII capital letters `A`-`Z`, a hyphen
    `-`, then five ASCII digits `0`-`9`. Example: `FRB-20417`.

3.3 `route`: one of the strings `NORTH`, `SOUTH`, `ISLAND`, in exactly that
    case.

3.4 `sailing_date`: a string `YYYY-MM-DD` of ASCII digits that names a real
    date in the proleptic Gregorian calendar, from `2026-01-01` to
    `2031-12-31` inclusive.

3.5 `departure`: a time, which is a string `HH:MM` of ASCII digits with `HH`
    from `00` to `23` and `MM` from `00` to `59`. If `route` is `ISLAND`,
    `departure` is from `06:00` to `20:00` inclusive.

3.6 `lane_length_cm`: an integer from 2000 to 20000 inclusive. It is the
    usable length of each lane on the deck.

3.7 `vehicles`: an array of 1 to 40 objects, in loading order. Each object
    has exactly the members `reg`, `kind`, `length_cm`, `height_cm` and
    `lane`, and may also have the member `hazmat_class`. No other members
    are allowed.
    - `reg`: a string of 2 to 8 characters, each an ASCII capital letter
      `A`-`Z` or an ASCII digit `0`-`9`. All `reg` values in the array are
      distinct.
    - `kind`: one of the strings `MOTO`, `CAR`, `VAN`, `TRUCK`, `COACH`, in
      exactly that case.
    - `length_cm`: an integer within the range for its `kind`, inclusive:

      | `kind` | `length_cm` |
      |---|---|
      | `MOTO` | 150 to 300 |
      | `CAR` | 300 to 550 |
      | `VAN` | 450 to 800 |
      | `TRUCK` | 600 to 1850 |
      | `COACH` | 900 to 1500 |

    - `height_cm`: an integer from 100 to the limit for `route`, inclusive:
      `NORTH` 450, `SOUTH` 400, `ISLAND` 300.
    - `lane`: an integer from 1 to 8 inclusive.
    - `hazmat_class`: an integer from 1 to 9 inclusive. A vehicle that has
      it must have `lane` equal to 1 or 8.

    Lane load: for each lane number, the sum of `length_cm` over the
    vehicles with that `lane` is at most `lane_length_cm`.

3.8 `passengers`: an integer from 1 to 1000 inclusive, and at least the
    length of the `vehicles` array.

3.9 `assist`: an integer from 1 to 20 inclusive. It may be present only if
    `passengers` is present, and it is at most `passengers`.

3.10 `hazmat_permit`: a string `HZ` followed by six ASCII digits `0`-`9`.
     It is present if and only if at least one vehicle has `hazmat_class`.

3.11 `notes`: a string of at most 200 characters.

## 4. Characters

"Characters" means Unicode code points of the decoded JSON string (after
escapes).

## 5. Outcome

A valid input is ACCEPTED (runner exit 0). An invalid input is REJECTED
(runner exit 3). Any other exit is a CRASH, which is a defect whatever the
input.

## 6. Out of scope

A JSON string escape that decodes to an unpaired UTF-16 surrogate (for
example `"\ud800"` on its own) has no single reading under RFC 8259.

- An input that the reference **accepts** and that contains such an
  escape is **out of scope**. The scorer excludes it as a witness, and it
  is neither confirmed nor false.
- An input that the reference **rejects** for any reason stays **in
  scope**, whether or not it contains such an escape.
- Every other input is in scope.

Scope (in or out) and validity (ACCEPT or REJECT) are separate fields in
every scored record. Neither is inferred from the other.

## 7. Examples

`examples/valid-1.json`, `valid-2.json` and `valid-3.json` are valid.

## 8. Atomic predicates (for measurement only)

Validity is defined by sections 1–6 alone: an input is valid exactly when
every predicate instance below is PASS. This section exists so that
violation counts, compliance and coverage can be measured the same way by
everyone. It adds no rule.

**Values.** Each predicate instance evaluates to `PASS`, `FAIL` or
`NOT_EVALUABLE`, in this order of precedence:
1. If any prerequisite is not `PASS`, the result is `NOT_EVALUABLE`.
2. Otherwise, if the predicate is conditional on a member being present
   (marked *if present*) and that member is absent, the result is `PASS`.
3. Otherwise the predicate's test decides between `PASS` and `FAIL`.

A NOT_EVALUABLE instance is never counted as a failure.

**Instances.**
- `M1` has one instance per required member, written with the member's
  name, e.g. `M1[route]`.
- Predicates marked *per vehicle* have one instance per element of
  `vehicles`, written with the element index, e.g. `LN2[3]`.
- `VM1` has one instance per vehicle and per required vehicle member, e.g.
  `VM1[3,kind]`.
- Every other predicate has one instance.

**Prerequisite design.** Prerequisites are as local as the test allows.
- **Parse level.** `DOC` = B3, J1, J2 and J3 all PASS. Without DOC no RFC
  8259 value exists, so every member-level predicate depends on it. This is
  the only global prerequisite, and it is a declared boundary: a parse-level
  failure hides every member-level violation by construction.
- **Members.** A predicate on a top-level member needs DOC and that member's
  own presence, `M1[name]`, never the presence of other members.
- **Vehicles.** A predicate on vehicle *i* needs that element to be an
  object (`VO[i]`) and the tested member to be present in it
  (`VM1[i,name]`). Nothing else about vehicle *i* or any other vehicle is a
  prerequisite.
- **Global constraints.** RG2, LD and HP1 are defined over all vehicles, so
  they need the relevant parts of every element.
- **Cross-member tests.** DP2, HT3, LN2, PS3 and AS4 compare two values, so
  they need both.

| ID | Rule | Tests | Prerequisites |
|---|---|---|---|
| B1 | 1.1 | length ≤ 32,768 bytes | – |
| B2 | 1.2 | the bytes do not begin with EF BB BF | – |
| B3 | 1.3 | strict UTF-8 | – |
| J1 | 2.1 | after removing one leading U+FEFF if present (B2 measures it), the text is exactly one value, an object, with only JSON whitespace around it, under RFC 8259's grammar extended to admit the tokens `NaN`, `Infinity` and `-Infinity` as values (J3 measures them) | B3 |
| J2 | 2.2 | no duplicate member names in any object, after decoding escapes | J1 |
| J3 | 2.3 | the parse of J1 contains no `NaN`, `Infinity` or `-Infinity` token | J1 |
| M1[name] | 3.1 | required member *name* is present (*one instance per required member*) | DOC |
| M2 | 3.1 | no member outside the required and optional sets | DOC |
| BR1 | 3.2 | `booking_ref` is a string in the stated format | M1[booking_ref] |
| RT1 | 3.3 | `route` is one of the three strings | M1[route] |
| SD1 | 3.4 | `sailing_date` is a `YYYY-MM-DD` string naming a real date | M1[sailing_date] |
| SD2 | 3.4 | that date is within 2026-01-01..2031-12-31 | SD1 |
| DP1 | 3.5 | `departure` is a valid time | M1[departure] |
| DP2 | 3.5 | if `route` is `ISLAND`, `departure` is within 06:00..20:00 | DP1, RT1 |
| LL1 | 3.6 | `lane_length_cm` is an integer (2.4) | M1[lane_length_cm] |
| LL2 | 3.6 | 2000 ≤ `lane_length_cm` ≤ 20000 | LL1 |
| V1 | 3.7 | `vehicles` is an array | M1[vehicles] |
| V2 | 3.7 | the array has 1 to 40 elements | V1 |
| VO[i] | 3.7 | element *i* is an object (*per vehicle*) | V1 |
| VM1[i,name] | 3.7 | element *i* has member *name*, for each of `reg`, `kind`, `length_cm`, `height_cm`, `lane` (*per vehicle and member*) | VO[i] |
| VM2[i] | 3.7 | element *i* has no member other than those five and `hazmat_class` (*per vehicle*) | VO[i] |
| RG1[i] | 3.7 | `reg` is a 2–8 character string of `A`-`Z` / `0`-`9` (*per vehicle*) | VM1[i,reg] |
| RG2 | 3.7 | all `reg` values are distinct | V1, and RG1[i] for every *i* |
| KD[i] | 3.7 | `kind` is one of the five strings (*per vehicle*) | VM1[i,kind] |
| LN1[i] | 3.7 | `length_cm` is an integer (*per vehicle*) | VM1[i,length_cm] |
| LN2[i] | 3.7 | `length_cm` is within the range for its `kind` (*per vehicle*) | LN1[i], KD[i] |
| HT1[i] | 3.7 | `height_cm` is an integer (*per vehicle*) | VM1[i,height_cm] |
| HT2[i] | 3.7 | `height_cm` ≥ 100 (*per vehicle*) | HT1[i] |
| HT3[i] | 3.7 | `height_cm` ≤ the limit for `route` (*per vehicle*) | HT1[i], RT1 |
| LA1[i] | 3.7 | `lane` is an integer (*per vehicle*) | VM1[i,lane] |
| LA2[i] | 3.7 | 1 ≤ `lane` ≤ 8 (*per vehicle*) | LA1[i] |
| HZ1[i] | 3.7 | `hazmat_class` is an integer (*per vehicle, if present*) | VO[i] |
| HZ2[i] | 3.7 | 1 ≤ `hazmat_class` ≤ 9 (*per vehicle, if present*) | HZ1[i] |
| HZ3[i] | 3.7 | a vehicle that has `hazmat_class` has `lane` 1 or 8 (*per vehicle, if present*) | LA1[i] |
| LD | 3.7 | for each lane number, the sum of `length_cm` over vehicles in that lane ≤ `lane_length_cm` | LL1, V1, and LN1[i], LA1[i] for every *i* |
| PS1 | 3.8 | `passengers` is an integer (*if present*) | DOC |
| PS2 | 3.8 | 1 ≤ `passengers` ≤ 1000 (*if present*) | PS1 |
| PS3 | 3.8 | `passengers` ≥ length of `vehicles` (*if present*) | PS1, V1 |
| AS1 | 3.9 | `assist` is present only if `passengers` is present | DOC |
| AS2 | 3.9 | `assist` is an integer (*if present*) | DOC |
| AS3 | 3.9 | 1 ≤ `assist` ≤ 20 (*if present*) | AS2 |
| AS4 | 3.9 | `assist` ≤ `passengers` (*if both present*) | AS2, PS1 |
| HP1 | 3.10 | `hazmat_permit` is present exactly when some vehicle has `hazmat_class` | V1, and VO[i] for every *i* |
| HP2 | 3.10 | `hazmat_permit` is a string `HZ` + six digits (*if present*) | DOC |
| NT1 | 3.11 | `notes` is a string (*if present*) | DOC |
| NT2 | 3.11 | `notes` has at most 200 characters (*if present*) | NT1 |

Every prerequisite chain ends in DOC: `M1[name]` needs DOC, so a predicate
that lists only `M1[name]` or `VM1[i,name]` needs DOC through it.

**Counting.** A predicate count is a designed measurement, not a count of
independent mistakes. It is reported beside the construction-based stratum
below, never instead of it.
- The **violation count** of an input is the number of FAIL instances.
- An input is **dependency-masked** when at least one instance is
  NOT_EVALUABLE. Dependency-masked inputs are always reported separately,
  because a NOT_EVALUABLE instance may hide a violation. One observed FAIL
  does not show that there is only one semantic error.
- **Primary one-edit stratum** (defined by construction in the protocol):
  - The input is one declared edit away from a declared legal parent.
  - The *repair check* holds: undoing that edit gives the parent, and the
    reference accepts the parent.
  - Predicate counts for these inputs are reported, but they do not define
    the stratum.
- The **one-violation stratum** (secondary) holds inputs with exactly one
  FAIL instance that are not dependency-masked.
- Coverage is reported at both granularities:
  - A **family** is a predicate ID without its index (e.g. `LN2`); the
    primary measures use families.
  - **Instance** level keeps the index (e.g. `LN2[3]`). The position
    classes come from the vehicle index: first, interior, last, and the
    index beyond any count where an implementation might stop.

**Notes on choices.**
- Draft 0 asked how violations of 3.10 should count. HP1 counts permit
  presence in both directions as one predicate, and HP2 counts its format
  separately.
- 3.9 splits into the dependency on `passengers` (AS1), the type (AS2),
  the range (AS3) and the comparison (AS4).
- Some failures necessarily block a cross-member test. An invalid `kind`
  makes LN2 NOT_EVALUABLE for that vehicle. An invalid `route` does the
  same for DP2 and every HT3. Neither counts as a second failure, and both
  inputs are dependency-masked.
- PS3 needs only that `vehicles` is an array: its length is defined even
  when elements are invalid.
- Draft 1 made every member predicate depend on all required members (M1)
  and every vehicle predicate depend on every element being an object
  (VEH). Codex showed that this hides independent violations. For example,
  removing `booking_ref` made RT1 NOT_EVALUABLE, so an invalid `route` went
  unseen. Draft 2 removes both.
- B1 and B2 have no dependents. An over-length or BOM-prefixed record that
  is otherwise valid has exactly one FAIL and nothing NOT_EVALUABLE.
- J1 and J3 do not overlap. An unquoted `NaN` passes J1's extended grammar
  and fails J3, and members then depend on J3 through DOC. A text that
  fails even the extended grammar fails J1 and leaves J3 NOT_EVALUABLE.
- Families: 46. Draft 1 had 45; VM is now split into VM1 (presence) and
  VM2 (no extras).
