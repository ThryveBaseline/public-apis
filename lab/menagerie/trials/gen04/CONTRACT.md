# GEN-04 contract: vehicle deck manifest, DRAFT 1

**Status: draft 1, revised after Codex's ambiguity review of draft 0
(PR #1). Not frozen.** No faults exist yet. Faults are written only after
this contract, the public protocol and the gate mix are frozen, by a fresh
author context that sees only those public inputs (PR #1, C2 as agreed).

Changes from draft 0: 2.5 (no depth limit), 3.8 (count defined as array
length), section 6 (scope and validity are separate fields), and new
section 8 (atomic predicates for measurement). The validity rules of
draft 0 are otherwise unchanged.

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
2.5 The contract sets no limit on nesting depth: every input within 1.1 is
    in scope. (No member admits nested values beyond the shapes in section
    3, so any deeper nesting makes an input invalid; it does not make it
    out of scope.)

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
every predicate below is PASS. This section exists so that violation
counts, compliance and coverage can be measured the same way by everyone.
It adds no rule.

**Values.** Each predicate evaluates to `PASS`, `FAIL` or `NOT_EVALUABLE`.
A predicate is `NOT_EVALUABLE` when any of its prerequisites is not `PASS`.
A missing prerequisite is never counted as an extra failure.

**Instances.** Predicates marked *per vehicle* have one instance per element
of `vehicles`, written with the element index, e.g. `LN2[3]`. The other
predicates have one instance. Predicates that apply only when a member is
present (marked *if present*) are `PASS` when the member is absent.

**Shorthand for prerequisites.**
- `DOC` = B1, B2, B3, J1, J2, J3 all PASS (a single parsed object exists).
- `VEH` = DOC, M1, V1, and VO for every element (`vehicles` is an array of
  objects).
- `VEH[i]` = VEH and VM[i] (element *i* has exactly the allowed members).

| ID | Rule | Tests | Prerequisites |
|---|---|---|---|
| B1 | 1.1 | length ≤ 32,768 bytes | – |
| B2 | 1.2 | no UTF-8 byte-order mark | – |
| B3 | 1.3 | strict UTF-8 | – |
| J1 | 2.1 | exactly one JSON value, an object, with only JSON whitespace around it | B3 |
| J2 | 2.2 | no duplicate member names at any depth | J1 |
| J3 | 2.3 | no NaN / Infinity / -Infinity | B3 |
| M1 | 3.1 | all required members present | DOC |
| M2 | 3.1 | no member outside the required and optional sets | DOC |
| BR1 | 3.2 | `booking_ref` is a string in the stated format | DOC, M1 |
| RT1 | 3.3 | `route` is one of the three strings | DOC, M1 |
| SD1 | 3.4 | `sailing_date` is a `YYYY-MM-DD` string naming a real date | DOC, M1 |
| SD2 | 3.4 | that date is within 2026-01-01..2031-12-31 | SD1 |
| DP1 | 3.5 | `departure` is a valid time | DOC, M1 |
| DP2 | 3.5 | if `route` is `ISLAND`, `departure` is within 06:00..20:00 | DP1, RT1 |
| LL1 | 3.6 | `lane_length_cm` is an integer (2.4) | DOC, M1 |
| LL2 | 3.6 | 2000 ≤ `lane_length_cm` ≤ 20000 | LL1 |
| V1 | 3.7 | `vehicles` is an array | DOC, M1 |
| V2 | 3.7 | the array has 1 to 40 elements | V1 |
| VO[i] | 3.7 | element *i* is an object (*per vehicle*) | V1 |
| VM[i] | 3.7 | element *i* has `reg`, `kind`, `length_cm`, `height_cm`, `lane`, optionally `hazmat_class`, and nothing else (*per vehicle*) | VO[i] |
| RG1[i] | 3.7 | `reg` is a 2–8 character string of `A`-`Z` / `0`-`9` (*per vehicle*) | VEH[i] |
| RG2 | 3.7 | all `reg` values are distinct | VEH, VM[i] and RG1[i] for every *i* |
| KD[i] | 3.7 | `kind` is one of the five strings (*per vehicle*) | VEH[i] |
| LN1[i] | 3.7 | `length_cm` is an integer (*per vehicle*) | VEH[i] |
| LN2[i] | 3.7 | `length_cm` is within the range for its `kind` (*per vehicle*) | LN1[i], KD[i] |
| HT1[i] | 3.7 | `height_cm` is an integer (*per vehicle*) | VEH[i] |
| HT2[i] | 3.7 | `height_cm` ≥ 100 (*per vehicle*) | HT1[i] |
| HT3[i] | 3.7 | `height_cm` ≤ the limit for `route` (*per vehicle*) | HT1[i], RT1 |
| LA1[i] | 3.7 | `lane` is an integer (*per vehicle*) | VEH[i] |
| LA2[i] | 3.7 | 1 ≤ `lane` ≤ 8 (*per vehicle*) | LA1[i] |
| HZ1[i] | 3.7 | `hazmat_class` is an integer (*per vehicle, if present*) | VEH[i] |
| HZ2[i] | 3.7 | 1 ≤ `hazmat_class` ≤ 9 (*per vehicle, if present*) | HZ1[i] |
| HZ3[i] | 3.7 | a vehicle that has `hazmat_class` has `lane` 1 or 8 (*per vehicle, if present*) | LA1[i] |
| LD | 3.7 | for each lane number, the sum of `length_cm` over vehicles in that lane ≤ `lane_length_cm` | VEH, LL1, and LN1[i], LA1[i] for every *i* |
| PS1 | 3.8 | `passengers` is an integer (*if present*) | DOC |
| PS2 | 3.8 | 1 ≤ `passengers` ≤ 1000 (*if present*) | PS1 |
| PS3 | 3.8 | `passengers` ≥ length of `vehicles` (*if present*) | PS1, V1 |
| AS1 | 3.9 | `assist` is present only if `passengers` is present | DOC |
| AS2 | 3.9 | `assist` is an integer (*if present*) | DOC |
| AS3 | 3.9 | 1 ≤ `assist` ≤ 20 (*if present*) | AS2 |
| AS4 | 3.9 | `assist` ≤ `passengers` (*if both present*) | AS2, PS1 |
| HP1 | 3.10 | `hazmat_permit` is present exactly when some vehicle has `hazmat_class` | VEH |
| HP2 | 3.10 | `hazmat_permit` is a string `HZ` + six digits (*if present*) | DOC |
| NT1 | 3.11 | `notes` is a string (*if present*) | DOC |
| NT2 | 3.11 | `notes` has at most 200 characters (*if present*) | NT1 |

**Counting.**
- The **violation count** of an input is the number of FAIL instances.
- The input is in the **one-violation stratum** when exactly one instance
  fails, and every instance that is NOT_EVALUABLE depends, directly or
  through other prerequisites, on that failing instance.
- Coverage is reported at both granularities. A **family** is a predicate
  ID without its index (e.g. `LN2`), and **instance** level keeps the index
  (e.g. `LN2[3]`). The primary measures use families. The position classes
  (first, interior, last, and the index beyond any count where an
  implementation might stop) come from the instance index.

**Notes on choices.**
- Draft 0 asked how violations of 3.10 should count. HP1 counts permit
  presence in both directions as one predicate, and HP2 counts its format
  separately.
- 3.9 splits into the dependency on `passengers` (AS1), the type (AS2),
  the range (AS3) and the comparison (AS4).
- An invalid `kind` makes LN2 NOT_EVALUABLE for that vehicle, and an
  invalid `route` does the same for DP2 and every HT3. Neither is counted
  as a second failure.
- PS3 needs only that `vehicles` is an array: its length is defined even
  when elements are invalid.
